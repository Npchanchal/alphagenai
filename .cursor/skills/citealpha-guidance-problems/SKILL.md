---
name: citealpha-guidance-problems
description: >-
  Maps guidance gaming problems (sandbagging, walk-downs, withdrawals, definition
  shifts, India opacity) to CiteAlpha detection signals, companion indexes, audit
  flags, and GCI algorithms. Use for methodology design, IR outreach taxonomy,
  labeling playbooks, companion/flag work, or when a reviewer asks how GCI handles
  beats, empty ranges, or no-guidance.
---

# Guidance problems → product map

## When

- Designing or explaining how GCI / companions / flags cover a guidance pathology
- IR or desk outreach that needs problem → signal → surface → example
- Extending companions, audit flags, coverage reasons, or candidate rulesets
- Reviewing whether a beat, wide range, walk-down, or silence should move the headline

## Before coding

1. Read `docs/kb/20-guidance-problems.md`, `docs/PLAN_GCI_INTEGRITY.md`, and rule `guidance-problems`.
2. For narrative tables and figures: `docs/review/Guidance_Problems_GCI_Algorithms_Taxonomy_05_Dec_2026.md` (rebuild PDF/Word with `python3 docs/review/build_guidance_problems_docs.py`).
3. Confirm owners: `gci_scoring` (`compute_integrity_detail`) · `guidance_profile` (companions + `integrity_diagnosis`) · `guidance_flags` · `commitments` · `coverage` — do not add a parallel stack (`citealpha-reuse-sources`).
4. Published Classic stays live while `INTEGRITY_ENGINE_APPROVED` is false. Promotion requires `citealpha-index-integrity`.

## Workflow

```
- [ ] 1. Name the problem id (A1–F9) from the inventory
- [ ] 2. Pick the surface: GCI | Bias | Setting | RevDisc | Flag W/R/D | Qual | Cov | Out
- [ ] 3. If Out (selective disclosure, whispers, real ERM): document as out-of-scope — do not fake a score
- [ ] 4. If companion: extend guidance_profile; keep part_of_gci false; add a test that GCI is unchanged
- [ ] 5. If flag: analyst-set only; heuristic → labeling queue suggestion
- [ ] 6. If scorer / published level: load citealpha-index-integrity (ledger + changelog)
- [ ] 7. Update kb 20 taxonomy row in the same change when a new signal ships
```

## Decision table (short)

| Desk question | Answer with | Do not |
|---|---|---|
| Are they credible on promises? | GCI + tier + dual cites | Bias alone |
| Do they sandbag? | Bias + Setting + beat history | Treat huge beat as perfect GCI |
| Do they walk it down? | RevDisc + revision timeline | Headline = January band |
| Did they withdraw? | Flag-W + coverage | Silence = 0 GCI |
| Did the metric change meaning? | Flag-D / basis gate | Quiet rematch of incompatible actuals |
| What about 2030 net-zero? | Commitment Record | Period GCI |
| No guidance this year? | Coverage reason | Miss / deduction |

## Anti-gaming checklist (candidate rulesets)

1. No sandbag reward  
2. No empty-range reward  
3. Opening band = scored promise  
4. Direction in Bias, not headline  
5. Governance = discrete flags  
6. India silence ≠ miss  
7. Gate 8 + ledger + changelog before promotion  

## Do not

- Mash delivery, bias, width, and revision into one published number.
- Auto-apply audit deductions from keywords.
- Invent company examples as scored history — use patterns or hand-labeled fixtures only.
- Punish no-guidance or qualitative-only names with a synthetic GCI.
