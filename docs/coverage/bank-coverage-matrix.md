# Bank coverage reconciliation: 2026-12-04

The [PIDM member-bank list](https://www.pidm.gov.my/general/how-we-protect-you/member-banks) gives a reproducible denominator for Malaysian commercial and Islamic banking entities, including digital banks. It lists **45 legal entities** (27 conventional and 18 Islamic). Group rows below combine affiliated entities but count each legal entity once. The [BNM directory](https://www.bnm.gov.my/directories/financial-service-providers-fsp-directory/) and [ABM member list](https://www.abm.org.my/about-us/abm-members/) were used to check classification, not to infer card availability from a licence or network participation.

- **34** entities map to a group with a personal-card inventory. That is group-level indexing, not proof that each legal entity offers a card or that every product is documented.
- **1** maps to a commercial-only inventory (Citi); **1** has a documented local debit-card withdrawal (KFH); for the remaining **9** no locally issued consumer card was verified from the Malaysia listing and published business scope. That last status is not proof of non-existence.
- Calculator status is determined separately by the [generated catalog](../../dist/catalog.json). Source terms and coverage exceptions belong in [the roadmap](https://github.com/wbtan7/malaysia-card-rewards/issues/31).

## PIDM member list mapping

| PIDM entity or entities | Count | Personal-card coverage |
| --- | ---: | --- |
| Affin Bank; Affin Islamic Bank | 2 | [Group inventory](affin.md) |
| Alliance Bank Malaysia; Alliance Islamic Bank | 2 | [Group inventory](alliance-bank.md) |
| AmBank (M); AmBank Islamic | 2 | [Group inventory](ambank.md) |
| Bangkok Bank Berhad | 1 | Not verified; [Malaysia business offering](https://www.bangkokbank.com/en/international-banking/asean/malaysia-business-banking), not Thailand retail cards. |
| Bank of America Malaysia | 1 | Not verified; ABM-listed Malaysian entity, not US consumer cards. |
| Bank of China (Malaysia) | 1 | [Inventory](bank-of-china.md); locally issued debit products, not other jurisdictions’ credit cards. |
| BNP Paribas Malaysia | 1 | Not verified; ABM-listed Malaysian entity. |
| Boost Bank | 1 | [Inventory](boost-bank.md) |
| China Construction Bank (Malaysia) | 1 | Not verified; ABM-listed Malaysian entity, not mainland Chinese cards. |
| CIMB Bank; CIMB Islamic Bank | 2 | [Group inventory](cimb.md) |
| Citibank Berhad | 1 | [Commercial-only inventory](citi.md); consumer business transferred to UOB. |
| Deutsche Bank (Malaysia) | 1 | Not verified; [BNM institution profile](https://www.bnm.gov.my/en/directories/financial-service-providers-fsp-directory/deutsche-bank-malaysia-berhad/) describes corporate and institutional contacts. |
| GX Bank | 1 | [Inventory](gxbank.md) |
| Hong Leong Bank; Hong Leong Islamic Bank | 2 | [Group inventory](hong-leong-bank.md) |
| HSBC Bank Malaysia; HSBC Amanah Malaysia | 2 | [Group inventory](hsbc.md) |
| Industrial and Commercial Bank of China (Malaysia) | 1 | [Inventory](icbc.md) |
| J.P. Morgan Chase Bank Berhad | 1 | Not verified; ABM-listed Malaysian entity, not US Chase cards. |
| Malayan Banking; Maybank Islamic | 2 | [Group inventory](maybank.md); MAE Visa Debit is already listed. |
| Mizuho Bank (Malaysia) | 1 | Not verified; [Malaysia operation](https://www.mizuhogroup.com/asia-pacific/malaysia). |
| MUFG Bank (Malaysia) | 1 | Not verified; [Malaysia operation](https://www.bk.mufg.jp/malaysia/index.html). |
| OCBC Bank (Malaysia); OCBC Al-Amin Bank | 2 | [Group inventory](ocbc.md) |
| Public Bank; Public Islamic Bank | 2 | [Group inventory](public-bank.md) |
| RHB Bank; RHB Islamic Bank | 2 | [Group inventory](rhb.md) |
| Standard Chartered Bank Malaysia; Standard Chartered Saadiq | 2 | [Group inventory](standard-chartered.md) |
| Sumitomo Mitsui Banking Corporation Malaysia | 1 | Not verified; [Malaysia operation](https://www.smbc.co.jp/asia/malaysia/), not Japan retail cards. |
| United Overseas Bank (Malaysia) | 1 | [Inventory](uob.md) |
| YTL Digital Bank (Ryt Bank) | 1 | [Inventory](ryt-bank.md) |
| AEON Bank (M) | 1 | [Inventory](aeon-bank.md) |
| Al Rajhi Banking & Investment Corporation (Malaysia) | 1 | [Inventory](al-rajhi.md) |
| Bank Islam Malaysia | 1 | [Inventory](bank-islam.md) |
| Bank Muamalat Malaysia | 1 | [Inventory](bank-muamalat.md) |
| KAF Digital Bank | 1 | [Inventory](kaf-digital-bank.md) |
| MBSB Bank | 1 | [Inventory](mbsb.md) |
| Kuwait Finance House (Malaysia) | 1 | Local debit-card services [discontinued effective 31 October 2026](https://www.kfh.com.my/malaysia/personal/announcements/Discontinuation-of-Banking-Services---MyDebit--KFH-Cash-Recycler-Machines-Services---KFH-Debit-Card-i.html). |

## Development financial institutions (separate denominator)

[BNM lists six prescribed DFIs](https://www.bnm.gov.my/directories/financial-service-providers-fsp-directory/?institution=developmentfinancialinstitutions). [Agrobank](agrobank.md), [Bank Rakyat](bank-rakyat.md) and [BSN](bsn.md) have inventories. The BNM entries for Bank Pembangunan Malaysia, EXIM Bank and SME Bank do not show a consumer credit/debit card issuer designation; no Malaysian consumer card was verified for those entities in this pass. Labuan licences, investment-only banks, and non-bank prepaid issuers are not included in the PIDM count. A co-brand can belong to a non-bank issuer even if its brand is a bank.
