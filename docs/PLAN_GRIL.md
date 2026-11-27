# Plan — GCI-Relevance Identification Layer (GRIL) v2.0

Source: *CiteAlpha GRIL Consolidated Specification v2.0* (27 Nov 2026).
Owner map: extend `metric_catalog`, `disclosures`, `score_policy`, `commitments`; pure classify in `services/gril.py`. Do not fork a second scorer or extract client.

## Principle

GRIL decides whether a captured number matters. It does **not** move published GCI. Dual citation, confidence tiers, ledger and changelog still gate every published level (`citealpha-index-integrity`).

## In scope for Engineering (phased)

| Phase | What | Status |
|---|---|---|
| P1 | Relevance classes + formula link + Narrative Only tag; Core route respects non_relevant / conditional; personal + governance commitment types (out of Qual); universal/operating catalog rows that have no published scores yet | **Done 2026-11-27** |
| P2 | Reviewer H1/H2 confirm formula link and class on the labeling queue | Planned |
| P3 | Industry parameter packs by observation (India beachhead sectors first) | Planned — blocked on taxonomy deferral in `PLAN_GCI_CORE` until owner reopens |
| P4 | Sub-industry boundaries + parameter retirement lookback | Spec open items (§17) |

## Out of scope (will not build as written)

- All S&P sectors scored from day one (India beachhead + Core taxonomy deferral).
- Private issuers (SpaceX and peers) — listings plane only; GRIL tags `private_issuer` if asked.
- Governance / personal moves inside published GCI return.
- Assumed accounting totals without an accounting reviewer.

## Progress log

| Date | Change |
|---|---|
| 2026-11-27 | P1 shipped: `services/gril.py`; formula defaults + overrides; outcome fields `relevance_class` / `relevance_reason` / `formula_link`; reconcile annotates rows and returns `narrative_only`; Core reason codes for GRIL; commitment types `personal` / `governance` excluded from `qual_family`; catalog adds tax rate, ROCE, ROE, shares change, dividend payout, ASP growth, headcount growth. Tests: `tests/test_gril.py`. **Published levels unchanged.** |
