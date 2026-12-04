<div align="center">

# 🇲🇾 Malaysia Card Rewards

**An open, schema-validated JSON dataset of Malaysian credit, debit & prepaid card rewards — built to make life easier for Malaysian finance app developers.**

[![Validate and Build Catalog](https://github.com/wbtan7/malaysia-card-rewards/actions/workflows/validate-and-build.yml/badge.svg)](https://github.com/wbtan7/malaysia-card-rewards/actions/workflows/validate-and-build.yml)
[![Weekly T&C Watcher](https://github.com/wbtan7/malaysia-card-rewards/actions/workflows/tnc-watcher.yml/badge.svg)](https://github.com/wbtan7/malaysia-card-rewards/actions/workflows/tnc-watcher.yml)
![Schema](https://img.shields.io/badge/JSON%20Schema-v1.0.0%20(Draft%202020--12)-blue?style=flat)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[📦 Raw `catalog.json`](https://raw.githubusercontent.com/wbtan7/malaysia-card-rewards/main/dist/catalog.json) · [📐 Schema v1](schema/v1/card.schema.json) · [📖 Spec](SPEC.md) · [🧩 TS & Kotlin Types](types/) · [🃏 Browse Cards](cards/) · [🤝 Contribute](#-contributing)

</div>

---

**Reward programs v1.1 (preview):** [schema and reference calculator](docs/reward-program-v1.1.md). This is opt-in and does not change the v1.0 feed above.

## 💡 Why This Exists

### 1. Built for Malaysian Finance App Developers 🛠️
If you're building a Malaysian cashback tracker, budgeting app, card recommender, Telegram bot, or personal spreadsheet, you shouldn't have to spend weeks reading dozens of bank PDFs and hardcoding reward rules from scratch.

This repository gives you **one drop-in, community-maintained JSON catalog** (`dist/catalog.json`) that you can fetch directly over HTTPS or bundle into your app — complete with strict JSON Schema validation and automated T&C monitoring. (Originally created to power **[CashbackMaxx](https://github.com/wbtan7/CashbackMaxx)**, open for everyone to build on.)

### 2. Capturing Malaysia's Tricky Real-World T&C Gotchas 🔍
Beyond simple flat rates, the schema models the real-world edge cases that break naive scrapers:
- ⛽ **Setel vs. Physical Pump** — eligible on CIMB Petronas & UOB One, *excluded* on HLB Wise.
- 💊 **Pharmacies (MCC 5912)** — eligible on HLB Wise, *excluded* on UOB One Groceries.
- 📅 **Weekend vs. Weekday** — e.g., 15% Sat/Sun vs. 0.5% Mon–Fri.
- 🎟️ **Limited Vouchers & Expiry Dates** — travel promos with finite redemptions or campaign cutoffs.

```
cards/*.json  ──▶  build_catalog.py (JSON Schema CI)  ──▶  dist/catalog.json
                         ▲
                         │ PR update when bank T&C changes
                         │
            🕵️ Weekly T&C Watcher (SHA-256 hash diff ──▶ GitHub Issue)
```

---

## 🚀 Quick Start (Consume the Data)

Fetch the compiled catalog directly from GitHub Raw — no API key required:

```bash
curl -s https://raw.githubusercontent.com/wbtan7/malaysia-card-rewards/main/dist/catalog.json | jq '.cardCount'
```

### 🧩 What the Schema Models
- 🏷️ **Card Types & Networks**: `CREDIT`, `DEBIT`, `PREPAID` · `VISA`, `MASTERCARD`, `AMEX`, `UNIONPAY`, `MYDEBIT`
- 📆 **Cycles**: `STATEMENT`, `CALENDAR`, `CAMPAIGN`
- 🎯 **Matching Rules**: MCC allow/blocklists, merchant allow/blocklists, app requirements (`com.grabtaxi.passenger`, `com.setel.biz`)
- 📡 **Channels**: `contactlessOnly`, `physicalPosOnly`, `onlineOnly`, `overseasOnly`
- 📊 **Caps & Tiers**: `monthlyCap`, `sharedCapGroup`, `minTxAmount`, `minCycleSpend`, `lowerTierRate`, `isMarginalTier`, `weekdayRate`
- 🎟️ **Vouchers & Promos**: `maxRedemptionsPerCycle`, `validFrom`, `validUntil`
- 🔍 **Provenance**: Official issuer T&C URLs, `lastVerified` dates, and SHA-256 `contentHash`

---

## 🃏 Selected Card Examples

This table is not the full catalog. For the current list and rule details, use [`dist/catalog.json`](dist/catalog.json).

### 💳 Credit Cards
| Issuer | Card | Network | Cycle | Highlight |
| :--- | :--- | :---: | :---: | :--- |
| **UOB** | [UOB One Platinum](cards/uob-one-platinum.json) | Visa | Statement | 10% Petrol / Dining / Groceries / Grab (RM15 cap each, RM1.5k min) |
| **UOB** | [UOB One Classic](cards/uob-one-classic.json) | Visa | Statement | 10% Petrol / Dining / Groceries / Grab (RM10 cap each, RM800 min) |
| **Hong Leong Bank** | [HLB Wise](cards/hlb-wise.json) | Visa | Calendar | Weekend 15% Dining, 10% Groceries/Pharmacy & Physical Petrol |
| **Hong Leong Bank** | [HLB Essential](cards/hlb-essential.json) | Visa | Statement | Uncapped 0.5%–1% Shopping/Travel + 0.5% Insurance |
| **CIMB** | [CIMB Petronas Visa Infinite-i](cards/cimb-petronas-visa-infinite-i.json) | Visa | Statement | Up to 12% Petronas/Setel + 6% Dining/Groceries/Parking |
| **CIMB** | [CIMB Preferred Visa Infinite](cards/cimb-preferred-visa-infinite.json) | Visa | Statement | Base 1x local / 2x overseas BP (8x AUM campaign noted) |
| **Public Bank** | [Public Bank Quantum Visa](cards/public-bank-quantum-visa.json) | Visa | Statement | 1% Contactless (min RM100/tx, RM20 cap) |
| **Public Bank** | [Public Bank Quantum Master](cards/public-bank-quantum-mastercard.json) | Mastercard | Statement | 2% Overseas (min RM100/tx, RM20 cap) |
| **Maybank** | [Maybank Krisflyer Amex](cards/maybank-krisflyer-amex-platinum.json) | Amex | Statement | 1 mpd SIA/Scoot/KrisShop, 0.5 mpd Online/Overseas, 0.4 mpd Local |
| **Alliance Bank** | [Alliance Bank Virtual Credit Card](cards/alliance-bank-virtual-credit-card.json) | Visa | Statement | 8x TBP E-Wallet & Online (up to RM3k/cycle each), 3x Dining/Overseas |
| **Bank Muamalat** | [Bank Muamalat Eon Visa Infinite-i](cards/bank-muamalat-eon-visa-infinite-i.json) | Visa | Statement | 5% Contactless (RM50 cap) + 1% Uncapped Overseas POS |

### ✈️ Travel Debit & Prepaid Cards
| Issuer | Card | Type | FX Fee | Highlight |
| :--- | :--- | :---: | :---: | :--- |
| **Touch 'n Go** | [TNG eWallet Visa Travel Card](cards/tng-ewallet-visa-travel-card.json) | Prepaid | `0%` | Overseas POS 0.5% (RM2+) / 1.5% (RM150+) / 3% (RM300+) + Wed 1% Online |
| **YouTrip** | [YouTrip Malaysia](cards/youtrip-malaysia.json) | Prepaid | `0%` | 3% Overseas In-Store promo (capped RM25/calendar month) |
| **Ryt Bank** | [Ryt Card](cards/ryt-card.json) | Debit | `0%` | 1.2% Unlimited Overseas In-Store |
| **GXBank** | [GX Card](cards/gx-card.json) | Debit | `0%` | 1% Unlimited Overseas In-Store + 0.1% Local Retail |

---

## 🛠️ Local Development

```bash
# Validate all cards/*.json against schema & rebuild dist/catalog.json
python3 scripts/build_catalog.py

# Check official issuer T&C URLs for content changes
python3 scripts/check_tnc_updates.py
```

---

## 🔍 Issuer and Card Coverage

Run `python3 scripts/audit_coverage.py --due --limit 6` to plan the next evidence review. Use the [coverage audit runbook](docs/coverage/audit-runbook.md) or the [`$malaysia-card-coverage` Codex skill](.agents/skills/malaysia-card-coverage/SKILL.md) to review official issuer listings and terms. The existing T&C watcher remains separate.

## 🤝 Contributing

Spot a rate revision, a new travel promo, or a missing Malaysian card? PRs are super welcome!

1. ➕ Add or edit `cards/<card-slug>.json` (filename must match the `"id"` field).
2. 🔗 Include an official issuer T&C or product page URL in `sources[]` with `"lastVerified": "YYYY-MM-DD"`.
3. ✅ Run `python3 scripts/build_catalog.py` to validate and update `dist/catalog.json`.
4. 🚀 Open a Pull Request — GitHub Actions validates the schema and compiled catalog automatically.

---

## 📄 License

Licensed under the [MIT License](LICENSE) — free to use in open-source and commercial apps.
