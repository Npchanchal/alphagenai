# INFY DCF acceptance checklist (non-code)

After regenerating `citealpha_results-prep_INFY_{as_of}_v1.5.xlsx` from Analyst:

1. Re-point the DCF **Guidance** sheet to the new pack (Delivery_Record / Facts lookups), not hard-coded cells where possible.
2. Confirm FY27 opening guide in the pack is the Apr-2026 band (not the Oct transcript alone).
3. Update **Inputs**: live NSE share price; diluted share count from SEBI shareholding (not net profit ÷ EPS).
4. Verify borrowings / cash bridge vs latest 20-F or condensed balance sheet; interim dividend record/payment dates.
5. Extract FY25–FY26 lease cash payments if still missing from Historicals.
6. Do **not** feed GCI headline into valuation — use guide/actual pairs and delivery bias only.
7. Confirm Sources `link_check` / `quote_in_doc_check` are not silently all `not run` without README disclosure.

Programme: `docs/PLAN_EXPORT_STANDARD.md`.
