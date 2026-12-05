# 20 — Guidance problems taxonomy (CiteAlpha map)

Canonical map from **how companies game guidance** to **what CiteAlpha measures**. Full narrative, tables, and figures: `docs/review/Guidance_Problems_GCI_Algorithms_Taxonomy_05_Dec_2026.md` (+ PDF / Word).

Rule: `guidance-problems` · Skill: `citealpha-guidance-problems` · Agent: `guidance-problems-analyst`.

## Six buckets

| Bucket | Theme | Examples |
|---|---|---|
| A Setting | How the guide is designed | Sandbagging, empty ranges, false precision, cherry-picking, qualitative fog |
| B Revising | How the guide moves | Walk-downs/ups, silent withdrawal, delayed/unbundled updates |
| C Measuring | Definition / basis games | Definition shift, GAAP↔non-GAAP, restatement, perimeter, commitment mix-up |
| D Disclosing | Fairness of communication | Selective disclosure, cadence, transcript vs filing |
| E Incentives | Real-economy distortion | Meet-or-beat cuts, channel stuffing, comp gaming, reputation theatre |
| F System | Market / India effects | Whispers, beat ≠ delivery, withdrawal vacuum, India opacity, no-guidance ambiguity |

## Product surfaces (do not mash)

| Question | Surface | Owner | Moves GCI? |
|---|---|---|---|
| Deliver the promise? | GCI headline v4 | `gci_scoring` | Yes (governed) |
| Above/below midpoint? | Guidance Bias | `guidance_profile.guidance_bias` | No |
| Wide / easy ranges? | Guidance Setting | `guidance_profile.guidance_setting` | No |
| Walk-downs? | Revision Discipline + profile labels | `revision_discipline` | No |
| Withdraw / redefine / restate? | Audit flags W/R/D | `guidance_flags` (analyst-set) | Yes when set |
| Multi-year / qualitative? | Commitment Delivery / Qual | `commitments` | No (Qual shadow) |
| No numeric guidance? | Coverage reason | `coverage` | No — not a miss |

## Hard rules

1. A **beat is not proof of good forecasting** — large beats decay on v4; Bias/Setting describe the pattern.
2. **Never score the final revision** as the GCI row — opening band is the promise; revisions → RevDisc.
3. **Silence is not a miss** — India no-guidance stays coverage.
4. **Companions never feed the GCI** (`part_of_gci: false`).
5. **Audit flags are analyst-set**; heuristics only enqueue.
6. Basis / unit / scope mismatch → row **unscored**, not forced.
7. Any algorithm promotion: gate 8 + ledger + changelog (`citealpha-index-integrity`).

## Anti-gaming checklist (candidate rulesets)

No sandbag reward · no empty-range reward · opening-band promise · direction in Bias · discrete governance flags · India silence ≠ miss · index-integrity on publish.

## Best stack (headline + companions)

Plan: `docs/PLAN_GCI_INTEGRITY.md` · `algorithm_id` `gci_integrity_v1` · `INTEGRITY_ENGINE_APPROVED` (gate 8 + ledger `2026-12-05.1` + changelog).

| Layer | Method / params | Status |
|---|---|---|
| Headline (**published**) | **GCI Verity** v1 (`integrity`) = Span/Range-P locked: α=0.2, width_charge 0.1, c=12.5, allowance 0.2, opening vintage, h=3, e_k=min(n,5) | Live (`INTEGRITY_ENGINE_APPROVED`, ledger `2026-12-05.1`) |
| Headline (retired comparison) | **GCI Canon** v4 (`classic`): α=0.35, β=1.25, γ_miss=1.4, beat floor 60, width floor 0.1 pp | Workbench only |
| Bias / Setting / RevDisc (+ left-range) / Visibility / Continuity / Qual | `guidance_profile` companions | Preview; never feed GCI |
| Diagnosis | `integrity_diagnosis` on companions / integrity routes | Preview |
| Flags | W/R −15, D −10 analyst-set | Live |
| Silence | Coverage — not scored | Live |

## Find problems from a calculated GCI

Do not diagnose from the scalar alone. Sequence: coverage → tier → row labels (`met`/`exceeded`/`missed`/`dropped`) → Bias / Setting / RevDisc → audit flags → divergences / metric breadth. Full decision tree: review pack § “How to find these problems from a calculated GCI”. Owner: `guidance_profile.integrity_diagnosis` (preview; `part_of_gci: false`).

Compound gates in code (all must hold for A1/A2/A3): GCI ≥ 70 with `exceeded` share ≥ 0.4, Bias ≥ 60, and Setting clearance or `usually_above` → **A1**; GCI ≥ 70 with `met` share ≥ 0.5 and Setting `wide_ranges` > 0 → **A3**; GCI below 55 with `missed` share ≥ 0.4 and Bias ≤ 40 → **A2**. A single companion reading alone does not fire those three.

| Tell | Read as |
|---|---|
| High GCI + many `exceeded` + Bias high + Setting clearance | Sandbag / theatre (A1/E5/F3) |
| High GCI + mostly `met` + Setting wide | Empty ranges (A3) |
| Low GCI + many `missed` + Bias low | Over-promise (A2) |
| Opening vs final band diverge; RevDisc walk_down / left prior range | Walk-down (B1) |
| Flag-W / continuity drop | Withdrawal (B3/F5) |
| Flag-D / unscored basis mismatch | Definition / basis (C1/C2) |
| No GCI + coverage sentence | Silence / India opacity (F8/F9) — not a miss |

## Related

- Scoring: [03-scoring](03-scoring.md)
- Labeling: [08-data-labeling](08-data-labeling.md)
- Commitments: [16-commitments](16-commitments.md)
- Algorithm research: `docs/review/GCI_Best_Algorithm_and_Market_Scan_12_Nov_2026.md`
- Rebuild PDF/Word: `python3 docs/review/build_guidance_problems_docs.py`
