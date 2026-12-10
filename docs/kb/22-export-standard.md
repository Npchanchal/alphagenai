# 22 — Export Standard v1.5

Downloadable Analyst packs (Excel, CSV, MD, PDF, PPTX) for equity, credit, IR and risk. Full text: [`docs/CiteAlpha_Export_Standard_v1.5.md`](../CiteAlpha_Export_Standard_v1.5.md). Programme: [`docs/PLAN_EXPORT_STANDARD.md`](../PLAN_EXPORT_STANDARD.md).

## Layout

`results_prep` ships layout **1.5** (`exports.LAYOUT_VERSION` / `export_standard.V15_LAYOUT`). Required sheets: README, Delivery_Record, Guidance_History, Quarterly, Score_History, Commentary, Facts, Gaps, Flags, Sources. Facts is the only source of truth; views look up by `fact_id`.

Other Skills keep the Brief + dynamic table + Sources + Evidence receipt layout until migrated.

## Naming

`citealpha_{pack}_{company_key}_{as_of}_v{layout}.{ext}`. Companion CSVs: `_facts`, `_gaps`, `_flags`, `_company`, `_score_history`.

## Owners

| Piece | File |
|---|---|
| Pack builder (Facts, Gaps, Flags, views) | `backend/app/services/agent/export_standard.py` |
| Render / filename | `backend/app/services/agent/exports.py` |
| Verify columns | `backend/app/services/source_verify.py` |
| Score_History | `backend/app/services/score_ledger.py` |

## INFY acceptance gaps (G-01–G-14)

Tracked in the results-prep Gaps sheet and `PLAN_EXPORT_STANDARD.md`. High: FY27 guides, margin history, quarterly series, unique snippets, link/quote checks.
