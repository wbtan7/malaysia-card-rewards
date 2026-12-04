# Opt-in reward programs (v1.1 preview)

This implements the first phase of the [reward eligibility proposal](proposals/v2-reward-eligibility.md) under the name **v1.1**. It is a separate, executable format, not a drop-in replacement for v1.0. The current `cards/`, v1 schemas, and `dist/catalog.json` are unchanged. Only a consumer that explicitly supports both `schemaVersion: "1.1.0"` and `kind: "REWARD_PROGRAM"` may interpret these programs. Do not select a parser by major version alone.

## Run it

```sh
python3 -m pip install jsonschema
python3 scripts/evaluate_rewards_v11.py tests/fixtures/rewards_v11/tng.json
python3 scripts/evaluate_rewards_v11.py tests/fixtures/rewards_v11/tng.json \
  tests/fixtures/rewards_v11/tng-physical-transaction.json
python3 -m unittest discover -s tests
```

The second command returns 960 sen (RM9.60) in the synthetic test. Removing `paymentRoute` makes the result conditional; setting it to `DEVICE_WALLET` or `QR` produces an exact zero for **that campaign**. The fixture assumes active campaign funding, an activated card, and otherwise eligible spend. The fixtures are deliberately incomplete examples, not issuer-verified production card programs or recommendations.

## Contract

- `amountSen` is the issuer-relevant amount in MYR sen, supplied by the caller after conversion. Supply merchant country, original ISO currency, channel, payment route, recurring status and MCC separately when known. Omit unknown fields. Do not infer a physical card from offline, contactless or a selected reward category. `merchantKey` is a curated lower-case slug, not a display-name substring.
- Predicate fields are ANDed; list members are ORed. A known mismatch rules out the predicate even when other inputs are missing. Missing facts cannot satisfy a negative predicate.
- Groups are explicitly additive to each other. Inside a `FIRST_MATCH` group the first potentially matching rule owns the transaction. If it is unknown, defer the group; if its cap is exhausted or its threshold fails, the group pays zero without trying other retail. `ADD_MATCHES` evaluates each rule independently.
- For a spend cap, clamp eligible spend, then round spend down to the optional increment, then calculate the native reward. For a reward cap, calculate the native reward then clamp it. Floor the final result to the optional reward increment. Rates use integers, and caps track sen or native units. A spend cap consumes the unrounded eligible spend after clamping, which can differ from the earning basis. Do not encode issuer rounding that differs from this order.
- `--state` accepts maps `capUsed` and `qualifyingSpendSen`, keyed by the program's counter keys, with values such as `{"periodId":"2027-01","amount":16000}`. Calendar periods use the configured local transaction or posting date. Statement periods use an explicit `transactionStatementCycle` or `postingStatementCycle` supplied by the caller; dates alone cannot reveal an issuer's statement cycle. A cap snapshot reflects usage **before** this purchase. A qualifying-spend snapshot reflects the issuer's finalized total for that period, including this transaction if it counts according to the bucket's own `match`. The caller computes those snapshots for the correct card or account and supplies zero explicitly if verified. The evaluator does not maintain a ledger, infer ordering, or add a transaction to qualifying spend itself.
- A shared cap key must have identical definitions within one exclusive group. Cross-group sharing is rejected because an unknown award could affect other groups' available headroom. Dates are inclusive. Reversals, campaign-pool exhaustion and payouts are outside this reference evaluator.
- `confirmed` is a subtotal per native unit, not necessarily the total. Never use a `CONDITIONAL` result for unconditional ranking or automatically apply its partial cap deltas to a ledger. Availability is separate from earning on an existing card. `deferredBenefits` exposes unmodeled rewards such as Mutual Gold's birthday accrual without assigning them a transaction reward.

## Rollout

No live v1.1 feed or Android import is enabled here. The next card PRs can add separately validated programs after official terms have been verified. Consumer integration needs parity tests on the same transaction facts, including unknown routes. Do not publish the birthday bonus or the EVOL period-boundary behavior until the remaining issuer questions are resolved.
