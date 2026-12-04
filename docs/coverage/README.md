# Malaysia card issuer coverage, first pass

Reviewed 2026-12-03. The rows below link to issuer-sourced inventory pull requests. An inventory answer establishes what an issuer lists or documents; it does not prove a product is open for new applications or supported by the rewards calculator.

| Issuer group | Inventory |
| --- | --- |
| Maybank | [#1](https://github.com/wbtan7/malaysia-card-rewards/pull/1) |
| RHB | [#3](https://github.com/wbtan7/malaysia-card-rewards/pull/3) |
| MBSB | [#4](https://github.com/wbtan7/malaysia-card-rewards/pull/4) |
| Public Bank | [#5](https://github.com/wbtan7/malaysia-card-rewards/pull/5) |
| Agrobank | [#6](https://github.com/wbtan7/malaysia-card-rewards/pull/6) |
| Alliance Bank | [#7](https://github.com/wbtan7/malaysia-card-rewards/pull/7) |
| HSBC | [#8](https://github.com/wbtan7/malaysia-card-rewards/pull/8) |
| Standard Chartered | [#9](https://github.com/wbtan7/malaysia-card-rewards/pull/9) |
| Bank of China | [#10](https://github.com/wbtan7/malaysia-card-rewards/pull/10) |
| GXBank | [#11](https://github.com/wbtan7/malaysia-card-rewards/pull/11) |
| UOB | [#12](https://github.com/wbtan7/malaysia-card-rewards/pull/12) |
| Bank Rakyat | [#13](https://github.com/wbtan7/malaysia-card-rewards/pull/13) |
| Hong Leong Bank | [#14](https://github.com/wbtan7/malaysia-card-rewards/pull/14) |
| Bank Muamalat | [#15](https://github.com/wbtan7/malaysia-card-rewards/pull/15) |
| Ryt Bank | [#16](https://github.com/wbtan7/malaysia-card-rewards/pull/16) |
| KAF Digital Bank | [#17](https://github.com/wbtan7/malaysia-card-rewards/pull/17) |
| AFFIN | [#18](https://github.com/wbtan7/malaysia-card-rewards/pull/18) |
| Boost Bank | [#19](https://github.com/wbtan7/malaysia-card-rewards/pull/19) |
| AmBank | [#20](https://github.com/wbtan7/malaysia-card-rewards/pull/20) |
| Al Rajhi | [#21](https://github.com/wbtan7/malaysia-card-rewards/pull/21) |
| CIMB | [#22](https://github.com/wbtan7/malaysia-card-rewards/pull/22) |
| Citi (commercial only) | [#30](https://github.com/wbtan7/malaysia-card-rewards/pull/30) |
| AEON Bank | [#23](https://github.com/wbtan7/malaysia-card-rewards/pull/23) |
| AEON Credit | [#24](https://github.com/wbtan7/malaysia-card-rewards/pull/24) |
| BSN | [#25](https://github.com/wbtan7/malaysia-card-rewards/pull/25) |
| OCBC | [#26](https://github.com/wbtan7/malaysia-card-rewards/pull/26) |
| Bank Islam | [#27](https://github.com/wbtan7/malaysia-card-rewards/pull/27) |
| ICBC | [#28](https://github.com/wbtan7/malaysia-card-rewards/pull/28) |

## Coverage boundary

For repeated checks, use the [audit runbook](audit-runbook.md). See also [Merchantrade](merchantrade.md) and [additional non-bank cards](non-bank-card-coverage.md).

See the [bank coverage reconciliation](bank-coverage-matrix.md) for every PIDM member bank and the separate development-bank check.

- Scope is Malaysian-issued credit, debit and prepaid cards. Conventional and Islamic entities within one group are usually in the same inventory. Legacy, invitation-only and business cards are identified where the issuer states those restrictions.
- Use the [Bank Negara Financial Service Providers Directory](https://www.bnm.gov.my/directories/financial-service-providers-fsp-directory/) and [ABM member list](https://www.abm.org.my/about-us/abm-members/) to cross-check the issuer universe. [PayNet’s MyDebit participant list](https://paynet.my/business-solutions/mydebit.html) is an additional check; participation is not evidence of a currently available personal card. A bank licence alone does not establish a retail card programme. This is a coverage snapshot, not a claim to cover every available card or non-bank prepaid programme.
- [Citi transferred its Malaysia consumer banking and credit card business](https://www.citigroup.com/global/news/press-release/2022/citi-completes-sale-of-malaysia-and-thailand-consumer-banking-to-uob-group) to UOB. This is not a claim about Citi's institutional charge-card products.
- KFH Malaysia [announced discontinuation](https://www.kfh.com.my/malaysia/personal/announcements/Discontinuation-of-Banking-Services---MyDebit--KFH-Cash-Recycler-Machines-Services---KFH-Debit-Card-i.html) of its debit card and MyDebit services effective 31 October 2026; do not treat its older product terms as an active card.
- Verify availability and reward rules against the issuer, not an aggregator. Avoid zero-rate placeholders for unknown rewards.

## Calculator rules are a separate review

[CIMB Platinum draft #2](https://github.com/wbtan7/malaysia-card-rewards/pull/2) adds three points estimates, not full eligibility simulation. For example, CIMB Cash Rebate Platinum's threshold is statement balance rather than purchase spend, and Maybank's rounded monthly payout is not a per-transaction rounding rule. Until the calculator supports those mechanics, keep issuer-verified inventories separate from machine-calculated rewards.
