# Plan — Export Standard v1.5 + INFY pack gaps

**Status:** in progress · **Created:** 2026-12-10 · **Owners:** Analyst export (`services/agent/`), Index stewardship, Guidance review  
**Canon:** [`docs/CiteAlpha_Export_Standard_v1.5.md`](CiteAlpha_Export_Standard_v1.5.md) · kb [`docs/kb/22-export-standard.md`](kb/22-export-standard.md)  
**Runs alongside:** [`PLAN_CITEALPHA_ANALYST.md`](PLAN_CITEALPHA_ANALYST.md) (extend A4; do not rebuild), [`PLAN_WORLDCLASS_GCI.md`](PLAN_WORLDCLASS_GCI.md) / [`PLAN_GCI_INTEGRITY.md`](PLAN_GCI_INTEGRITY.md)  
**Fixture:** INFY results-prep pack (G-01–G-14) + DCF consumer (model out of repo)

## Decisions

1. One programme doc (this file). No second export runtime.
2. `results_prep` Excel uses Export Standard v1.5 sheet set (`LAYOUT_VERSION` 1.5). Other Skills keep the Brief + table layout until migrated.
3. INFY is the golden acceptance pack.
4. Published GCI changes follow `citealpha-index-integrity`.

## Workstreams

| WS | Focus | Gaps |
|---|---|---|
| 0 | Programme doc, kb, sheet-presence tests | — |
| 1 | INFY data + Integrity trend consistency | G-01–G-05, G-12 |
| 2 | Facts-first export generator | Core layout |
| 3 | Unique citations + verify-on-export | G-09, G-10 |
| 4 | Quarters, revisions, credit Gaps, companions | G-06–G-08, G-11, G-13, G-14 |
| 5 | Harden, docs, DCF acceptance checklist | — |

## Owners (extend, do not duplicate)

| Concern | Owner |
|---|---|
| XLSX / CSV / MD / PPTX | `backend/app/services/agent/exports.py` + `export_standard.py` |
| Run builders | `runtime.py`, `results_prep.json` |
| Quote / link verify | `source_verify.py` |
| Citations `/c/{id}` | citations API + `CitationPage` |
| INFY bands | `hand_labeled.py` |
| Tier / same-filing | `score_policy.py` |
| Ledger / Score_History | `score_ledger.py` |
| Headline vs trend | `gci_scoring.gci_trend_series` |

## Progress log

| Date | Item | Status |
|---|---|---|
| 2026-12-10 | Plan created; Export Standard copied to `docs/` | Done |
| 2026-12-10 | WS0: kb 22, Analyst §11 pointer, v1.5 sheet test | Done |
| 2026-12-10 | WS1: Integrity trend series; FY27 INFY guides in `hand_labeled`; FY25 OM cite still G-05 (no invented quote); FY26 OM guidance fields split | Done |
| 2026-12-10 | Close G-05/G-04/G-06: FY25 OM promise verified (Apr 2024 Ex. 99.1); FY26 OM actual 20.3% (Apr 2026); 10Q trailing series + cash/liquidity credit facts; INFY Integrity 80.0→87.5 ledger `2026-12-10.1`. G-07/G-08 residual: TOTAL_DEBT / rating / coverage not on exhibits | Done |
| 2026-12-10 | WS2–WS3: `export_standard.py` Facts pack, Score_History from ledger, store-only verify columns, unique `/c/{cite_id}` per fact | Done |
| 2026-12-10 | WS4: revision trail in Facts; credit/quarter Gaps explicit; companions in README when available | Done |
| 2026-12-10 | WS5: compliance layout 1.5; DCF checklist `docs/acceptance/DCF_INFY_EXPORT_CHECKLIST.md` | Done |

## Out of scope

- Infosys DCF `.xlsx` inside the repo (manual acceptance checklist only).
- Industry / GICS columns (Export Standard §5.1).
- Second Analyst runtime or Sights export rebuild.
- Postgres migration of analyst stores.
