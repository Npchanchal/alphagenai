# Plan — GCI-Relevance Identification Layer (GRIL) v3.1

Source: *CiteAlpha GRIL Consolidated Specification v3.1* (4–5 Dec 2026).  
Owner map: `services/gril.py`, `score_policy`, `commitments`, `metric_catalog`, `disclosures`, `labeling_queue`. Do not fork a second scorer or extract client.

## Naming (do not collapse)

| Name | Job |
|---|---|
| **GCI** | Published delivery score (**GCI Verity** / `gci_integrity_v1`; Canon / Keystone / Contour / Outturn / Prospect for compare). Index integrity, ledger, changelog. |
| **GRIL** | Relevance, track (Quant / Qual / Discovery), formula link, conditional triggers, taxonomy prompts. |

Never rename the scorer or published product as GRIL. GRIL feeds GCI; it does not replace it. **CiteAlpha owns GRIL and GCI end-to-end.** Partners do not own classify, taxonomy admission, or scoring.

## Principle

GRIL decides whether a captured statement matters to GCI and which track applies. It does **not** move published GCI by itself. Dual citation, confidence tiers, ledger and changelog still gate every published level (`citealpha-index-integrity`).

Ship only what is needed by default. Richer classification is **optional and customer-configurable**. Spec build steps 1–5 must not move published hand-labeled levels.

## Needed (always on — `INTELLENS_GRIL=1`, default)

| Item | Behaviour | Status |
|---|---|---|
| Non-Relevant gate | Narrative / no number (without Qual direction) / no period / private issuer → never Core Quant | Shipped |
| Conditional pending | Explicit `relevance_class=conditional` or `condition_state` blocks until satisfied | Shipped (gate); trigger detection partial |
| Personal / governance | Commitment types exist; never enter `qual_family` or published GCI | Shipped |
| Core reason codes | `NARRATIVE_ONLY`, `PERSONAL_THREAD`, `GOVERNANCE_TRACK`, … | Shipped |

Turn the whole gate off with `INTELLENS_GRIL=0` (rare).

## Optional / configurable (off by default — `INTELLENS_GRIL_EXTENDED=1`)

| Item | Behaviour when on | Status |
|---|---|---|
| Direct / Indirect classes | Filled on every reconcile row | Shipped |
| Formula link | Stored on the row for audit | Shipped |
| Narrative Only capture | Unknown-metric / no-period stubs on extract | Shipped |
| Extended catalog metrics | Tax rate, ROCE, ROE, shares change, dividend payout, ASP, headcount, order inflow enter extract | Shipped (order inflow added v3.1) |
| Trigger registry | Default trigger id per metric; annotate can mark Conditional | Shipped (registry); auto-resolve from later filings still open |
| Qual six-test + track | Direction-only → Qual when six tests pass; Quant wins orthogonality | Shipped (pure helpers + classify) |
| Discovery draft | Unmapped identifiable variable → Discovery candidate + labeling prompt; never auto-admit | Shipped (draft + enqueue); Tier 1/2 counters open |

Flags appear on `GET /api/meta` → `feature_flags.INTELLENS_GRIL` / `INTELLENS_GRIL_EXTENDED`.

## Spec v3.1 build order vs platform

| Step | Spec | Platform action |
|---|---|---|
| 1 | Relevance classes + Narrative Only; no score change | Needed + extended annotate; do not enable extended on production publish path without review |
| 2 | Formula-link metadata | `_METRIC_OVERRIDES` / `_FAMILY_DEFAULTS` / catalog |
| 3 | Universal + operating metrics for scored India sectors | Extend `metric_catalog` by observation (e.g. order inflow); defer full MECE S&P packs |
| 4 | Conditional ↔ Core `condition_state` | Gate shipped; `trigger_for_metric` + `resolve_condition_state`; filing auto-resolve open |
| 5 | Personal/Governance; Qual orthogonality; Discovery Tier 1/2; H1/H2 | Types + Qual exclusion + track helpers shipped; Tier counters and H1/H2 UI open |
| 6 | Publication scope labels | India ranked / US provisional already product policy; no private-issuer promise |

## Next actions (CiteAlpha-owned — ordered)

Partners are **not** on this path except optional Bedrock ops help (below).

### Now — wire what already exists

| # | Action | Status |
|---|---|---|
| N1 | Persist `track` / `guidance_direction` / `condition_state` on outcomes + annotate | **Done** 2026-12-05 |
| N2 | Discovery drafts from extract → `taxonomy_discovery` queue (extended only) | **Done** 2026-12-05 |
| N3 | Labeling queue labels + H1/H2 actions for Discovery / Conditional | **Done** 2026-12-05 |
| N4 | Golden / unit cases for Qual, Discovery, order-inflow, Tier counters, H1/H2 | **Done** 2026-12-05 |

### Next — Spec gaps

| # | Action | Status |
|---|---|---|
| N5 | Conditional auto-resolve when revenue actual closes after order inflow / pre-sales | **Done** (hook in reconcile; evidence-only) |
| N6 | Discovery Tier 1/2 ledger + `admit_discovery` change-control (no parallel catalogue) | **Done** (`taxonomy_discovery.json`) |
| N7 | Industry extended metrics: credit cost, GNPA, load factor, pre-sales (+ order inflow) | **Done** (flag-gated) |
| N8 | Quant-wins orthogonality flag into annotate / classify | **Done** |

### Later

| # | Action | Status |
|---|---|---|
| N9 | H1/H2 confirm API + UI; same reviewer blocked | **Done** |
| N10 | Pilot/desk/enterprise `gril_extended` entitlement; env still gates extract | **Done** (publish path stays flag-off by default) |
| N11 | Core Qual / 80–20 stays shadow — documented in `PLAN_GCI_CORE.md` | **Done** |

### Spec gaps — product / scoring + measurement (2026-12-05)

| # | Action | Status |
|---|---|---|
| N12 | Section 5 MECE line items (Gross Sales/Profit, net sales, PAT/EBIT, capital, OCF, dividends, …) as `gril_extended` with formalisation fields | **Done** — flag-gated; publish path unchanged |
| N13 | Formalisation helpers + `/api/metrics` payload (`definition`, basis, unit, scope, reconciliation, layer, maturity) | **Done** |
| N14 | Qual 80/20 composite weights — `QUAL_COMPOSITE_PUBLISH_APPROVED = True` (local + production); published headline remains Integrity; Keystone still shadow until `CORE_ENGINE_APPROVED` | **Done** 2026-12-05 (changelog; no level moves) |
| N15 | Publish-path guard: `score_india_universe` refuses `INTELLENS_GRIL_EXTENDED=1` unless `--allow-gril-extended` | **Done** |
| N16 | Ops governance: formula sign-off, quarterly review, 8q retirement scan, retro-identify (`taxonomy_governance`) | **Done** |
| N17 | Golden eval job (`gril_eval`) — 95/90/98 targets on `app/data/golden/gril_cases.json` | **Done** |
| N18 | Weekly no-detection sweep + cost/latency baseline (`gril_ops`) | **Done** |
| N19 | Bedrock compare readiness (`extract_model_compare ready`) | **Done** (run still owner quota) |
| N20 | Admin System UI links + Run for the five GRIL CLI jobs (`/admin?section=system#gril-ops`) | **Done** |
| N21 | Organisation GRIL page (`/org/gril`) — taxonomy, queue, formalisation, ops | **Done** |
| N22 | Production `INTELLENS_GRIL_EXTENDED=1` on ECS task (AWS `main.tf`) | **Done** |

### Bedrock (CloudThat optional — only if blocked)

| # | Action | Status |
|---|---|---|
| B1 | WS5.7 `extract_model_compare` — ready check shipped; **run blocked** on Gemini credit / Bedrock quota | Owner action |
| B2 | CloudThat = AWS ops escalation only if B1 blocked on quota/Flex/Batch | Policy locked |
| B3 | No GRIL Pilot SOW | Policy locked |

## Not building

- Partner-owned GRIL or GCI; Bedrock prompts as system of record for relevance
- All S&P sectors scored from day one
- Private-issuer universe
- Governance / personal items inside published GCI
- Renaming GCI → GRIL

## Progress log

| Date | Change |
|---|---|
| 2026-12-05 | **N22:** Production ECS sets `INTELLENS_GRIL_EXTENDED=1` (and `INTELLENS_GRIL=1`). Publish-path guard no longer blocks scoring when extended is on; Integrity stays headline. |
| 2026-12-05 | **N21:** Organisation GRIL page at `/org/gril` (taxonomy, formalisation, discovery queue, ops). Linked from Organisation menu, Workspace nav, Labeling, org summary. |
| 2026-12-05 | **N14 flip:** `QUAL_COMPOSITE_PUBLISH_APPROVED = True` (local + production). Changelog recorded; **published Integrity levels unchanged**; Keystone remains shadow. |
| 2026-12-05 | **N12–N19:** Section 5 catalog fill (flag-gated) + formalisation fields; taxonomy governance (sign-off, quarterly review, retirement, retro-identify); publish-path guard; Qual 80/20 lock; golden `gril_eval`; `gril_ops` sweep/baseline; `extract_model_compare ready`. **Published levels unchanged; extended off; Qual composite shadow.** |
| 2026-12-05 | **N1–N11 + B1–B3 executed:** persist `track`/`guidance_direction`; Discovery + Conditional queue kinds; Tier 1/2 ledger + admit; industry extended metrics; Qual orthogonality + Conditional auto-resolve hooks; H1/H2 confirm API/UI; pilot `gril_extended` entitlement; Core Qual stays shadow; Bedrock compare remains WS5.7 owner action; CloudThat = ops escalation only; no GRIL Pilot SOW. **Published levels unchanged.** |
| 2026-12-05 | Next-actions sequence N1–N11 + Bedrock B1–B3; CiteAlpha owns GRIL; CloudThat = Bedrock ops only. |
| 2026-12-05 | Spec v3.1 plan refresh: naming lock (GCI ≠ GRIL); trigger registry; Qual six-test + orthogonality; Discovery draft + `taxonomy_discovery` queue kind; order_inflow extended metric. **Published levels unchanged.** |
| 2026-11-27 | Needed vs optional split: `gril_core_enabled` / `gril_extended_enabled`; annotate + narrative + extended metrics only when extended; Core gate + personal/governance always. Tests updated. **Published levels unchanged.** |
| 2026-11-27 | P1 initial: `services/gril.py`, outcome fields, Core codes, commitment types, catalog rows, plan. |
