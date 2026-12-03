# Malaysia Card Rewards — Open Data Catalog

An open, schema-validated JSON dataset of **Malaysian credit, debit, and prepaid card** cashback, points, miles, and travel campaign rules — built for [CashbackMaxx](https://github.com/wbtan7/CashbackMaxx) and any other Malaysian personal finance app.

## Why a Structured Open Dataset?

Malaysian bank T&C pages and PDFs change frequently and often hide critical edge cases (e.g., weekend vs. weekday rates, marginal vs. cliff tiers, shared category caps, Setel vs. physical petrol pumps, limited voucher redemptions, and temporary overseas travel campaigns).

Instead of fragile live HTML scraping inside apps, this repository uses a **PR-reviewed open data catalog + automated T&C change watcher**:

1. **One JSON file per card** in [`cards/`](cards/), validated against [`schema/card.schema.json`](schema/card.schema.json) (JSON Schema Draft 2020-12).
2. **Compiled catalog** at [`dist/catalog.json`](dist/catalog.json) — ready to consume directly via raw GitHub URL:
   ```
   https://raw.githubusercontent.com/wbtan7/malaysia-card-rewards/main/dist/catalog.json
   ```
3. **Automated Weekly T&C Watcher** ([`.github/workflows/tnc-watcher.yml`](.github/workflows/tnc-watcher.yml)) hashes official issuer T&C pages/PDFs every Monday and opens a GitHub Issue whenever a bank updates its T&C document so rules can be reviewed and updated via PR.

## Supported Card Types & Rule Features

- **Card types**: `CREDIT`, `DEBIT`, `PREPAID`
- **Networks**: `VISA`, `MASTERCARD`, `AMEX`, `UNIONPAY`, `MYDEBIT`
- **Cycles**: `STATEMENT`, `CALENDAR`, `CAMPAIGN`
- **Rule capabilities**:
  - Category MCC inclusion/exclusion & merchant allowlist/blocklist
  - Channel constraints (`contactlessOnly`, `physicalPosOnly`, `onlineOnly`, `overseasOnly`)
  - Shared category caps (`sharedCapGroup`)
  - Per-transaction minimums (`minTxAmount`) and cycle spend tiers (`minCycleSpend`, `lowerTierRate`, `isMarginalTier`, `tierSpendByCategory`)
  - Weekend vs. weekday rates (`weekdayRate`)
  - Limited-redemption vouchers & campaign expiry dates (`maxRedemptionsPerCycle`, `validFrom`, `validUntil`)

## Local Validation & Build

```bash
python3 scripts/build_catalog.py
```

To check issuer T&C URLs locally:

```bash
python3 scripts/check_tnc_updates.py
```

## Contributing

1. Add or edit a card JSON file under `cards/<card-slug>.json` (filename must match `id`).
2. Include at least one official issuer T&C or product page URL in `sources[]` with `lastVerified` (`YYYY-MM-DD`).
3. Run `python3 scripts/build_catalog.py` to validate and rebuild `dist/catalog.json`.
4. Open a Pull Request — GitHub Actions will validate the schema and catalog automatically.
