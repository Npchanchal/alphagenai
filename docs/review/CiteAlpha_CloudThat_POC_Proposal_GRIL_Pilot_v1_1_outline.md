# CiteAlpha × CloudThat POC — v1.1 rewrite outline

Source: `CiteAlpha_CloudThat_POC_Proposal_GRIL_Pilot_v1_0.docx` (27 Nov 2026)  
Review date: 27 Nov 2026  
Status: **internal rewrite brief** — paste into the next Word pass for CloudThat

## Positioning change (must land in title + §1)

| | v1.0 | v1.1 |
|---|---|---|
| Title | GRIL Pilot: Guidance Identification and Scorecard | **Guidance Candidate Detectors + Validation Scorecard** (GRIL-assisted) |
| Gap claim | GRIL “designed but not yet productionised” | CiteAlpha **owns** GRIL classify (`services/gril.py`, P1 shipped). Gap is **ML candidate detection**, hard-PDF ingest assist, and an **internal validation scorecard** that calls CiteAlpha for class + score |
| System of record | Implied DynamoDB + AWS pipeline | **CiteAlpha APIs / stores**; AWS holds working copies and eval artefacts only |
| Score ownership | “Does not compute GCI” (but scorecard shows scores) | Scorecard **pulls** scores from CiteAlpha engine (or mock). CloudThat never reimplements scoring or GRIL rules |

One-line thesis for the cover:

> CloudThat builds and evaluates AWS candidate detectors that feed CiteAlpha’s existing GRIL classify and GCI engine, and ships an internal validation scorecard for 5–10 Indian listed companies — not a second GRIL or a second scorer.

---

## §1 Why this POC

**Keep:** Do not rebuild extraction; CloudThat’s Bedrock/Textract strength; complement not duplicate.

**Cut:** “layer CiteAlpha has designed but not yet productionised: GRIL”.

**Replace with:**

1. CiteAlpha already extracts, stores filings once, classifies relevance (GRIL P1), and scores GCI.
2. What is still thin: **high-recall candidate detection** from noisy transcripts/PDFs, and a **judge-ready validation pack** for pilot review.
3. CloudThat’s job: detectors + packaging on AWS; CiteAlpha’s job: GRIL class, formula link, score, dual citation gates.

---

## §2 Recommended POC

**Rename:** “GRIL Pilot” → **“Candidate Detector + Validation Scorecard Pilot”**.

| Item | v1.0 | v1.1 |
|---|---|---|
| Objective | Prove GRIL can identify/classify | Prove detectors catch GCI-relevant **candidates** with measurable recall vs a CiteAlpha gold set; class/score come from CiteAlpha |
| Input | Same (5–10 India names, 2–3 sectors) | Same + **CiteAlpha-owned gold labels** before week 2 |
| Output | Structured records + scorecard | Candidate JSON (quote, offset, metric guess) → CiteAlpha annotate → **internal** PDF/Excel scorecard |
| Duration | 6–8 weeks | Keep |
| AWS services | Bedrock, SageMaker, Textract, Comprehend, S3, DynamoDB, Lambda | **Bedrock + Textract + S3 + Lambda** as primary. SageMaker only if week-4 eval shows Bedrock insufficient. **No DynamoDB as system of record** (eval tables in S3/CSV OK). Comprehend optional, not required |
| Success metric | 95% recall on R1 | See §10 — locked gold set first; 95% as stretch, not gate |

---

## §3 Scope: what the POC does

**Rewrite as a numbered contract:**

1. Ingest CiteAlpha-supplied transcripts/filings (PDF/text) into an S3 working bucket (copies only).
2. Segment sentences / table cells / speaker turns.
3. Run **two independent candidate detectors** (union); emit candidates with quote, char offsets, document hash.
4. Call CiteAlpha **GRIL classify + formula link** (API or batch stub) — do **not** reimplement the six-test / taxonomy rules in Bedrock prompts as the production classifier.
5. Call CiteAlpha **score endpoint** (or fixture) for closed rows that already have dual citations.
6. Emit per-company **internal Validation Scorecard** (PDF + Excel).
7. Measure recall/precision vs gold set; produce eval report.

**Optional footnote:** Bedrock may *propose* a relevance class for error analysis; CiteAlpha GRIL remains authoritative.

---

## §4 What the POC does not do

**Keep** all four v1.0 bullets; **add:**

- Does not replace `services/gril.py` or become a second relevance owner.
- Does not write to CiteAlpha production stores or publish scores.
- Does not introduce DynamoDB / a parallel document store as source of truth.
- Does not invent actuals or synthetic score history.
- Does not produce Buy/Hold/Sell or investment recommendations.
- Does not cover undefined “12 POC cases” unless CiteAlpha attaches that appendix.

---

## §5 Validation Scorecard deliverable

**Rename:** “GCI Scorecard” → **“Internal Validation Scorecard”** (every page footer: *Internal pilot — not for distribution / not investment advice*).

| Section | v1.1 content rules |
|---|---|
| Company header | Keep; add **data as-of date** and **confidence tier** when a CiteAlpha score is shown |
| Guidance table | Keep; **relevance class + formula link must be CiteAlpha GRIL output**, not model-only |
| Actuals table | Only rows CiteAlpha already holds with source quote; no invented actuals |
| GCI score | CiteAlpha-returned only; show Met/Missed/Exceeded/PENDING from engine; blank/`—` if engine returns none |
| Formula trace | From CiteAlpha `formula_link` + score breakdown; CloudThat formats, does not invent deltas |
| Audit trail | Detector model/prompt version; CiteAlpha GRIL/scorer version; H1/H2 reviewer ids when P2 queue exists; QC verdict |

**Footer disclaimer (required):** factual research data on guidance delivery; not SEBI RA advice; Ocotillo Innovation Private Limited / CiteAlpha.

---

## §6 Why this is right for CloudThat

**Keep** AWS-strength and case-study angles.

**Rewrite bullet 3–4:**

- Complements CiteAlpha’s **shipped** GRIL + GCI engine instead of re-owning them.
- Produces a reusable **detector pattern** CiteAlpha can call; production classify/score stay in CiteAlpha.

**Cut:** “we built the relevance-identification layer” → **“we built high-recall guidance candidate detectors for a financial delivery index”**.

---

## §7 Alternative POC ideas

| Idea | Fit | v1.1 note |
|---|---|---|
| Candidate Detector + Validation Scorecard (**recommended**) | High | Real gap; AWS-native; clear metric |
| Validation Scorecard generator only | Medium | Useful packaging; weaker ML case study |
| Full GRIL rebuild on Bedrock | **Reject** | Duplicates shipped `gril.py` |
| Plugin/formula engine | Low | CiteAlpha owns it |
| Full extraction rebuild | Low | Duplicates citealpha.com / `doc_store` |
| Chatbot/Q&A over GCI | Medium | Generic; many vendors |

---

## §8 Engagement structure

Keep the week grid; **retarget deliverables:**

| Week | Activity | Deliverable |
|---|---|---|
| 1 | Kickoff; gold-set lock (companies + labeled Direct/Indirect/…); AWS env; API access | Signed SOW; S3 working bucket; **gold set v0** |
| 2–3 | Ingest, segment, detector v1 | Pipeline on 2 companies; candidate JSON schema agreed |
| 4 | CiteAlpha GRIL/score integration; second detector; early recall | Working path on 5 companies |
| 5 | Validation Scorecard (PDF/Excel) | Scorecards for 5; disclaimer footer |
| 6 | Scale to ≤10; recall/precision vs gold | Eval report; scorecards |
| 7–8 | Human validation (CiteAlpha H1/H2), tuning, handover | Final report; detector code; runbook; **no production cutover** |

---

## §9 Data and access from CiteAlpha

**Keep** samples, formula graph / parameter registry, GRIL rules (as **reference**, not to reimplement).

**Add / clarify:**

1. Read access to CiteAlpha annotate/score API (or recorded fixtures if live env is late).
2. **Gold set:** CiteAlpha labels Direct/R1 (and class) on the test documents before recall is measured.
3. Human reviewers for validation (CiteAlpha seat), not CloudThat-only QC.
4. Company list and sector list attached as Appendix A (replace vague “12 POC cases”).

---

## §10 Success criteria

| Criterion | v1.1 gate |
|---|---|
| Gold set | Locked by end of week 1; versioned |
| Recall | **Target ≥85%** on gold Direct/R1; **stretch 95%** — report both |
| Precision | ≥90% of detector→CiteAlpha-Direct items confirmed by CiteAlpha H1 |
| Formula link | 100% of CiteAlpha-Direct items carry `formula_link` from GRIL |
| Scorecard | Internal pack for all in-scope companies with drill-down to quote |
| Architecture | End-to-end on AWS **working copy**; documented; CiteAlpha remains SoR |
| Non-goals met | No second GRIL; no production writes; no external publish |

---

## §11 Commercial structure

**Keep** fixed-scope 6–8 weeks and team shape.

| Item | v1.1 suggestion |
|---|---|
| Price / milestones | *[Owner to fill]* — e.g. 30% kickoff, 40% gold+mid eval, 30% handover |
| Acceptance | Written sign-off on §10 gates; CiteAlpha eng + product |
| IP — CiteAlpha | GRIL methodology, taxonomy, formula graph, gold labels, scorecard **template** and any CiteAlpha API contracts; all GCI numbers |
| IP — CloudThat | Generic AWS implementation patterns and IaC **not** encoding CiteAlpha taxonomy |
| IP — joint / assign | Prompts, fine-tunes, eval harness trained on CiteAlpha docs → **assigned to CiteAlpha** on payment (state explicitly) |
| Follow-on | Optional detector integration behind CiteAlpha feature flag; no automatic production merge |
| Compliance | Scorecard and demos carry factual-data disclaimer; no retail advice claims |

---

## New §12 — Architecture sketch (add page)

```text
Filings / transcripts (CiteAlpha-supplied)
        │
        ▼
  S3 working copy ──► Textract / segment ──► Detector A ∪ Detector B
        │                                        │
        │                                        ▼
        │                              candidate JSON (quote, offsets)
        │                                        │
        │                                        ▼
        │                         CiteAlpha API: GRIL classify + score
        │                                        │
        └────────────────────────────────────────┴──► Validation Scorecard
                                                      (PDF/Excel, internal)
```

Hard rules on the page: no DynamoDB SoR; no Bedrock as authoritative classifier; no write-back to production without a separate SOW.

---

## New Appendix A — Pilot universe (placeholder)

| # | Company | Ticker | Sector | Docs in gold set | Notes |
|---|---|---|---|---|---|
| 1–10 | *CiteAlpha to fill* | | | | Sensex/Nifty beachhead preferred |

Drop the orphan reference to “12 POC cases” unless this appendix lists them.

---

## Edit checklist before Word v1.1 leaves the building

- [ ] Title and §1 no longer say GRIL is unbuilt
- [ ] CloudThat owns detectors + packaging; CiteAlpha owns GRIL + score
- [ ] DynamoDB demoted or removed as SoR
- [ ] Scorecard renamed Internal Validation Scorecard + disclaimer
- [ ] Success metrics tied to a week-1 gold set; 95% is stretch
- [ ] IP assigns prompts/fine-tunes/eval on CiteAlpha data to CiteAlpha
- [ ] Architecture diagram page added
- [ ] Company list appendix replaces “12 POC cases”
- [ ] Legal entity line: Ocotillo Innovation Private Limited / CiteAlpha
- [ ] No Buy/Hold/Sell anywhere

---

## Suggested cover block for v1.1

**CiteAlpha × CloudThat**  
Proof of Concept Proposal  
**Candidate Detectors + Internal Validation Scorecard**  
*(feeds CiteAlpha GRIL classify and GCI engine)*  
Version 1.1 | *[date]* | For discussion with CloudThat  

Entity: Ocotillo Innovation Private Limited (CiteAlpha)
