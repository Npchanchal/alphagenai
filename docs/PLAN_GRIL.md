# Plan — GCI-Relevance Identification Layer (GRIL) v2.0

Source: *CiteAlpha GRIL Consolidated Specification v2.0* (27 Nov 2026).
Owner map: `services/gril.py`, `score_policy`, `commitments`, `metric_catalog`, `disclosures`. Do not fork a second scorer or extract client.

## Principle

GRIL decides whether a captured number matters. It does **not** move published GCI. Dual citation, confidence tiers, ledger and changelog still gate every published level (`citealpha-index-integrity`).

Ship only what is needed by default. Everything else is **optional and customer-configurable**.

## Needed (always on — `INTELLENS_GRIL=1`, default)

| Item | Behaviour |
|---|---|
| Non-Relevant gate | Narrative / no number / no period / private issuer → never Core Quant |
| Conditional pending | Explicit `relevance_class=conditional` or `condition_state` blocks until satisfied |
| Personal / governance | Commitment types exist; never enter `qual_family` or published GCI |
| Core reason codes | `NARRATIVE_ONLY`, `PERSONAL_THREAD`, `GOVERNANCE_TRACK`, … |

Turn the whole gate off with `INTELLENS_GRIL=0` (rare).

## Optional / configurable (off by default — `INTELLENS_GRIL_EXTENDED=1`)

For customers who want the full GRIL layer:

| Item | Behaviour when on |
|---|---|
| Direct / Indirect classes | Filled on every reconcile row |
| Formula link | Stored on the row for audit |
| Narrative Only capture | Unknown-metric / no-period stubs on extract (`narrative_only`) |
| Extended catalog metrics | Tax rate, ROCE, ROE, shares change, dividend payout, ASP, headcount enter extract |

Flags appear on `GET /api/meta` → `feature_flags.INTELLENS_GRIL` / `INTELLENS_GRIL_EXTENDED`.

## Not building (as written in the full spec)

- All S&P sectors scored from day one
- Private-issuer universe (SpaceX)
- MECE industry packs / sub-industry boundaries / parameter retirement (spec §17 open)
- Reviewer H1/H2 UI (only if a customer on extended asks)

## Progress log

| Date | Change |
|---|---|
| 2026-11-27 | Needed vs optional split: `gril_core_enabled` / `gril_extended_enabled`; annotate + narrative + extended metrics only when extended; Core gate + personal/governance always. Tests updated. **Published levels unchanged.** |
| 2026-11-27 | P1 initial: `services/gril.py`, outcome fields, Core codes, commitment types, catalog rows, plan. |
