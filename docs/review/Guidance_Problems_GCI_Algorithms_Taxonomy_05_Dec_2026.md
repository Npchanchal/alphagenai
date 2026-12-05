# When company guidance fails investors — problems, evidence, and CiteAlpha algorithms

**To:** Methodology · Product · IR outreach · Index Steward  
**From:** CiteAlpha research  
**Date:** 5 December 2026  
**Status:** Research and methodology map. Does not move published GCI levels. Companion indexes stay descriptive (`part_of_gci: false`). Audit flags stay analyst-set.

**Outputs:** this markdown · PDF · Word (`docs/review/`) · figures under `docs/review/assets/guidance_problems/`  
**Owners in product:** `gci_scoring.py` (headline) · `guidance_profile.py` (companions) · `guidance_flags.py` (audit) · `commitments.py` (Qual / multi-year) · `score_policy.py` (tiers, Core routes)

---

## Summary

Company guidance fails investors less often because of a single “wrong number,” and more often because of **incentive-compatible design**: set low or wide, walk down late, redefine the metric, drop it when inconvenient, or sacrifice real investment to protect the beat narrative.

CiteAlpha does **not** mash that into one “guidance quality” slogan. The product separates:

| Question | Where it lives |
|---|---|
| Did they deliver the promise? | **GCI headline** (promise-keeping) |
| Systematic above / below the opening band? | **Guidance Bias** companion |
| Wide ranges / chronic large beats? | **Guidance Setting** companion |
| Walk-downs, revision patterns? | **Revision Discipline** + profile `walk_down` / `walk_up` |
| Withdrawals, definition shifts, restatements? | Analyst-set audit flags (−15 / −10) |
| Multi-year / qualitative commitments? | **Commitment Delivery** / Core Qual (shadow) |
| No numeric guidance? | Not scored (not punished) — coverage reason only |

Academic evidence is strongest on expectations management, meet-or-beat rewards, withdrawal costs, and real earnings management. India adds voluntary + qualitative + UPSI-constrained disclosure that makes the same games quieter and harder to cite.

---

## Pass 1 — Inventory of problems (six buckets)

Problems fall into: **setting**, **revising**, **measuring**, **disclosing**, **incentives**, and **system effects**.

### A. How guidance is set

| Id | Problem | Short definition |
|---|---|---|
| A1 | Sandbagging / low-balling | Guide below true expectation to “beat” |
| A2 | Over-promising | Guide above what management can deliver |
| A3 | Wide / empty ranges | Range so wide almost any outcome “hits” |
| A4 | False precision | Tight point/range when visibility is poor |
| A5 | Metric cherry-picking | Guide the easy metric; skip margins / FCF |
| A6 | Qualitative fog | “Robust demand,” “maintain share” with nothing verifiable |
| A7 | Hidden assumptions | FX, tax, share count, buybacks, commodity, macro not stated |
| A8 | One-sided bounds | Floors/ceilings that always look met if direction favors management |
| A9 | Bundled vs unbundled framing | Bury bad guidance inside a results release |

### B. How guidance is revised

| Id | Problem | Short definition |
|---|---|---|
| B1 | Walk-downs | Late cuts so the street is beatable at results |
| B2 | Walk-ups | Late raises that reset the bar (or manage optics) |
| B3 | Silent withdrawal / dropping a metric | Stop guiding without a clear update |
| B4 | Delayed update | Material miss of prior guide; update late or soft |
| B5 | Emphasis games | Downplay the revision vs shout a raise |
| B6 | Unbundling updates | Change communication form when news is bad |

### C. Measurement and definition games

| Id | Problem | Short definition |
|---|---|---|
| C1 | Definition shifts | Change what “growth,” “margin,” or “organic” means mid-cycle |
| C2 | Basis switches | GAAP ↔ non-GAAP, reported ↔ CC, organic, ex-items |
| C3 | Non-GAAP discretion | Recurring “one-offs” excluded so adjusted guide is easier |
| C4 | Restatements / re-bases | Prior promise no longer comparable to later actual |
| C5 | Unit / perimeter tricks | Segment vs consol, India vs global, CC vs INR |
| C6 | Horizon mismatch | Annual guide scored against quarterly (or reverse) |
| C7 | Commitment vs guidance mix-up | Aspirational “by 2030” treated like period guidance |

### D. Disclosure and fairness

| Id | Problem | Short definition |
|---|---|---|
| D1 | Selective disclosure | Soft talk to analysts/IIs before the market |
| D2 | Inconsistent cadence | Guide some years; go quiet when outlook is bad |
| D3 | Asymmetric detail | Rich upside narrative; thin downside/risk |
| D4 | Cherry-picked voluntary updates | Strong ops metrics out; weak ones withheld |
| D5 | Safe-harbour overuse | Language that looks like a promise but disclaims everything |
| D6 | Transcript vs filing gap | Number on the call; weak or no exchange filing |

### E. Incentive / real-economy distortions

| Id | Problem | Short definition |
|---|---|---|
| E1 | Meet-or-beat pressure | Cut R&D, delay projects, pull-forward sales to hit the number |
| E2 | Quarter-end channel stuffing / discounting | Especially for guiders |
| E3 | Litigation-driven conservatism | Guide pessimistic to avoid lawsuit risk, not to inform |
| E4 | Compensation / KPI gaming | Guide and manage to bonus metrics |
| E5 | Reputation theatre | Chronic small beats sold as “credibility” |

### F. Market / analyst / investor system effects

| Id | Problem | Short definition |
|---|---|---|
| F1 | Whisper numbers | Unofficial bar differs from published guide |
| F2 | Analyst anchoring | Street adapts to management’s game, not fundamentals |
| F3 | Beat ≠ good delivery | Large beat can mean bad forecast, not strong execution |
| F4 | Miss asymmetry | Small miss punished harder than large beat rewarded → more sandbagging |
| F5 | Information vacuum after withdrawal | Higher volatility, wider spreads, more dispersion |
| F6 | Cross-metric divergence | Revenue “hit,” margins miss (or reverse) in the same period |
| F7 | Peer incomparability | Different metrics, bases, horizons across the sector |
| F8 | India-specific opacity | Sparse formal numeric guidance; outlook buried in presentations/calls |
| F9 | No-guidance policy ambiguity | Silence can mean discipline or loss of visibility |

---

## Pass 2 — What the evidence says

### 1. Expectations management is the core pathology

Decades of accounting research treat public guidance as a tool to shape the consensus, not only to inform:

- **Matsumoto (2002)**; **Richardson, Teoh & Wysocki (2004)**; **Cotter, Tuna & Wysocki (2006)** — firms walk expectations down to beatable levels.
- **Bartov, Givoly & Hayn (2002)** — markets reward meet-or-beat; that reward creates a standing incentive to low-ball.
- **Bernhardt & Campello** — late downward forecast revisions raise the chance of a positive surprise; investors still get misled even though the price hit from the walk-down often exceeds the later beat premium.
- Post–**Reg FD** work shows pessimistic public guidance (not only private whisper) is used to dampen analysts; silence is sometimes misclassified as “management.”

**Implication:** a “beat” is not proof of good forecasting. Persistent beats are bias.

### 2. Sandbagging and range design are strategic

- After Reg FD, range forecasts are used strategically: true expectation often sits near the **upper bound** (Ciconte et al. / litigation-MEF reviews).
- Precision falls with larger surprise and with bad news (Choi / Baginski-style precision literature): managers widen or soften when liability or uncertainty rises.
- **Baginski, Conrad & Hassell (1993)** — more precise forecasts move prices more; wide ranges throw away information while looking “honest.”
- CiteAlpha’s own methodology research finds the same gaming vector: rules that forgive beats or reward wide bands pay companies to low-ball or widen (`docs/review/GCI_Best_Algorithm_and_Market_Scan_12_Nov_2026.md`).

### 3. Withdrawal and “obligation to update” change the game

- Wharton work on annual guidance (“Guiding in the Face of an Obligation to Update”) finds that when prior guidance is materially wrong, many firms change communication form: re-emphasize, unbundle, or fully withdraw (“do not rely on prior guide”) without a replacement. Withdrawals associate with worse returns, higher volatility, and wider bid–ask spreads than clean updates.
- COVID-era RASt study: withdrawals often track uncertainty/litigation, not just weak current earnings — but the market still faces an information hole (volume and analyst dispersion spike).
- **Houston, Lev & Tucker**; **Chen, Matsumoto & Rajgopal** — firms that stop guiding often had weak prior performance; the information environment deteriorates after. Silent drop of a guided metric is a governance signal, not a free pass.

### 4. Real costs: managers sacrifice value to hit the number

**Graham, Harvey & Rajgopal (2005)** survey: large majorities would cut discretionary spend (R&D, ads, maintenance) and many would delay a value-creating project to meet earnings benchmarks. Guidance and consensus targets are not paper problems — they distort real investment.

### 5. Litigation and regulation reshape the bias, they don’t remove it

- Higher litigation risk → more conservative / bad-news forecasts, mixed effects on frequency and precision (Brown / Cao–Narayanamoorthy / reviews).
- US has PSLRA safe harbour; managers still game form (ranges, timing, bundling).
- **India (SEBI):** numeric guidance is voluntary, but once given it is UPSI-sensitive. PIT forbids selective soft guidance to analysts; LODR Reg 30/46 force public filing of material outlook and call transcripts. Legal500 notes cherry-picked voluntary quarterly updates can still be misleading under PFUTP / Section 12A. No US-style forward-looking safe harbour culture → fewer hard numbers, more qualitative and presentation-based guidance, which is harder to audit and easier to walk away from.

### 6. Non-GAAP and metric redefinition

SEC MD&A guidance: metrics need definition, use-case, assumptions, and disclosure of methodology changes. Academic work on non-GAAP revenue guidance (organic / CC) finds it can help analysts — but organic guidance especially can boost optimism after misses, i.e. perception management via definition flexibility.

### 7. Credibility is learned — and fragile

**Hutton & Stocken**; **Williams**; **Mercer**; **Rogers & Stocken** — markets and analysts weight forecasts by prior accuracy and detectability of bias. Bias is more aggressive when hard to detect. That is why a multi-year, dual-cited delivery record matters more than one quarter’s “beat.”

---

## CiteAlpha-facing taxonomy

**Columns:** problem → detection signal → companion / flag / algorithm → example company pattern  
Use for methodology design, labeling playbooks, and IR outreach (what we measure vs what we do not claim).

### Legend — product surfaces

| Code | Surface | Owner | Moves GCI? |
|---|---|---|---|
| GCI-v4 | Published headline (promise-keeping) | `gci_scoring` | Yes (governed) |
| Core-v2.4 | Shadow Core / delivery ruleset | `compute_core_detail` | No until gate 8 |
| Range-P | Research candidate (proper range score) | Method lab / review docs | No |
| Bias | Guidance Bias companion | `guidance_profile.guidance_bias` | No |
| Setting | Guidance Setting companion | `guidance_profile.guidance_setting` | No |
| RevDisc | Revision Discipline companion | `guidance_profile.revision_discipline` | No |
| Profile | Results-vs-range / walk labels | `guidance_diagnostics` | No |
| Flag-W | `guidance_withdrawal` (−15) | `guidance_flags` analyst-set | Yes when set |
| Flag-R | `restatement` (−15) | same | Yes when set |
| Flag-D | `definition_shift` (−10) | same | Yes when set |
| Qual | Commitment Delivery / Qual branch | `commitments` + companion | No (Qual shadow) |
| Cov | Coverage status / reason | `coverage` | No — not a miss |
| Basis | Reporting-basis mismatch gate | outcome schema / reconcile | Excludes row |
| Dual | Dual citation gate | score policy | Excludes row |
| Out | Outside product (legal / market microstructure) | — | — |

### Full taxonomy table

| Id | Problem | Detection signal (operational) | Companion / flag / algorithm | Example pattern |
|---|---|---|---|---|
| A1 | Sandbagging / low-balling | Persistent `exceeded` / Bias ≫ 50; large clearance vs opening band | **Bias**, **Setting** (`cleared_by_wide_margin`); GCI-v4 floors large beats (≥60) so a huge beat is not “perfect”; Range-P / Core penalise distance outside | IT services names that beat CC revenue growth by several pp every year while street celebrates “credibility” |
| A2 | Over-promising | Persistent `missed`; Bias ≪ 50; Profile `usually_below` | **Bias**, Profile; GCI-v4 γ=1.4 on misses | Growth names guiding double-digit then printing mid-single digit for several FYs |
| A3 | Wide / empty ranges | Band width ≫ median peer width for metric; still labelled `met` | **Setting** (`wide_range`); Range-P / Core charge for width; GCI-v4 width floor only raises *minimum* width (anti-false-precision), does not punish empty bands alone | “Revenue growth 0–15%” that always “hits” |
| A4 | False precision | Point guide or sub-floor band under high uncertainty; later large |δ| | GCI-v4 **width floor** (v4.2); Core / Range-P score distance; Setting flags clearance | Point NIM / margin guide that regularly clears by > range width |
| A5 | Metric cherry-picking | Only easy metrics dual-cited; hard metrics absent or qualitative | Context vs composite weights; **Growth Accuracy** when growth guided; coverage breadth / tier; GRIL metric catalog | Guides revenue; never guides margins or FCF |
| A6 | Qualitative fog | NLP / extract → `unmapped`; no number + unit + period | Excluded from GCI; **Qual** / Commitment Record for dated non-numeric promises; Cov sentence | “Robust demand environment” with no KPI |
| A7 | Hidden assumptions | Filing omits FX / tax / share-count basis beside the number | Labeling + IR note; basis fields on outcome; not auto-scored as miss | CC revenue guide without stating FX path |
| A8 | One-sided bounds | `bound` floor/ceiling always “met” on favorable side | Core treats one-sided symmetrically in shadow; Setting clearance; document in dossier | “At least 20% margin” when actual runs 28–30% |
| A9 | Bundled framing | Guidance buried in long results PDF; hard to extract | Filing walk + dual cite still scores the number; emphasis is Out / IR | Bad outlook sentence mid results release |
| B1 | Walk-downs | In-year revisions toward weaker figure before results | **RevDisc**, Profile `walk_down`; Core frequency penalty (shadow); never score final revision as headline | Infosys-style FY where Jan band ≈ actual but April opening missed |
| B2 | Walk-ups | Revisions toward stronger figure | **RevDisc** / Profile `walk_up`; Core still counts revision frequency | Late raise into a beat narrative |
| B3 | Silent withdrawal | Metric disappears; `dropped` / no reiteration | **Flag-W** (−15) analyst-set; row excluded from average | Stops guiding FCF after a miss year |
| B4 | Delayed update | Material gap vs prior guide; revision dated late vs period | RevDisc timing; visibility / lead-time companion; labeling note | Guide intact until days before results |
| B5 | Emphasis games | Soft language on cut vs bold on raise | Out for NLP tone; product stays on filed numbers | Cut buried; raise in headline |
| B6 | Unbundling updates | Form change: “do not rely” / separate note vs clean update | Flag-W when withdrawal; Cov if no replacement | COVID-style “suspend guidance” |
| C1 | Definition shifts | Same metric label, different meaning across years | **Flag-D** (−10); heuristic → queue only | “Organic growth” excludes a new category after miss |
| C2 | Basis switches | Guided CC / non-GAAP vs actual reported (or reverse) | **Basis** gate — row stays unscored when both sides filled and differ | Guided 4–7% CC; actual cited as INR growth |
| C3 | Non-GAAP discretion | Adjusted guide; recurring items stripped | Metric catalog + reviewer; Flag-D if definition changes | “Adjusted EBITDA ex transformation” every year |
| C4 | Restatements / re-bases | Filing notes restatement; prior promise incomparable | **Flag-R** (−15) | Restated segment perimeter mid cycle |
| C5 | Unit / perimeter tricks | Segment vs consol; India vs global | Scope fields; Basis / Flag-D; dual cite must match perimeter | India volume guide matched to global actual |
| C6 | Horizon mismatch | Annual vs quarterly mix-up | Period schema + reconcile; exclude until aligned | Scoring Q2 vs FY guide |
| C7 | Commitment vs guidance | “By 2030” / net-zero style targets | **Qual** / Commitment Record — never period GCI | Capex “over the medium term” |
| D1 | Selective disclosure | Soft guide to select analysts | Out (SEBI PIT / compliance); product uses **filed** quotes only | Whisper before exchange filing |
| D2 | Inconsistent cadence | Years with guide then silence | **Cov** `no_quantified_guidance`; not a GCI miss | Guides in good years only |
| D3 | Asymmetric detail | Long upside narrative; thin risk | Out / IR; GCI stays on numeric dual-cited rows | Pages of TAM; one line on downside |
| D4 | Cherry-picked voluntary updates | Strong ops KPIs; weak ones omitted | Metric breadth / tier; A5 overlap | Monthly production out; margin quiet |
| D5 | Safe-harbour overuse | “May,” “expects,” disclaimers around a number | Still score if number + period dual-cited; Qual if no number | US 8-K safe-harbour block wrapping guide |
| D6 | Transcript vs filing gap | Call number not in exchange PDF | Dual cite + source verify; India LODR transcript path; unverified → unscored | Guide only in webcast |
| E1 | Meet-or-beat real actions | R&D / capex cuts near period end | Out of GCI (real ERM); companion note for research | Cut discretionary spend to print beat |
| E2 | Channel stuffing | Quarter-end volume spike then return | Out / forensic; not GCI | Distributor load-in |
| E3 | Litigation conservatism | Systematic low guide in high-litigation regimes | Bias / Setting interpret with market profile; not auto-flag | US names wider/lower bands |
| E4 | Comp / KPI gaming | Guide aligns with bonus metrics only | A5 + catalog; IR outreach | Guides only bonus KPI |
| E5 | Reputation theatre | Chronic small beats marketed as skill | **Bias** + GCI large-beat decay; Profile `usually_above` | “Beat by 1¢ for 20 quarters” |
| F1 | Whisper numbers | Street bar ≠ filed guide | Out — GCI uses **management filed guide**, not consensus | Beat whisper, miss filed guide (or reverse) |
| F2 | Analyst anchoring | Models track mgmt game | Out | Street walks with management |
| F3 | Beat ≠ good delivery | Large |δ| above band | GCI-v4 beat floor + decay; Range-P; **Bias** | Huge beat scored as weak forecasting, not excellence |
| F4 | Miss asymmetry | Market punishes small miss more | Product γ=1.4 is **measurement** asymmetry (documented design), distinct from market reward asymmetry | Small miss vs large beat optics |
| F5 | Vacuum after withdrawal | No replacement guide | Flag-W + Cov; research cites vol/spread literature | Stop-guide year |
| F6 | Cross-metric divergence | Same period revenue vs margin on opposite sides of ranges | Profile **divergences** block | Revenue met; EBITDA missed |
| F7 | Peer incomparability | Heterogeneous metrics/bases | Market profiles; no forced peer rank on mixed bases; Screener filters | Sector mixes CC growth and INR revenue |
| F8 | India opacity | Sparse numeric; presentation-led | Filing walk + extract; Cov reasons; Qual for soft commitments | Sensex name with outlook only in deck |
| F9 | No-guidance ambiguity | Silence = discipline or fog | **Cov** only — **never** score silence as a miss | “We do not provide guidance” policy |

---

## GCI algorithms that handle these problems well

Design principle: **one question per score**. Do not blend delivery, bias, width gaming, and revision theatre into a single headline.

### 1. Published GCI v4 (promise-keeping) — what it already does well

| Problem cluster | Mechanism |
|---|---|
| F3 Beat ≠ delivery | Beat score = `60 + 40·exp(−α δ^β)` — large beats decay toward 60, never “100 for crushing the guide” |
| F4 / miss severity | γ = 1.4 below band (documented design choice) |
| A4 False precision | Width floor v4.2 before label and score |
| C2 / C5 Basis & perimeter | Basis/unit/scope on both sides; mismatch → unscored |
| Dual-cite / D6 | No score without promise + actual citations |
| B3 / C1 / C4 Governance events | Analyst-set Flag-W / Flag-D / Flag-R |
| C7 Commitments | Not in period GCI |
| F9 / D2 Silence | Coverage reason; not a miss |

**Known gap (GAP-18):** a *wide honest-looking* range that always “mets” still scores well on v4. That is why **Guidance Setting** and research **Range-P** exist beside the headline.

### 2. Companion indexes (descriptive — never feed GCI)

| Companion | Primary problems |
|---|---|
| Guidance Bias | A1, A2, E5, F3 |
| Guidance Setting | A1, A3, A8 |
| Revision Discipline | B1, B2, B4 |
| Guidance Visibility | B4, lead-time / coverage of the period |
| Growth Accuracy | A5 (growth subset), pp outside band |
| Commitment Delivery | A6, C7 |

### 3. GCI Core v2.4 (shadow) and Range-P (research)

| Mechanism | Problems addressed |
|---|---|
| Vintage / opening-band scoring | B1 gaming of final revision |
| Width in the loss (Range-P / Core range terms) | A3 empty ranges |
| Revision frequency / sign weights | B1–B2 |
| Lead-time factor | B4 |
| Qual branch | A6, C7 |
| Delivery ruleset | Strips revision/lead/Qual so headline stays “did they deliver” |

Tournament evidence (`GCI_Best_Algorithm_and_Market_Scan_12_Nov_2026.md`): Range-P and proper interval scores give **no reward for guiding low** and **no reward for wider ranges**; hit-rate and some beat-forgiving rules rank companies backwards.

### 4. Recommended handling matrix (methodology)

| If the desk asks… | Answer with… | Do not… |
|---|---|---|
| “Are they credible on promises?” | GCI + tier + dual cites | Use Bias alone |
| “Do they sandbag?” | Bias + Setting + beat history | Call a large beat “excellent GCI” |
| “Do they walk it down?” | RevDisc + revision timeline | Rescore on the January band as the headline |
| “Did they withdraw?” | Flag-W + coverage | Treat silence as a 0 GCI |
| “Did the metric change meaning?” | Flag-D / Basis gate | Quietly rematch incompatible actuals |
| “What about 2030 net-zero?” | Commitment Record | Stuff into period GCI |

### 5. Algorithm sketch — anti-gaming checklist for future rulesets

Any candidate that might become published must pass:

1. **No sandbag reward** — expected score does not rise when true mean sits above a lowered guide.
2. **No empty-range reward** — expected score does not rise when width doubles at fixed honesty.
3. **Opening band is the scored promise** — final revision is Revision Discipline, not the GCI row.
4. **Direction companion, not headline** — signed “better side of midpoint” stays in Bias.
5. **Governance events are discrete flags** — withdrawal / restatement / definition shift are not blended into δ.
6. **India silence ≠ miss** — no-guidance stays coverage.
7. **Gate 8 + ledger + changelog** before any promotion (`citealpha-index-integrity`).

---

## Best algorithm stack and parameters (for the full problem set)

**One number cannot cover A–F.** The stack that handles the inventory best is a **separated system**: a proper-range headline (promise accuracy), companions (bias / setting / revisions / visibility / commitments), analyst-set governance flags, and coverage for silence.

### Recommended headline (reinvented as **GCI Integrity v1**)

**GCI Integrity** = Range-P proper interval score on the **opening** band, locked anti-gaming defaults, shipped as shadow `gci_integrity_v1` / `compute_integrity_detail`. Plan: `docs/PLAN_GCI_INTEGRITY.md`. Tournament evidence: no sandbag reward, no empty-range reward (`GCI_Best_Algorithm_and_Market_Scan_12_Nov_2026.md`).

**Today’s published level remains Classic v4** until `INTEGRITY_ENGINE_APPROVED` + gate 8 + ledger + changelog. Integrity Stack (Bias, Setting, RevDisc + left-range, Continuity, flags, coverage, `integrity_diagnosis`) diagnoses A–F beside the dossier.

#### Range-P row formula (conceptual)

```
P = (α/2)·width + distance_outside_range
score = clip(100 − c · (P − allowance), 0, 100)
```

| Parameter | Symbol | Recommended default | Why (problems hit) |
|---|---|---|---|
| Interval score α | `alpha` | **0.2** (width charge α/2 = 0.1) | A3 empty ranges — width costs points |
| Points per unit error | `c` / `points_per_unit` | **12.5** | A1/A2/F3 — distance outside band is comparable across metrics |
| Family units | growth/margin = pp; amounts = % of midpoint | fixed | C5/F7 peer comparability |
| Growth floor | `growth_floor_pp` | **5 pp** (Core/R2 style) | Avoids tiny relative-δ blow-ups on low growth guides |
| Allowance | typical half-width × (α/2) | calibrated per metric family | Honest width is not punished |
| Vintage scored | **opening** only | locked | B1 walk-down gaming of final band |
| Recency half-life | `h` | **3 periods / ~3 years** | Multi-year credibility (Pass 2 §7) |
| Metric evidence weight | `e_k = min(n_k, 5)` | cap **5** | A5 cherry-picking thin metrics |
| Min periods into composite | **2** | as today | Single-period context only |
| Uncertainty band | ±1.28·weighted SD when n≥3 | show beside tier | Fragile credibility |

#### Classic v4 parameters (published today — keep until Range-P promotion)

| Parameter | Value | Role vs problems |
|---|---|---|
| `GCI_ALPHA` | 0.35 | Decay rate of δ |
| `GCI_BETA` | 1.25 | Decay shape |
| `GCI_GAMMA_MISS` | 1.4 | Miss harsher than beat (F4 design choice) |
| `GCI_BEAT_FLOOR` | 60 | Large beat ≠ perfect (F3, E5) |
| `RATE_FLOOR_PP` | 0.10 | Anti false precision (A4) |
| Level floor | 2% of midpoint | Same |
| Recency λ | 0.15 → ~ half-life ≈ ln2/0.15 periods | Multi-year weight |
| Audit −15 / −10 | withdrawal, restatement, definition | B3, C1, C4 |

**v4 gap (GAP-18):** does not charge for empty ranges → need **Guidance Setting** (or Range-P width term) beside the headline.

### Companion / flag parameters (required beside any headline)

| Surface | Key parameters | Primary problems |
|---|---|---|
| Guidance Bias | Diffusion / midpoint side; min rows ≥ companion floor | A1, A2, E5, F3 |
| Guidance Setting | `WIDE_RANGE_MULTIPLE = 2.0`; clearance `CLEARED_POINT_PP = 1.0` / 10% of edge | A1, A3, A8 |
| Revision Discipline | Count toward-weaker / toward-stronger; never revise the GCI vintage | B1, B2, B4 |
| Guidance Visibility | Lead time / period length | B4 |
| Growth Accuracy | `GROWTH_POINTS_PER_PP = 10` | Growth subset of A2/F3 |
| Commitment Delivery / Qual | Deadline met / unknown widens range; **not** in period GCI | A6, C7 |
| Audit flags | W −15, R −15, D −10; analyst-set only | B3, C1, C4, F5 |
| Basis / dual-cite gates | Mismatch → unscored; no score without both cites | C2, C5, D6 |
| Coverage | `no_quantified_guidance` etc. — **not a miss** | D2, F8, F9 |

### What *not* to put in the headline

Whispers (F1), selective disclosure (D1), real ERM / channel stuffing (E1–E2), emphasis tone (B5) — **out of GCI**. Detect via compliance / forensic research, not by twisting the delivery score.

---

## How to find these problems from a calculated GCI (diagnostic playbook)

GCI alone is not a pathology detector. Read the **dossier payload** as a stack: headline + row labels + companions + flags + coverage. Owners: `CompanyGCIDetail`, `guidance_profile`, `guidance_flags`, `coverage_status`.

### Step 0 — Preconditions

| Check | Field / signal | If fail |
|---|---|---|
| Dual-cited closed rows? | promise + actual cites | No diagnosis from score — only coverage / pending |
| Confidence tier | `provisional` / `established` / `deep` | Thin history → do not over-claim pattern |
| Coverage | `no_quantified_guidance` / `listed_only` | F9/D2/F8 — silence, not a low GCI |

### Step 1 — Read the headline and row labels

| Observation | Likely problems | Confirm with |
|---|---|---|
| High GCI, many `exceeded`, large δ above band | A1 sandbag, E5 theatre, F3 | Bias ≫ 50; Setting `cleared_by_wide_margin` |
| High GCI, many `met`, very wide bands | A3 empty ranges | Setting `wide_range`; width vs peer median |
| Mid/low GCI, many `missed` | A2 over-promise | Bias ≪ 50; Profile `usually_below` |
| Row score high only if you used **final** band | B1 walk-down | RevDisc; revision timeline; opening vs final |
| Metric missing after prior years | B3 withdrawal | Flag-W; Continuity / dropped list |
| Same label, basis/unit changed | C1/C2/C5 | Flag-D; basis mismatch unscored rows |
| Restatement note in filing | C4 | Flag-R |
| Only revenue scored; margins absent | A5 cherry-pick | `context_metrics` / metrics_scored breadth |
| Qual / commitment rows only | A6, C7 | Commitment Delivery — not period GCI |
| Cross-period: revenue met, margin missed | F6 | Profile `divergences` |
| GCI null + coverage sentence | F8, F9, D2 | Coverage reason — never treat as miss |

### Step 2 — Companion thresholds (operational screens)

| Screen | Rule of thumb | Flag problems |
|---|---|---|
| Bias | value well above 50 + Profile `usually_above` (≥20 bias_index) | A1, E5 |
| Bias | value well below 50 + `usually_below` | A2 |
| Setting | `wide_ranges` or `beaten_by_wide_margin` > 0 share | A3, A1, A8 |
| RevDisc | high `toward_weaker` / label `walk_down` | B1 |
| RevDisc | high `toward_stronger` / `walk_up` | B2 |
| Visibility | short lead time relative to period | B4 |
| Flags | `guidance_withdrawal` set | B3, F5 |
| Flags | `definition_shift` / `restatement` | C1, C4 |
| Divergences | n ≥ 1 same-period opposite sides | F6 |

### Step 3 — “From GCI calculated” decision tree (desk)

```
coverage != scored?
  → report coverage reason (silence / extract / open period). STOP (not a miss).

else read GCI + tier + closed row labels
  → many exceeded + Bias high + Setting clearance?
       → sandbag / reputation theatre pattern (A1/E5/F3)
  → many met + Setting wide_range?
       → empty-range pattern (A3) — GCI may look fine; Setting is the tell
  → many missed + Bias low?
       → over-promise pattern (A2)
  → revisions toward weaker before results?
       → walk-down (B1) — GCI should already use opening band; RevDisc proves the game
  → audit flag W/R/D?
       → governance event; read flag note + source URL
  → divergences block non-empty?
       → cross-metric (F6)
  → thin metric set?
       → cherry-pick (A5) — do not equate high GCI with full credibility
```

### Step 4 — What a high or low GCI does *not* mean

| Misread | Correct read |
|---|---|
| High GCI = great forecaster | May be sandbag (A1) or empty range (A3) — check Bias + Setting |
| Low GCI = bad company | May be honest tight guide that missed (A2/F3) — check width and Bias |
| No GCI = failed delivery | Often no numeric guide (F9) or pending cite |
| Beat on the street = delivery | Whisper (F1) is out of product; filed guide only |

### Worked pattern (illustration — not a published claim)

Infosys-style CC revenue: opening bands often **missed**, January walk-downs, large FY22 beat vs April guide.  
- **v4 / Range-P on opening** → delivery record can be mid-70s–80s, not “perfect.”  
- **Final-band scoring** → false 100s (B1).  
- **Bias** → results above midpoint often.  
- **RevDisc** → walk_down years visible.  
That combination *finds* sandbag/walk-down without trusting “beat” headlines.

---

## Figures (generated)

| File | Content |
|---|---|
| `fig1_problem_buckets.png` | Count of inventory items by bucket A–F |
| `fig2_product_coverage.png` | Problems covered by GCI / companions / flags / out-of-scope |
| `fig3_algorithm_roles.png` | Which algorithm answers which question |
| `fig4_evidence_map.png` | Evidence themes → product implication |
| `fig5_diagnostic_flow.png` | How to find problems from a calculated GCI (stack, not scalar) |

---

## Cursor / agent assets

| Asset | Path |
|---|---|
| KB | `docs/kb/20-guidance-problems.md` |
| Rule | `.cursor/rules/guidance-problems.mdc` |
| Skill | `.cursor/skills/citealpha-guidance-problems/SKILL.md` |
| Agent | `.cursor/agents/guidance-problems-analyst.md` |
| Routing | `docs/kb/AGENT_ROUTING.md` |

---

## Bottom line

Incentive-compatible design — not one wrong number — is the failure mode. CiteAlpha’s defensible answer is a **separated stack**: dual-cited promise-keeping GCI, bias and setting companions, revision discipline, analyst-set governance flags, and a Commitment Record for non-period promises — with India coverage that refuses to punish silence.

---

## Appendix A — Inventory of problems when companies provide guidance

Problems fall into six buckets: setting, revising, measuring, disclosing, incentives, and system effects.

### A. How guidance is set

- Sandbagging / low-balling — guide below true expectation to “beat”
- Over-promising — guide above what management can deliver
- Wide / empty ranges — so wide almost any outcome “hits”
- False precision — tight point/range when visibility is poor
- Metric cherry-picking — guide the easy metric (revenue), skip the hard one (margins, FCF)
- Qualitative fog — “robust demand,” “maintain share” with nothing verifiable
- Hidden assumptions — FX, tax, share count, buybacks, commodity, macro not stated
- One-sided bounds — floors/ceilings that always look met if direction favors management
- Bundled vs unbundled framing — bury bad guidance inside a results release

### B. How guidance is revised

- Walk-downs — late cuts so the street is beatable at results
- Walk-ups — late raises that reset the bar (or manage optics)
- Silent withdrawal / dropping a metric — stop guiding without a clear update
- Delayed update — material miss of prior guide, update late or soft
- Emphasis games — downplay the revision in the release vs shout a raise
- Unbundling updates — change communication form when news is bad

### C. Measurement and definition games

- Definition shifts — change what “growth,” “margin,” or “organic” means mid-cycle
- Basis switches — GAAP ↔ non-GAAP, reported ↔ constant currency, organic, ex-items
- Non-GAAP discretion — recurring “one-offs” excluded so adjusted guide is easier
- Restatements / re-bases — prior promise no longer comparable to later actual
- Unit / perimeter tricks — segment vs consol, India vs global, CC vs INR
- Horizon mismatch — annual guide scored against quarterly, or vice versa
- Commitment vs guidance mix-up — aspirational “by 2030” treated like period guidance

### D. Disclosure and fairness

- Selective disclosure — soft talk to analysts/IIs before the market
- Inconsistent cadence — guide some years, go quiet when outlook is bad
- Asymmetric detail — rich upside narrative, thin downside/risk disclosure
- Cherry-picked voluntary updates — strong ops metrics out, weak ones withheld
- Safe-harbour overuse — language that looks like a promise but disclaims everything
- Transcript vs filing gap — number on the call, weak or no exchange filing

### E. Incentive / real-economy distortions

- Meet-or-beat pressure — real actions (cut R&D, delay projects, pull-forward sales) to hit the number
- Quarter-end channel stuffing / discounting — especially for guiders
- Litigation-driven conservatism — guide pessimistic to avoid lawsuit risk, not to inform
- Compensation / KPI gaming — guide and manage to bonus metrics
- Reputation theatre — chronic small beats sold as “credibility”

### F. Market / analyst / investor system effects

- Whisper numbers — unofficial bar that differs from published guide
- Analyst anchoring — street adapts to management’s game, not fundamentals
- Beat ≠ good delivery — large beat can mean bad forecast, not strong execution
- Miss asymmetry — small miss punished harder than large beat rewarded → more sandbagging
- Information vacuum after withdrawal — higher volatility, wider spreads, more dispersion
- Cross-metric divergence — revenue “hit,” margins miss (or reverse) in the same period
- Peer incomparability — different metrics, bases, and horizons across the sector
- India-specific opacity — sparse formal numeric guidance; outlook buried in presentations/calls
- No-guidance policy ambiguity — silence can mean discipline or loss of visibility

---

## Appendix B — Pass 2: Deep research (what the evidence says)

### 1. Expectations management is the core pathology

Decades of accounting research treat public guidance as a tool to shape the consensus, not only to inform:

- Matsumoto (2002); Richardson, Teoh & Wysocki (2004); Cotter, Tuna & Wysocki (2006) — firms walk expectations down to beatable levels.
- Bartov, Givoly & Hayn (2002) — markets reward meet-or-beat; that reward creates a standing incentive to low-ball.
- Bernhardt & Campello — late downward forecast revisions raise the chance of a positive surprise; investors still get misled even though the price hit from the walk-down often exceeds the later beat premium.
- Post–Reg FD work shows pessimistic public guidance (not only private whisper) is used to dampen analysts; silence is sometimes misclassified as “management.”

Implication: a “beat” is not proof of good forecasting. Persistent beats are bias.

### 2. Sandbagging and range design are strategic

- After Reg FD, range forecasts are used strategically: true expectation often sits near the upper bound (Ciconte et al. / litigation-MEF reviews).
- Precision falls with larger surprise and with bad news (Choi / Baginski-style precision literature): managers widen or soften when liability or uncertainty rises.
- Baginski, Conrad & Hassell (1993) — more precise forecasts move prices more; wide ranges throw away information while looking “honest.”
- CiteAlpha’s own methodology research finds the same gaming vector: rules that forgive beats or reward wide bands pay companies to low-ball or widen.

### 3. Withdrawal and “obligation to update” change the game

- Wharton work on annual guidance (“Guiding in the Face of an Obligation to Update”) finds that when prior guidance is materially wrong, many firms change communication form: re-emphasize, unbundle, or fully withdraw (“do not rely on prior guide”) without a replacement. Withdrawals associate with worse returns, higher volatility, and wider bid–ask spreads than clean updates.
- COVID-era RASt study: withdrawals often track uncertainty/litigation, not just weak current earnings — but the market still faces an information hole (volume and analyst dispersion spike).
- Houston, Lev & Tucker; Chen, Matsumoto & Rajgopal — firms that stop guiding often had weak prior performance; the information environment deteriorates after. Silent drop of a guided metric is a governance signal, not a free pass.

### 4. Real costs: managers sacrifice value to hit the number

Graham, Harvey & Rajgopal (2005) survey: large majorities would cut discretionary spend (R&D, ads, maintenance) and many would delay a value-creating project to meet earnings benchmarks. Guidance and consensus targets are not paper problems — they distort real investment.

### 5. Litigation and regulation reshape the bias, they don’t remove it

- Higher litigation risk → more conservative / bad-news forecasts, mixed effects on frequency and precision (Brown / Cao–Narayanamoorthy / reviews).
- US has PSLRA safe harbour; managers still game form (ranges, timing, bundling).
- India (SEBI): numeric guidance is voluntary, but once given it is UPSI-sensitive. PIT forbids selective soft guidance to analysts; LODR Reg 30/46 force public filing of material outlook and call transcripts. Legal500 notes cherry-picked voluntary quarterly updates can still be misleading under PFUTP / Section 12A. No US-style forward-looking safe harbour culture → fewer hard numbers, more qualitative and presentation-based guidance, which is harder to audit and easier to walk away from.

### 6. Non-GAAP and metric redefinition

SEC MD&A guidance: metrics need definition, use-case, assumptions, and disclosure of methodology changes. Academic work on non-GAAP revenue guidance (organic / CC) finds it can help analysts — but organic guidance especially can boost optimism after misses, i.e. perception management via definition flexibility.

### 7. Credibility is learned — and fragile

Hutton & Stocken; Williams; Mercer; Rogers & Stocken — markets and analysts weight forecasts by prior accuracy and detectability of bias. Bias is more aggressive when hard to detect. That is why a multi-year, dual-cited delivery record matters more than one quarter’s “beat.”

### 8. How CiteAlpha already maps the problem space

The product separates questions that people usually mash into one “guidance quality” slogan:

| Problem cluster | Where it lives |
|---|---|
| Did they deliver the promise? | GCI headline (promise-keeping) |
| Systematic above/below? | Guidance Bias companion |
| Wide ranges / chronic large beats? | Guidance Setting |
| Walk-downs, revision patterns | Revision Discipline / walk_down labels |
| Withdrawals, definition shifts, restatements | Analyst-set audit flags (−15 / −10) |
| Multi-year commitments | Qual / Commitment Delivery |
| No guidance | Not scored (not punished) |

**Bottom line.** Company guidance fails investors less often because of a single “wrong number,” and more often because of incentive-compatible design: set low or wide, walk down late, redefine the metric, drop it when inconvenient, or sacrifice real investment to protect the beat narrative. Academic evidence is strongest on expectations management, meet-or-beat rewards, withdrawal costs, and real earnings management; India adds a layer of voluntary + qualitative + UPSI-constrained disclosure that makes the same games quieter and harder to cite.
