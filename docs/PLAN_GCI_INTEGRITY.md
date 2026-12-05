# Plan — GCI Integrity (one headline + diagnostic stack)

**Status:** published (Integrity v1) · **Created:** 2026-12-05 · **Promoted:** 2026-12-05 · **Owner:** methodology + `index-steward`  
**Source:** Guidance problems taxonomy (`docs/kb/20-guidance-problems.md`, review pack 05 Dec 2026) + Range-P tournament (`docs/review/GCI_Best_Algorithm_and_Market_Scan_12_Nov_2026.md`).  
**Execute with:** skill `citealpha-guidance-problems` · rule `guidance-problems` · `index-integrity` on any promotion.

## 0. Goal

**GCI Integrity** is the single reinvented *delivery* headline that absorbs every anti-gaming property a score can fairly hold (proper range loss, opening vintage, dual-cite / basis gates). The **Integrity Stack** (companions + flags + coverage) diagnoses every A–F pathology the headline must not mash in.

**Published** `algorithm_id`: `gci_integrity_v1` (`INTEGRITY_ENGINE_APPROVED = True`, ledger `2026-12-05.1`). Classic v4 is Workbench comparison only.

Owners: extend `gci_scoring.py`, `guidance_profile.py`, `guidance_flags.py`, `score_policy.py`, coverage — no parallel scorer module.

## 1. Headline — GCI Integrity v1

```
P = (α/2)·width + dist_outside   # family units
score = clip(100 − c · (P − allowance), 0, 100)
```

| Parameter | Locked default |
|---|---|
| `alpha` / width_charge | 0.2 / 0.1 |
| `points_per_unit` `c` | 12.5 (CAL-INT-01) |
| `allowance` | 0.2 (= width_charge × typical 2 pp range) until family medians calibrated |
| `vintage` | **opening** only |
| `half_life_periods` | 3 |
| `metric_weight_cap` | 5 |
| `min_periods_per_metric` | 2 |
| `miss_extra` | 0 (symmetry; Bias carries direction narrative) |
| Width floors | v4.2 `RATE_FLOOR_PP` / 2% level |
| Audit W/R/D | After rollup (−15/−15/−10), analyst-set |

In-score: A1/A2/F3 (distance), A3 (width), A4 (floor+width), A8 (one-sided forms), B1 gaming of final band (opening lock), C2/C5/C6 gates, D6 dual-cite, F7 units, A5 partial (evidence weights).

Out of headline → stack: B1/B2 patterns, B3/C1/C4 flags, A6/C7 Qual companion, D1/F1/E1/E2/B5 out, F9/D2/F8 coverage, signed bias → Guidance Bias. **No 80/20 Qual blend** on the Integrity publish path.

## 2. Integrity Stack

| Surface | Owner | Diagnoses |
|---|---|---|
| Guidance Bias | `guidance_bias` | A1, A2, E5, F3 |
| Guidance Setting | `guidance_setting` | A3, A1, A8 (until width charge proven in prod) |
| Revision Discipline (+ left-range count) | `revision_discipline` | B1, B2, B4 |
| Guidance Visibility | `guidance_visibility` | B4 |
| Growth Accuracy | `growth_accuracy_pp` | growth subset |
| Commitment Delivery | `commitment_delivery` | A6, C7 |
| Guidance Continuity | `guidance_continuity` (new) | B3, D2, F5 |
| Cross-metric divergences | profile + diagnostic card | F6 |
| Flags W/R/D | `guidance_flags` | B3, C1, C3, C4, F5 |
| Coverage | `coverage_*` | F8, F9, D2 — never a miss |
| `integrity_diagnosis` | `guidance_profile.integrity_diagnosis` | Desk checklist from stack |

## 3. Problem → layer matrix (acceptance: zero unmapped)

| Id | Integrity | Stack / Out |
|---|---|---|
| A1 | distance + width | Bias, Setting |
| A2 | distance | Bias |
| A3 | width term | Setting |
| A4 | floors + width | — |
| A5 | evidence weights | metric breadth / Continuity |
| A6 | — | Commitment Delivery |
| A7 | — | labeling / basis fields |
| A8 | one-sided proper score | Setting clearance |
| A9 | dual-cite still scores number | Out (emphasis) |
| B1 | opening vintage | RevDisc (+ left-range) |
| B2 | — | RevDisc |
| B3 | — | Flag-W, Continuity |
| B4 | — | RevDisc, Visibility |
| B5 | — | Out |
| B6 | — | Flag-W, Coverage |
| C1 | — | Flag-D |
| C2 | unscored if mismatch | basis diagnostics |
| C3 | — | Flag-D / catalog |
| C4 | — | Flag-R |
| C5 | unscored if mismatch | — |
| C6 | period align / exclude | — |
| C7 | — | Commitment Delivery |
| D1 | — | Out (SEBI PIT) |
| D2 | — | Coverage, Continuity |
| D3 | — | Out / IR |
| D4 | — | metric breadth |
| D5 | dual-cite if number | — |
| D6 | dual-cite + verify | — |
| E1–E2 | — | Out |
| E3 | — | Bias/Setting + market profile |
| E4 | — | A5 / catalog |
| E5 | distance decay | Bias |
| F1 | — | Out |
| F2 | — | Out |
| F3 | distance | Bias |
| F4 | miss_extra=0 | Bias narrative |
| F5 | — | Flag-W, Continuity, Coverage |
| F6 | — | divergences |
| F7 | family units | — |
| F8–F9 | — | Coverage |

## 4. Workstreams

| W | Deliverable |
|---|---|
| W0 | This plan + kb 20 / review pack name Integrity |
| W1 | `compute_integrity_detail` + `LAB_METHODS` integrity + tests |
| W2 | Continuity, RevDisc left-range, `integrity_diagnosis`, dossier panel |
| W3 | Gate impact table includes Integrity; CAL-INT-01 noted |
| W4 | `INTEGRITY_ENGINE_APPROVED = False` scaffolding only until gates |
| W5 | Skill / rule / agent / routing |

## 5. Non-goals

Whisper bar · NLP emphasis · auto ERM/channel stuffing · silence as miss · second scorer module · promote without gate 8 + ledger + changelog.

## 6. Definition of done

- [x] Spec + A1–F9 matrix
- [x] Shadow Integrity deterministic; anti-gaming tests green (`tests/test_gci_integrity.py`)
- [x] Continuity + diagnosis; companions never feed headline
- [x] Gate impact lists Integrity beside Classic/Core (`core_shadow_rows`)
- [x] Promoted: `INTEGRITY_ENGINE_APPROVED = True`, Infosys 76.5→80.0, Cipla 65.5→76.2, changelog 2026-12-05
- [x] Review pack / kb name GCI Integrity
