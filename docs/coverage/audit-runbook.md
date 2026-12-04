# Repeatable Malaysia card audit

Use an LLM (or a human reviewer) to interpret live issuer evidence, and use Python/CI for repeatable bookkeeping. Neither a web page hash nor a successful build shows that every active card was found or that its rewards are modeled correctly.

## Cadence and scope

- Start a Codex session in this repo and invoke **`$malaysia-card-coverage`**, or give another LLM the [skill file](../../.agents/skills/malaysia-card-coverage/SKILL.md). Ask it to review six due issuers, classify each discovered card, and propose changes for review. Run a batch regularly; choose a larger batch to finish the initial sweep sooner. Run a specific pass when an issuer launches a card or the T&C watcher flags a document:

  ```bash
  python3 scripts/audit_coverage.py --due --limit 6
  python3 scripts/audit_coverage.py --issuer cimb --format json
  python3 scripts/audit_coverage.py --check
  ```

- Reconcile the **issuer universe** when due (default 90 days): compare live PIDM, BNM and ABM against [the bank matrix](bank-coverage-matrix.md) and [the audit registry](audit-registry.json). Keep licensed bank entities, actual consumer card programs, DFIs and non-bank issuers distinct. Check PayNet for leads, then confirm them with the issuer. Add newly found organizations as review targets; keep negative evidence for commercial-only, withdrawn or not-verified entities rather than silently dropping them. Set `universe.reviewedOn` only after reviewing the listed regulator and network sources; the roster is a baseline, not a guaranteed all-issuer denominator.
- For each issuer, compare the complete local credit/debit/prepaid range across product listings, current application pages, disclosures, terms and announcements. Bank co-brands are tracked under their legal issuer where appropriate. Include restricted/legacy products but do not call them open. Use the site’s public interface within its rules; failed or inaccessible sources are a blocker, not evidence of absence.
- [Merchantrade](merchantrade.md) and [additional non-bank cards](non-bank-card-coverage.md) are separate from the PIDM bank count. Use live issuer terms for amounts and do not republish aggregator copy.

## Record what was checked

One entry in `audit-registry.json` defines a work item. Use stable group IDs; list any machine-readable `issuerId` aliases under `catalogIssuerIds` so they resolve to the right group. `inventory` points at a Markdown inventory or the bank matrix; optional `sources` are entry points. Add a registry entry or alias in the same PR when onboarding a new issuer.

Write `docs/coverage/reviews/<issuer-id>.json` after reviewing evidence. The [GXBank example](reviews/gxbank.json) intentionally records a partial first pass. Do not use fetch time as a substitute for having checked content.

| Field | Meaning |
| --- | --- |
| `issuer`, `checkedOn`, `sources`, `notes` | Registry ID, UTC calendar date of review (YYYY-MM-DD), reviewed HTTPS sources, evidence and gaps. |
| `status` | `complete` when the bank's relevant product range was enumerated and each found card classified; `partial` for incomplete evidence; `blocked` when sources prevented review. A justified no-active-card result can use an empty product array. |
| `products[]` | Stable `id`, `name`, official `sources`, optional `notes`, and the two independent states below. One row may own multiple catalog IDs for a genuine multi-network product family. |
| `availability` | `open`, `issuer-listed`, `restricted`, `closed`, or `unknown`. |
| `catalogStatus`, `cardIds` | `catalog` or `partial` with IDs for records present in the checkout, otherwise `inventory-only` or `no-reward` with an empty list. Link drafts in notes until their card records land. |

A status of `complete` refers to source review, not calculator completeness. The queue marks an issuer due if never reviewed, partial/blocked, stale, or its catalog has new unmapped products. Unknown catalog issuer aliases appear as coverage gaps. Open gaps do not fail CI; malformed records, duplicates, invalid dates and wrong-issuer links do. Use `--as-of YYYY-MM-DD` for a repeatable dated check.

## Automation boundary

The existing Weekly T&C Watcher detects content changes only for already-known source URLs with a stored hash. Its job summary reports baseline coverage, failed fetches and cataloged expiries within 30 days; it does not turn those into change issues. Use a human-reviewed, bounded baseline batch before relying on alerts. Do not use a newly fetched hash alone to update a source's `lastVerified` date. It does not find new products or interpret changes. The **Coverage Review Queue** GitHub Action runs on demand and prints the local queue; existing PR CI validates the evidence records. Neither runs a model or updates the registry/catalog automatically.

Start with interactive LLM batches. If you later schedule an LLM run, have it produce an evidence report or draft PR, with no automatic merges, no changes on uncertain evidence, and a bounded issuer batch and budget. Reuse the existing T&C watcher for change signals rather than setting up a second web scraper.
