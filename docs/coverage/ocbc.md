# OCBC Malaysia card coverage

Reviewed 2026-12-03. The lists below reflect the cited issuer sources; they do not guarantee approval, open issuance, or stock. This inventory is not consumed by the rewards calculator and does not assert rewards.

## Credit

[Issuer source](https://www.ocbc.com.my/personal-banking/cards/credit-cards)

- [OCBC Premier Voyage Mastercard](https://www.ocbc.com.my/personal-banking/premier-banking/grow-your-wealth/cards/premier-voyage-mastercard)
- OCBC 90°N Visa Card
- OCBC 365 Mastercard
- OCBC Great Eastern Platinum Mastercard
- OCBC Cashflo Mastercard
- OCBC Titanium Mastercard
- [OCBC World Mastercard](https://www.ocbc.com.my/personal-banking/cards/world-mastercard) (issuer lists product information; open new applications not inferred)

## Debit

[Issuer source](https://www.ocbc.com.my/personal-banking/cards/debit-cards)

- OCBC Debit Card (issuer links OCBC 360 Account/-i)
- OCBC Premier Debit Card

The same debit index also lists limited-edition OCBC Debit Cards. The [Mickey Mouse example](https://www.ocbc.com.my/personal-banking/campaign/mickeygolocal.page) had a claim deadline of 30 November 2026 and is not counted as a separate current family. No standalone prepaid card was identified in the cited lists.

## Schema v1 data conversion: first batch

- Added `ocbc-world-mastercard`, `ocbc-90n-visa`, and `ocbc-premier-voyage-mastercard` verified directly against official `ocbc.com.my` product pages and notices (cross-checked against the 7 OCBC credit cards discovered on DuitGain).
- Deferred:
  - **OCBC 365 Mastercard**: 10x weekend / 5x weekday OCBC$ on Dining/Grocery/Shopping (20,000 OCBC$ shared cap then 1x) + 1x Utilities/Petrol/Insurance — needs official OCBC$ cash-credit ratio from T&C PDF and post-cap 1x fallback.
  - **OCBC Titanium Mastercard**: 12x OCBC$ on Double Dates (1.1–12.12) & Pay Day (25th) / 6x other days on Online & e-Wallet — requires day-of-month predicates.
  - **OCBC Great Eastern Platinum Mastercard**: 2.5% Great Eastern insurance (RM100 annual cap) + 0.1% other retail — requires annual cap tracking.
  - **OCBC Cashflo Mastercard**: 0% Auto-IPP card with no cashback/points rewards (no zero-rate placeholder).
