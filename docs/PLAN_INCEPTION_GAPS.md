# Inception gaps — plan, architecture, and design

10 December 2026. Closes the 14 partial features and the 1 missing feature in `docs/research/CiteAlpha_Inception_to_Profit_2026-12-10`.

No new service, page, or filings client. Each gap extends the owner in `docs/kb/19-reuse-and-source-once.md`.

## What this does not do

A desk has not been timed, a second person has not re-read the batch-stamped corpus, finance has not typed a GSTIN, and no payment provider is wired. Those stay human steps. The product stops claiming they are done, and it stops shipping the behaviour that left the gap open. No published hand-labeled GCI moves. No actual is invented for a Nifty name.

## Architecture

```
Screener / dossier  → repository → score_policy.public rule + coverage status
Alerts              → notifications.queue_due_digests
Plans               → orgs.org_snapshot (finops only when finops_granted)
Pilot               → pilot_checklist workshop script → PilotChecklistPanel
Labels              → labeling.accept_draft (submitter ≠ accepter, every role)
Review stamp        → guidance_flags.score_meta → dossier header
Commercial          → billing (invoice, quote, payment reference, end reason)
                      legal (redistribution sentence on the terms)
                      quote coverage reads the score cache / dossier, writes no GCI
```

Browser calls go through `frontend/src/lib/api.ts`.

## Design, one gap at a time

| Gap | Owner | Solution |
|---|---|---|
| citealpha.com is the public host | `ProductsPage`, copy | The product list links only to `finops.citealpha.com`. It does not open FinOps as a page of this host. |
| Separate from books, GST, payouts | `orgs.py` | `finops` is not on Desk, Enterprise, or One-Stop. A row needs `finops_granted`. The One-Stop demo org keeps the grant so the sister product can still be tested. |
| Screener of publishable GCI only | `coverage.py`, `repository.py` | A public number requires `hand_labeled`. `extracted_verified` is `awaiting_review` and the figure is omitted. The engine may still compute a provisional level. It is not the index. Hand-labeled levels are unchanged. |
| Dossier source in under a minute | `CompanyDetailPage` | The guidance source is in the header, beside the tier and the as-of date. |
| Reviewer and review date | `score_policy` / `score_meta` | `review_stamp` is `batch_default` when every scored row is `analyst:nv` on 29 September 2026, otherwise `named`. The header says which. Stamps are not rewritten. |
| Two-person publication | `labeling.accept_draft` | The submitter cannot accept, including admin and owner. A second person still has to re-accept the batch corpus. The dossier does not call that corpus two-person reviewed. |
| GST invoice and a payment reference | `billing.py` | Every invoice carries taxable value, 18% GST, and CGST/SGST or IGST. It is a tax invoice only when both GSTINs are on the record. `POST …/payment` stores a reference a person typed. Checkout stays 403. |
| Workshop a second person can run | `pilot_checklist.py` | A 120-minute script is on the checklist. The founder is not a step. |
| Alert silent when nothing changed | `notifications.py` | A digest line is a stored change. A window with no change sends nothing and still advances the cadence. |
| Enterprise quote, One-Stop contract, Nifty-before-sold, PIT depth | `billing.create_quote` | A person types the rupee amount. Each company must be hand-labeled and Established or Deep. Enterprise and One-Stop also require a citeable point-in-time series. The pack is returned. A name that fails is not added. |
| Redistribution clause | `legal.py`, quote | Terms forbid presenting GCI as advice, a rating, or a call. A quote is not signable until that clause is accepted. |
| Renewal reason | `billing.end_subscription` | Ending a subscription requires a reason from a fixed list. `other` needs a note. |

## Order of implementation

1. Host and plan separation.
2. Public number rule and changelog (`display_fix`, no hand-labeled move, no ledger rows).
3. Dossier header: source link and review stamp.
4. Two-person accept.
5. Silent digest.
6. Workshop script.
7. Invoice tax lines, payment reference, quote, diligence gate, redistribution, end reason.
