#!/usr/bin/env python3
"""Validate and evaluate one transaction against an opt-in v1.1 reward program."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schema/v1.1/reward-program.schema.json"
FORMATS = FormatChecker()
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
PROGRAM_VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FORMATS)
INPUT_VALIDATOR = Draft202012Validator(
    {
        "type": "object",
        "additionalProperties": False,
        "required": ["amountSen"],
        "properties": {
            "amountSen": {"type": "integer", "minimum": 0},
            "mcc": SCHEMA["$defs"]["match"]["properties"]["mccIn"]["items"],
            "merchantKey": SCHEMA["$defs"]["match"]["properties"]["merchantKeyIn"]["items"],
            "originalCurrency": SCHEMA["$defs"]["match"]["properties"]["originalCurrencyIn"]["items"],
            "merchantCountry": SCHEMA["$defs"]["match"]["properties"]["merchantCountryIn"]["items"],
            "channel": SCHEMA["$defs"]["match"]["properties"]["channelIn"]["items"],
            "paymentRoute": SCHEMA["$defs"]["match"]["properties"]["paymentRouteIn"]["items"],
            "isRecurring": {"type": "boolean"},
            "transactionDate": {"format": "date", "type": "string"},
            "postingDate": {"format": "date", "type": "string"},
            "transactionStatementCycle": {"type": "string", "minLength": 1},
            "postingStatementCycle": {"type": "string", "minLength": 1},
        },
    },
    format_checker=FORMATS,
)
STATE_VALIDATOR = Draft202012Validator({
    "type": "object",
    "additionalProperties": False,
    "properties": {name: {
        "type": "object",
        "additionalProperties": {
            "type": "object",
            "additionalProperties": False,
            "required": ["periodId", "amount"],
            "properties": {
                "periodId": {"type": "string", "minLength": 1},
                "amount": {"type": "integer", "minimum": 0},
            },
        },
    } for name in ("capUsed", "qualifyingSpendSen")},
})


def validate_program(program: dict) -> None:
    PROGRAM_VALIDATOR.validate(program)
    qualifying = [item["key"] for item in program.get("qualifyingSpend", [])]
    deferred = [item["id"] for item in program.get("deferredBenefits", [])]
    group_ids, rule_ids, caps = set(), set(), {}
    if len(qualifying) != len(set(qualifying)) or len(deferred) != len(set(deferred)):
        raise ValueError("Duplicate qualifying spend key or deferred benefit ID")
    for group in program["rewardGroups"]:
        if group["id"] in group_ids:
            raise ValueError(f"Duplicate group ID: {group['id']}")
        group_ids.add(group["id"])
        for index, rule in enumerate(group["rules"]):
            if rule["id"] in rule_ids:
                raise ValueError(f"Duplicate rule ID: {rule['id']}")
            rule_ids.add(rule["id"])
            if (group["evaluation"] == "FIRST_MATCH" and not rule["match"]
                    and index != len(group["rules"]) - 1):
                raise ValueError("Unrestricted FIRST_MATCH rule must be last")
            if (threshold := rule.get("qualifyingSpendKey")) and threshold not in qualifying:
                raise ValueError(f"Unknown qualifying spend key: {threshold}")
            if (window := rule.get("effective")) and window["from"] > window["through"]:
                raise ValueError("Invalid effective date range")
            if not (cap := rule.get("cap")):
                continue
            expected = "MYR_SEN" if cap["basis"] == "ELIGIBLE_SPEND" else group["unit"]
            if cap["unit"] != expected:
                raise ValueError(f"Cap {cap['key']} requires unit {expected}")
            if (existing := caps.get(cap["key"])) is not None:
                if existing != (group["id"], cap) or group["evaluation"] != "FIRST_MATCH":
                    raise ValueError(f"Cap {cap['key']} must be identical within one FIRST_MATCH group")
            caps[cap["key"]] = (group["id"], cap)


def match_facts(match: dict, tx: dict) -> tuple[bool, set[str]]:
    """Return whether the predicate is still possible, and its missing facts."""
    missing = set()
    for field, expected in match.items():
        if field == "isRecurring":
            fact, negated = field, False
        elif field.endswith("NotIn"):
            fact, negated = field[:-5], True
        else:
            fact, negated = field[:-2], False
        if fact not in tx:
            missing.add(fact)
        elif fact == "isRecurring":
            if tx[fact] != expected:
                return False, set()
        elif (tx[fact] in expected) == negated:
            return False, set()
    return True, missing


def period_id(definition: dict, tx: dict) -> tuple[str | None, str]:
    prefix = "transaction" if definition["dateBasis"] == "TRANSACTION" else "posting"
    if definition["period"] == "STATEMENT_CYCLE":
        field = prefix + "StatementCycle"
        return tx.get(field), field
    field = prefix + "Date"
    value = tx.get(field)
    return (value[:7] if value else None), field


def counter(state: dict, field: str, definition: dict, tx: dict) -> tuple[int | None, str]:
    period, date_field = period_id(definition, tx)
    if period is None:
        return None, date_field
    key = definition["key"]
    value = state.get(field, {}).get(key)
    if value is None or value["periodId"] != period:
        return None, f"{field}.{key}@{period}"
    return value["amount"], ""


def classify(rule: dict, tx: dict) -> tuple[bool, set[str]]:
    if tx["amountSen"] < rule.get("minPurchaseSen", 0):
        return False, set()
    possible, missing = match_facts(rule["match"], tx)
    if not possible:
        return False, set()
    if window := rule.get("effective"):
        field = "transactionDate" if window["dateBasis"] == "TRANSACTION" else "postingDate"
        date = tx.get(field)
        if date is None:
            missing.add(field)
        elif not window["from"] <= date <= window["through"]:
            return False, set()
    return True, missing


def calculate_rule(rule: dict, tx: dict, state: dict, qualifying: dict) -> tuple[int | None, set[str], dict]:
    """Apply eligibility and caps after classification, never return to fallback."""
    if key := rule.get("qualifyingSpendKey"):
        definition = qualifying[key]
        amount, missing = counter(state, "qualifyingSpendSen", definition, tx)
        if amount is None:
            return None, {missing}, {}
        if amount < definition["minimumSen"]:
            return 0, set(), {}
    amount = tx["amountSen"]
    award = rule["award"]
    spend_increment = award.get("spendIncrementSen", 1)
    reward_increment = award.get("rewardIncrement", 1)
    cap = rule.get("cap")
    used = 0
    # A zero award cannot consume a reward cap. An eligible-spend cap is different.
    raw_units = (amount // spend_increment * spend_increment) * award["units"] // award["perSpendSen"]
    if raw_units < reward_increment and (cap is None or cap["basis"] == "REWARD"):
        return 0, set(), {}
    if cap is not None:
        used, missing = counter(state, "capUsed", cap, tx)
        if used is None:
            return None, {missing}, {}
        room = max(cap["limit"] - used, 0)
        if cap["basis"] == "ELIGIBLE_SPEND":
            amount = min(amount, room)
    spend = amount // spend_increment * spend_increment
    units = spend * award["units"] // award["perSpendSen"]
    if cap is not None and cap["basis"] == "REWARD":
        units = min(units, room)
    units = units // reward_increment * reward_increment
    deltas = {}
    if cap is not None:
        delta = amount if cap["basis"] == "ELIGIBLE_SPEND" else units
        if delta:
            deltas[cap["key"]] = {"periodId": period_id(cap, tx)[0], "amount": delta}
    return units, set(), deltas


def evaluate(program: dict, tx: dict, state: dict | None = None) -> dict:
    """Return confirmed subtotals and unknown inputs, without guessing missing facts."""
    validate_program(program)
    INPUT_VALIDATOR.validate(tx)
    state = {} if state is None else state
    STATE_VALIDATOR.validate(state)
    qualifying = {item["key"]: item for item in program.get("qualifyingSpend", [])}
    confirmed, applied, deltas, missing = {}, [], {}, set()
    for group in program["rewardGroups"]:
        unit = group["unit"]
        confirmed.setdefault(unit, 0)
        exclusive = group["evaluation"] == "FIRST_MATCH"
        for rule in group["rules"]:
            possible, absent = classify(rule, tx)
            if not possible:
                continue
            if absent:
                missing.update(absent)
            else:
                units, absent, delta = calculate_rule(rule, tx, state, qualifying)
                missing.update(absent)
                if units is not None:
                    confirmed[unit] += units
                    applied.append({"ruleId": rule["id"], "unit": unit, "amount": units})
                    deltas.update(delta)
            if exclusive:
                break
    deferred = program.get("deferredBenefits", [])
    return {
        "cardId": program["cardId"],
        "availability": program["availability"],
        "status": "CONDITIONAL" if missing or deferred else "EXACT",
        "confirmed": confirmed,
        "missingInputs": sorted(missing),
        "deferredBenefits": deferred,
        "appliedRules": applied,
        "confirmedCapDeltas": deltas,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path)
    parser.add_argument("transaction", type=Path, nargs="?")
    parser.add_argument("--state", type=Path)
    args = parser.parse_args()
    program = json.loads(args.program.read_text(encoding="utf-8"))
    if args.transaction is None:
        if args.state:
            parser.error("--state requires a transaction")
        validate_program(program)
        print("Valid v1.1 reward program.")
    else:
        tx = json.loads(args.transaction.read_text(encoding="utf-8"))
        state = json.loads(args.state.read_text(encoding="utf-8")) if args.state else None
        print(json.dumps(evaluate(program, tx, state), indent=2))


if __name__ == "__main__":
    main()
