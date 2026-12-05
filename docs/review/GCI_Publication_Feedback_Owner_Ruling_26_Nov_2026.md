# Owner ruling — publication feedback (26 Nov 2026)

**To:** Product owner / Methodology owner  
**From:** Tech team  
**Status:** Draft for ruling. Nothing in this note moves a published level. Items marked **Accept** may proceed as process or product work under change control. Items marked **Reject** or **Needs ruling** must not ship until the owner ticks a decision.

**Source feedback:** hand-label → publish flow; AI Labeler / human Reviewer; identity; Virgin vs Investable ranking; Eng / Ops / QA.

---

## 1. Decisions needed

| ID | Proposal | Tech recommendation | Owner |
|---|---|---|---|
| R-01 | Keep capture as period × parameter; Pending when no result | **Accept** — already shipped | [ ] Confirm |
| R-02 | AI Labeler (market/sector) → QC AI → QA AI → human hand-label | **Accept revised** — AI proposes and checks; only a human may stamp `hand_labeled` / accept | [ ] Confirm / amend |
| R-03 | Different person = IP **and** account id | **Reject** — different **account id** required; IP logged for audit only | [ ] Confirm / amend |
| R-04 | Guidance sources: exchange, issuer site, third party | **Accept with order** — exchange → issuer IR → third party (traceable quote; primary filing still sought) | [ ] Confirm |
| R-05 | ≥3 periods / ≥2 metrics apply only to investable depth, not to capture | **Accept** — matches today’s capture vs tier split | [ ] Confirm |
| R-06 | Name a public **Virgin GCI ranking** with no depth filter | **Reject name** — offer a non-ranked **coverage / period board** instead | [ ] Virgin board / other name / drop |
| R-07 | Name an **Investable GCI ranking** with consistency + depth | **Accept as proposal** — map first to today’s `established` / `deep`; add market criteria later | [ ] Confirm mapping / new criteria |
| R-08 | Publication **decision** from Reviewer/Ops, not Labeler | **Accept** — requester ≠ decider; request may also move to Reviewer if a second seat decides | [ ] Confirm |
| R-09 | Three departments: Engineering, Operations, QA | **Accept as org design** — map seats below; finish Ops/QA RACI | [ ] Confirm |

---

## 2. What stays true today (no ruling required)

| Concept | Shipped name | Rule |
|---|---|---|
| Open guidance, no result yet | `pending` | Shown; excluded from the score |
| Closed actual, promise cite missing | `pending_guidance_cite` | Shown; excluded from the score |
| One promise / one result | period × metric row | Capture has no ≥3 / ≥2 filter |
| Public number | `hand_labeled` (+ dual cite + `reviewed_by` / `reviewed_at`) | Index integrity |
| Thin evidence | `provisional` | On dossier; **not ranked** |
| Rankable set | `established` (≥3 periods, ≥2 metrics) · `deep` (≥5, ≥2) | Public Snapshot / Screener ranks |
| Two-person label | submitter ≠ accepter | Except owner/admin override |
| Two-person publish | requester ≠ decider; gates + snapshot replay | Ledger + same-day changelog |

---

## 3. Virgin vs Investable vs today’s tiers

Do **not** invent a second published GCI number. Split **surfaces**, not formulas, until a methodology changelog says otherwise.

| Feedback name | Proposed surface | Maps to today | Ranked? | Depth filter |
|---|---|---|---|---|
| Guidance capture | Period × parameter row | Outcome row | No | None |
| Pending GCI | Open or incomplete row | `pending` / `pending_guidance_cite` | No | None |
| Company GCI (any depth) | Dossier score + tier badge | Published GCI + `confidence_tier` | No if `provisional` | Dual cite + human review |
| **Virgin GCI** (feedback) | **Coverage / period board** (recommended name: *Period delivery board* or *Virgin coverage*) | Not a ranked index | **No** | None beyond that period’s closed, cited rows |
| **Investable GCI ranking** (feedback) | Ranked universe for a market and as-of | `established` + `deep` | **Yes** | ≥3 closed periods, ≥2 metrics, plus later market criteria |

**Ruling ask (R-06 / R-07):**

1. Keep public copy on **Provisional / Established / Deep**, and treat “Virgin” only as an internal name for the unranked period board — **or**  
2. Publish customer names *Virgin coverage* and *Investable ranking* as aliases of provisional-unranked vs established/deep — **or**  
3. Reject both new names.

Until ticked, engineering will not add Virgin / Investable strings to public UI.

**Investable criteria (when R-07 is confirmed):** start with today’s tier gate; add a written, uniform, market-level checklist (consistency of disclosure, closures, any investment-relevant screens). Each new screen is a methodology row + ledger impact table before it removes or adds a ranked name.

---

## 4. Target operating model (accepted revised)

```text
Exchange / IR / (third party) document
        ↓
Engineering: identify → ingest → extract (AI Labeler by market/sector)
        ↓
QC AI  →  QA AI     (quality layers; do not publish)
        ↓
Human Labeler (Ops or Labeling seat): submit dual-cited row
        ↓
Human Reviewer (different account): accept → hand_labeled
        ↓
Reviewer or Ops: request publication (optional move off Labeler)
        ↓
Different Reviewer / Admin: decide
        ↓
Engineering release gates + Admin/Owner manual sign-offs
        ↓
Ledger + changelog → published level
```

| Department | Owns | Desk seats (today) |
|---|---|---|
| Engineering | Architecture, rollout, source id, ingest, extract, traceability, eng QC/QA tooling, automated release gates | Platform / eng ops (`admin.team`, deploy keys) |
| Operations | Human label submit, human accept, publication request/decision, day-to-day market coverage | `labeler.team`, `reviewer.team`; publish decide: `reviewer.team` / `admin.team` / `dk@` |
| QA | Second AI layer criteria; sample audits of accepted rows; release checklist against index integrity | Compliance / QA seat (to be named); counsel sign-off stays Admin/Owner |

**Identity (R-03):** a different person is a **different account id**. Same account on two IPs is one person. Same IP with two accounts is allowed (shared office) but may be **flagged** on the audit log — never required as a hard gate.

---

## 5. Updated flow (accepted set)

See companion diagrams in chat / attach below when this note is circulated.

1. Capture guidance for period × parameter from an eligible source.  
2. If no result → mark Pending; no score point.  
3. AI propose + QC + QA → human submit → different human accept.  
4. Company may show a Provisional GCI when closed dual-cited rows exist but depth is thin.  
5. Investable / Established–Deep ranking only after depth (and later market) filters.  
6. Publication **decision** by Reviewer/Ops admin; never the same account that requested.

---

## 6. Out of scope for this ruling

- Changing `gci_scoring` constants or promoting GCI Core from shadow.  
- SEBI RA / retail Buy Hold Sell.  
- Replacing `sales@citealpha.com` as the public inbox.

---

## 7. Next after owner ticks R-01…R-09

1. Update `docs/kb/08-data-labeling.md` and the publication sequence in runbooks.  
2. If R-06/R-07 introduce customer-facing names: copy pass (`public-copy-voice`) + methodology changelog the same day.  
3. If R-02 ships AI Labeler pools: extend extract/review queue; do **not** auto-set `hand_labeled`.  
4. If R-08 moves request off Labeler: API still enforces `requested_by ≠ decided_by`.
