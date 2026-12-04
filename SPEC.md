# Malaysia Card Rewards — Open Data Specification (`v1.1.0`)

This document defines the canonical data model, evaluation semantics, and versioning guarantees for the **Malaysia Card Rewards** JSON schema (`schema/v1/`).

> **v1.1.0 (backwards-compatible additive release)**: Added optional `availability` on cards, plus optional `paymentRoutes`, `paymentRoutesExclude`, `currencyExclude`, `countryExclude`, `capBasis`, `spendIncrementMyr`, and `rewardIncrementMyr` on rules. All `v1.0.0` card files and parsers remain 100% compatible.

---

## 1. Versioning & Compatibility Policy

- Schemas live under versioned directories: `schema/v1/card.schema.json` and `schema/v1/catalog.schema.json`.
- **Minor / Patch releases (`1.x.y`)**: strictly backwards-compatible (optional additive fields, new enum values documented in release notes, or new cards). Existing parsers MUST NOT break.
- **Major releases (`2.0.0`)**: breaking renames, removals, or semantic changes are published under a new directory (`schema/v2/`) while keeping `schema/v1/` intact.

---

## 2. Canonical Identifiers & Enums

### `issuerId`
Lowercase slug ending in `-my` for Malaysian issuers:
`uob-my`, `hlb-my`, `cimb-my`, `maybank-my`, `pbb-my`, `abmb-my`, `bmmb-my`, `tngd-my`, `youtrip-my`, `ryt-my`, `gxbank-my`.

### `categoryKey`
Every rule includes a canonical `categoryKey` alongside its display `categoryName`:
`DINING`, `GROCERIES`, `PHARMACY`, `CONVENIENCE`, `PETROL`, `EWALLET`, `ONLINE`, `OVERSEAS`, `CONTACTLESS`, `TRAVEL`, `INSURANCE`, `PARKING`, `TRANSPORT`, `RETAIL`, `OTHER`.

### `tierBasis`
- `CYCLE_SPEND` *(default)*: `minMonthlySpend` and `minCycleSpend` are evaluated against eligible spend accumulated in the current cycle.
- `STATEMENT_BALANCE`: evaluated against the card's qualifying statement balance (e.g., CIMB Petronas Visa Infinite-i).

---

## 3. Rule Evaluation Semantics

When evaluating a candidate transaction `(amount, mcc, merchantName, timestamp, isOnline, isContactless, isOverseas, appPackageName)` against a card:

1. **Date & Day-of-Week Eligibility**
   - Skip a rule if `validFrom` is set and `txDate < validFrom`, or if `validUntil` is set and `txDate > validUntil`.
   - Skip a rule if `daysOfWeek` is non-empty and `txDayOfWeek` is not in `daysOfWeek`.
2. **Channel & App Eligibility**
   - `contactlessOnly`: requires `isContactless == true`.
   - `physicalPosOnly`: requires `isOnline == false`.
   - `onlineOnly`: requires `isOnline == true`.
   - `overseasOnly`: requires `isOverseas == true`.
   - `requiresApp`: requires `appPackageName` to match the transaction's app package.
3. **MCC & Merchant Matching**
   - Check `mccExclude` (supports exact 4-digit MCC `"5912"` or inclusive ranges `"3000-3299"`) and `merchantsExclude` (case-insensitive substring match). If matched, skip the rule.
   - If `merchantsInclude` is non-empty, the merchant must match at least one entry.
   - Otherwise, if `matchAllRetail == false`, `mcc` must match `mccInclude`.
4. **Transaction Minimum**
   - Skip the rule if `minTxAmount > 0 && amount < minTxAmount`.
5. **Effective Rate Selection**
   - **Weekend/Weekday**: if `weekdayRate != null`, apply `ratePercent` on `SAT`/`SUN` and `weekdayRate` on `MON`–`FRI`.
   - **Spend/Balance Tiers**: if `minCycleSpend > 0`:
     - Measure `basisAmount` = category spend if `tierSpendByCategory == true`, else total cycle spend/statement balance.
     - If `isMarginalTier == false` (cliff tier): use `ratePercent` when `basisAmount >= minCycleSpend`, else `lowerTierRate`.
     - If `isMarginalTier == true` (marginal tier, e.g., Alliance Bank 8x up to RM3,000 then 1x): apply `lowerTierRate` to the portion up to `minCycleSpend` and `ratePercent` to the excess.
6. **Caps & Redemption Limits**
   - If `maxRedemptionsPerCycle > 0` and `redemptionsUsed >= maxRedemptionsPerCycle`, remaining reward for this rule is `0`.
   - Apply `monthlyCap` (sharing remaining quota across rules with the same `sharedCapGroup`) and card-wide `maxMonthlyCashbackCap` (`0` = uncapped).
7. **Tie-Breaking**
   - When multiple rules on the same card match (e.g., tiered `minTxAmount` rules or category + base retail), select the matching rule yielding the highest effective reward for the transaction.
