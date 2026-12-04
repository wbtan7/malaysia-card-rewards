import copy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, ValidationError

from scripts.evaluate_rewards_v11 import SCHEMA, evaluate, match_facts, validate_program


FIXTURES = Path(__file__).parent / "fixtures/rewards_v11"


def fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text())


def snapshot(field, key, period, amount):
    return {field: {key: {"periodId": period, "amount": amount}}}


class TestV11(unittest.TestCase):
    def test_all_fixtures_validate(self):
        Draft202012Validator.check_schema(SCHEMA)
        for name in ("uob-preferred", "uob-evol", "hsbc", "al-rajhi", "mutual-gold", "tng"):
            with self.subTest(name=name):
                validate_program(fixture(name))

    def test_uob_requires_merchant_mcc_and_recurring(self):
        program = fixture("uob-preferred")
        tx = dict(amountSen=10000, merchantKey="netflix", mcc=4899, isRecurring=True)
        self.assertEqual(evaluate(program, tx)["confirmed"]["POINT"], 1000)
        for override in (dict(mcc=5814), dict(merchantKey="different"), dict(isRecurring=False)):
            self.assertEqual(evaluate(program, tx | override)["confirmed"]["POINT"], 100)
        del tx["isRecurring"]
        result = evaluate(program, tx)
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["missingInputs"], ["isRecurring"])
        self.assertEqual(result["appliedRules"], [])

    def test_known_nonmatch_defeats_unknown(self):
        self.assertEqual(match_facts({"originalCurrencyNotIn": ["MYR"], "mccIn": [5812]},
                                    {"mcc": 5411}), (False, set()))

    def test_uob_dining_spend_cap_crosses_without_fallback(self):
        program = fixture("uob-preferred")
        tx = dict(amountSen=10000, mcc=5812, postingDate="2027-01-01")
        for used, expected in ((45000, 250), (50000, 0), (51000, 0)):
            with self.subTest(used=used):
                state = snapshot("capUsed", "dining", "2027-01", used)
                result = evaluate(program, tx, state)
                self.assertEqual(result["confirmed"]["POINT"], expected)
                self.assertEqual(result["appliedRules"][0]["ruleId"], "dining")
                self.assertEqual(result["confirmedCapDeltas"].get("dining", {}).get("amount", 0),
                                 5000 if used == 45000 else 0)

    def test_zero_point_purchase_can_still_consume_spend_cap(self):
        tx = dict(amountSen=1, mcc=5812, postingDate="2027-01-01")
        result = evaluate(fixture("uob-preferred"), tx,
                          snapshot("capUsed", "dining", "2027-01", 1))
        self.assertEqual(result["confirmed"]["POINT"], 0)
        self.assertEqual(result["confirmedCapDeltas"]["dining"]["amount"], 1)

    def test_cap_requires_state_from_right_clock_and_period(self):
        tx = dict(amountSen=10000, mcc=5812, transactionDate="2026-12-31")
        program = fixture("uob-preferred")
        self.assertEqual(evaluate(program, tx)["missingInputs"], ["postingDate"])
        tx["postingDate"] = "2027-01-01"
        result = evaluate(program, tx, snapshot("capUsed", "dining", "2026-12", 0))
        self.assertEqual(result["missingInputs"], ["capUsed.dining@2027-01"])

    def test_evol_qualifying_bucket_is_not_the_earning_predicate(self):
        program = fixture("uob-evol")
        tx = dict(amountSen=10000, channel="ONLINE", postingDate="2027-01-01", mcc=6540)
        bucket = program["qualifyingSpend"][0]
        self.assertEqual(match_facts(bucket["match"], tx), (False, set()))
        state = snapshot("capUsed", "online", "2027-01", 0)
        self.assertEqual(evaluate(program, tx, state)["status"], "CONDITIONAL")
        for spend, expected in ((99999, 0), (100000, 1000)):
            with self.subTest(spend=spend):
                result = evaluate(program, tx, state |
                                  snapshot("qualifyingSpendSen", "retail-spend", "2027-01", spend))
                self.assertEqual(result["confirmed"]["MYR_SEN"], expected)

    def test_hsbc_additive_base_when_bonus_capped(self):
        program = fixture("hsbc")
        tx = dict(amountSen=60000, originalCurrency="VND", merchantCountry="VN",
                  mcc=5812, postingDate="2027-01-03")
        for used, expected in ((16000, 4600), (20000, 600)):
            with self.subTest(used=used):
                result = evaluate(program, tx, snapshot("capUsed", "fx-bonus", "2027-01", used))
                self.assertEqual(result["status"], "EXACT")
                self.assertEqual(result["confirmed"]["POINT"], expected)
        tx["originalCurrency"] = "MYR"
        self.assertEqual(evaluate(program, tx)["confirmed"]["POINT"], 600)
        del tx["originalCurrency"]
        result = evaluate(program, tx)
        self.assertEqual(result["confirmed"]["POINT"], 600)
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["missingInputs"], ["originalCurrency"])

    def test_al_rajhi_shared_cap_and_no_other_retail_fallthrough(self):
        program = fixture("al-rajhi")
        tx = dict(amountSen=10000, channel="ONLINE", mcc=5814, postingStatementCycle="2027-01-18")
        state = snapshot("capUsed", "retail-bonus", "2027-01-18", 3000)
        for classified in (tx, tx | dict(channel="IN_STORE", mcc=5411)):
            self.assertEqual(evaluate(program, classified, state)["confirmed"]["MYR_SEN"], 0)
        self.assertEqual(evaluate(program, tx | dict(channel="IN_STORE"), state)["confirmed"]["MYR_SEN"], 20)
        del tx["channel"]
        self.assertEqual(evaluate(program, tx, state)["status"], "CONDITIONAL")

    def test_invitation_does_not_disable_base_or_invent_birthday_reward(self):
        result = evaluate(fixture("mutual-gold"), dict(amountSen=10000))
        self.assertEqual(result["availability"], "INVITATION_ONLY")
        self.assertEqual(result["confirmed"]["MYR_SEN"], 20)
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["deferredBenefits"][0]["id"], "birthday")

    def test_tng_actual_physical_card_not_generic_offline_or_fx(self):
        program, tx = fixture("tng"), fixture("tng-physical-transaction")
        self.assertEqual(evaluate(program, tx)["confirmed"]["MYR_SEN"], 960)
        for override in (dict(paymentRoute="DEVICE_WALLET"), dict(paymentRoute="QR"),
                         dict(mcc=5999), dict(merchantCountry="MY"), dict(transactionDate="2028-01-01")):
            result = evaluate(program, tx | override)
            self.assertEqual(result["status"], "EXACT")
            self.assertEqual(result["confirmed"]["MYR_SEN"], 0)
        del tx["paymentRoute"]
        result = evaluate(program, tx)
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["missingInputs"], ["paymentRoute"])

    def test_integer_rounding_order(self):
        program = fixture("uob-preferred")
        rule = program["rewardGroups"][0]["rules"][1]
        rule["award"] |= {"spendIncrementSen": 100, "rewardIncrement": 2}
        state = snapshot("capUsed", "dining", "2027-01", 49801)
        result = evaluate(program, dict(amountSen=300, mcc=5812, postingDate="2027-01-01"), state)
        self.assertEqual(result["confirmed"]["POINT"], 4)

    def test_add_matches_keeps_confirmed_award_when_another_is_unknown(self):
        program = fixture("uob-preferred")
        group = program["rewardGroups"][0]
        group["evaluation"] = "ADD_MATCHES"
        group["rules"] = [group["rules"][0], group["rules"][-1]]
        tx = dict(amountSen=10000, merchantKey="netflix", mcc=4899, isRecurring=True)
        self.assertEqual(evaluate(program, tx)["confirmed"]["POINT"], 1100)
        del tx["isRecurring"]
        result = evaluate(program, tx)
        self.assertEqual(result["confirmed"]["POINT"], 100)
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_major_version_does_not_make_the_formats_interchangeable(self):
        program = fixture("tng")
        schema = json.loads((FIXTURES.parents[2] / "schema/v1/card.schema.json").read_text())
        self.assertFalse(Draft202012Validator(schema).is_valid(program))
        broken = program | {"schemaVersion": "1.0.0"}
        with self.assertRaises(ValidationError):
            validate_program(broken)

    def test_rejects_malformed_inputs_and_ambiguous_definitions(self):
        program = fixture("al-rajhi")
        with self.assertRaises(ValidationError):
            evaluate(program, dict(amountSen=10000, mcc=None))
        with self.assertRaises(ValidationError):
            evaluate(program, dict(amountSen=10000, channel="OFFLINE"))
        for change in ("cap", "group", "rule", "fallback", "threshold", "window"):
            with self.subTest(change=change):
                broken = copy.deepcopy(program)
                groups = broken["rewardGroups"]
                rules = groups[0]["rules"]
                if change == "cap":
                    rules[1]["cap"]["limit"] = 100
                if change == "group":
                    groups.append(copy.deepcopy(groups[0]) | {"evaluation": "ADD_MATCHES"})
                if change == "rule":
                    rules[1]["id"] = rules[0]["id"]
                if change == "fallback":
                    rules.insert(0, rules.pop())
                if change == "threshold":
                    rules[0]["qualifyingSpendKey"] = "missing-key"
                if change == "window":
                    rules[0]["effective"] = {"dateBasis": "POSTING", "from": "2027-02-01",
                                             "through": "2027-01-01"}
                with self.assertRaises(ValueError):
                    validate_program(broken)
