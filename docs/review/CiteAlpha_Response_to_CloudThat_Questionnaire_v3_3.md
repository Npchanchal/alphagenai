# CiteAlpha — Response to CloudThat POC Questionnaire

**Version 3.3 | 5 December 2026**  
**Entity:** Ocotillo Innovation Private Limited (CiteAlpha)  
**Status:** External-ready after owner review · Prefer NDA before kickoff materials  

**POC framing:** Prove that **Amazon Bedrock and/or SageMaker** can replace our current Gemini / ChatGPT-class model path for guidance extraction at **India main-board scale**, with a measured plan to complete extract-and-score coverage for **all eligible NSE and BSE listed equities in about 10 calendar days**. CiteAlpha keeps relevance classification, scoring rules and publication. CloudThat owns the AWS model, throughput, cost and packaging work — not a second GCI engine.

---

## Positioning (read first)

CiteAlpha already has an India extract → classify → score pipeline. Today’s bottleneck for a full NSE/BSE pass is **model provider cost, quota, latency and operational fit** (Gemini / OpenAI-compatible paths), not reinventing the product logic.

What we want from CloudThat:

1. **Model substitution on AWS** — evaluate Bedrock (primary) and SageMaker only if Bedrock cannot meet quality or throughput; same extract job contract, provider behind our existing client.
2. **Quality parity** — accepted guidance items stay within an agreed band of the current Gemini / ChatGPT baseline on a locked sample (details under NDA).
3. **Throughput to universe** — architecture, quotas, batching and cost model such that a full eligible NSE + BSE main-board backfill/refresh can finish in **about 10 days**.
4. **No product fork** — do not reimplement relevance rules, taxonomy admission or GCI scoring in prompts as a parallel system of record.

---

## 1. GCI and POC scope

**Q: Confirm the POC focuses on identifying relevant guidance parameters and extracting values, revisions and audit trail, with GCI scoring and revision weighting out of scope.**

**A:** Confirmed on product ownership; the POC emphasis is **provider and scale**, not rebuilding GRIL/GCI:

| In POC (CloudThat) | Out of POC (CiteAlpha) |
|---|---|
| Bedrock / SageMaker model selection and prompting only as needed to call our existing extract contract | Relevance classification, formula linkage, revision weighting, recency, GCI math, publication |
| Throughput design: concurrency, Batch/Flex or equivalent, quotas, retries, cost per document | Changing published index methodology |
| Side-by-side quality eval vs Gemini / ChatGPT baseline on a CiteAlpha-locked sample | Replacing our document store or APIs |
| Runbook to complete eligible NSE + BSE equities in ~10 days | Production cutover without a separate acceptance gate |

Extraction of values, revisions and audit fields stays in scope **only** as the workload that must run on AWS models at scale. Scoring stays in CiteAlpha’s engine; CloudThat does not re-score.

**Q: Does the product include a component for identifying and extracting guidance? How does it work, what are its limits and accuracy? Extend or replace?**

**A:** Yes. CiteAlpha already extracts guidance from exchange filings and issuer materials, with human review where required. The path is provider-agnostic behind an internal LLM client; Gemini / ChatGPT-class models are in use today, and a Bedrock path already exists in code but is not yet the production default (quota and baseline comparison still open).

**Limits we want the POC to address (not proprietary algorithm detail):** external API cost and rate limits, India-region operational preference, and whether AWS models can sustain a full-universe pass in ~10 days at acceptable quality.

Internal prompts, accuracy figures and taxonomy remain proprietary (NDA, only what integration needs). Prefer **extend / substitute the model backend** — do not replace the product pipeline or build a second extractor as system of record.

**Q: Suggest one to three companies and reporting periods.**

**A:** Two layers:

1. **Quality bake-off (weeks 1–3):** a CiteAlpha-locked sample — on the order of a few dozen stored filing pieces across ~10–15 Indian listed companies and at least two sectors — same text for every model. Exact list at kickoff under NDA.
2. **Scale proof (later weeks):** design and, if quotas allow, a measured slice toward **all eligible NSE and BSE main-board equities** (SME boards out of scope unless we say otherwise), with the operating target of a full pass in **about 10 calendar days**. Final universe definition and lookback window (for example filings since a stated cut-off) are confirmed in the SOW.

Private companies are out of scope. Non-India names are not a POC deliverable.

**Q: Engagement model, standalone or production-ready, and timeline.**

**A:** End-to-end delivery by CloudThat, with CiteAlpha providing sample documents, gold labels for the bake-off, reviewers, and access to a CiteAlpha-controlled AWS account. Output should plug into our existing extract job / client contract so we can switch provider by configuration.

- Engagement length: about **six weeks** (confirm in SOW).  
- Operational target the POC must size and demonstrate a path for: **full eligible NSE + BSE extract-and-score coverage in ~10 days**.  
- This POC ends at acceptance of model choice, throughput/cost plan and a measured pilot — **not** automatic production cutover.

---

## 2. Parameter taxonomy

**Q: Share the parameter taxonomy for the selected companies with definitions.**

**A:** A **scoped** parameter list for the bake-off sample is shared at kickoff under NDA (enough to judge extract quality). The full taxonomy and admission policy stay proprietary and are not transferred.

**Q: How do you determine which parameters are relevant, especially for multi-segment companies? Should the POC identify only taxonomy parameters or also discover new ones?**

**A:** Relevance stays CiteAlpha-owned after extraction. For the POC, AWS models should follow the **same extract contract** we use today (emit structured guidance candidates from the document; preserve segment vs consolidated cues when stated). Do not invent a new relevance engine. Out-of-taxonomy metric-like statements may be flagged as discovery candidates for our review; they are not auto-added and are not scored by CloudThat.

**Q: Other closely related parameters the system should distinguish beyond reported vs constant currency and EBIT vs EBITDA margin?**

**A:** Preserve distinctions that appear in the text (for eval parity with the baseline), for example: standalone vs consolidated; gross vs net sales; point vs range; growth % vs level; annual vs interim cadence; unit/scale and currency when stated. Authoritative IDs and normalisation remain CiteAlpha’s.

---

## 3. Guidance extraction rules

**Q: How to distinguish formal guidance from aspirations, targets, historical results and general commentary?**

**A:** CiteAlpha’s current extract prompts and post-checks already encode this; CloudThat’s job is to achieve **comparable output quality** on Bedrock / SageMaker, not to redesign the policy. Worked examples and the locked sample are shared under NDA at kickoff. The full rulebook is not in this response.

**Q: Is qualitative guidance in scope? Rules to avoid duplicating information already captured quantitatively?**

**A:** Direction-only statements remain in scope **if** our current extract contract includes them on the baseline. Deduplication and track assignment stay CiteAlpha-side. Do not build a separate qualitative scorer in the POC.

**Q: How to link initial guidance with reiterations, revisions and withdrawals? Treatment of ranges, conditions and conflicts?**

**A:** Revision linkage and conflict adjudication are CiteAlpha-owned. Models should preserve quotes, range endpoints and public-availability cues; emit conflicting mentions with evidence rather than dropping them. Linkage quality is measured against our gold set where labeled — not reimplemented as a CloudThat rules engine.

**Q: Should the POC extract actual results? How to handle unreported actuals (for example capex)?**

**A:** Follow the same contract as production extract: surface actuals when present in supplied filings. CiteAlpha marks missing actuals; never invent figures or treat missing as zero. XBRL or non-model actual paths, where we already use them, stay CiteAlpha-owned and are out of CloudThat’s model bake-off unless we explicitly include them in the SOW.

---

## 4. Output, traceability and look-ahead bias

**Q: Review the proposed fields; hash for document, value or both; immutable change log; existing schema.**

**A:** Keep compatibility with our existing extract output. Minimum for each model call artefact:

- Value or range if stated, unit, currency, period cues  
- Source document ID, public-availability timestamp, extraction timestamp  
- Supporting quote and offsets where available  
- SHA-256 of source document bytes and of the quote (algorithm recorded)  
- **Provider, model ID, prompt/version ID**, latency, input/output tokens, estimated cost  

Full schema under NDA at kickoff. Logs append-only. CiteAlpha remains system of record.

**Q: Additional controls for look-ahead bias and how to validate?**

**A:** As-of = issuer/exchange public-availability time, never ingest time. No later document used to interpret an earlier one. Bake-off uses pre-stored pieces with fixed text so models are compared fairly. Scale runs must not pull future filings into a historical window.

**Q: Standardising fiscal periods, units, currencies; consolidating duplicates; source of record.**

**A:** Store as reported; CiteAlpha standardises at comparison time. Duplicates retained as linked occurrences for audit. Source-of-record rules stay CiteAlpha’s.

---

## 5. Source documents and current architecture

**Q: Which document types and formats? Other languages?**

**A:** Quarterly/interim results, investor presentations, earnings call transcripts, exchange filings (annual reports only where needed). Digital PDF primary; some HTML; some scanned PDFs. English for the POC. We supply stored copies for the bake-off so model comparison is not blocked on live exchange fetches.

**Q: Architecture walkthrough and integration preference.**

**A:** Walkthrough under NDA at kickoff. High-level: workloads already run on **ECS** in AWS; LLM access is abstracted in our client (Gemini / OpenAI-compatible today; **Bedrock Converse** path exists). Preferred POC shape:

1. Stay behind that client contract (swap provider/model via config).  
2. Primary candidate: **Amazon Bedrock** in an agreed India or nearby region (on-demand, cross-region, Batch/Flex as appropriate).  
3. **SageMaker** only if Bedrock cannot meet quality or the 10-day throughput/cost target.  
4. Working data in S3; **no new document system of record** (no parallel DynamoDB SoR for CiteAlpha filings).  
5. Throughput via job concurrency on ECS/Fargate (or equivalent batch), with quota plan and backoff — not a redesign of GCI services.

**Q: Volumes, frequency and turnaround; performance and cost at scale?**

**A:** This is a core POC deliverable.

- **Bake-off:** tens of stored pieces (exact count at kickoff) — quality, latency, tokens, cost per piece vs Gemini / ChatGPT baseline.  
- **Universe target:** all eligible **NSE + BSE main-board** equities; order-of-magnitude tens of thousands of model calls for a multi-year lookback (exact estimate refined with CloudThat from our coverage stats under NDA).  
- **Turnaround target:** complete extract (and hand-off to our scorer) for that universe in **about 10 calendar days**.  
- Deliverables: per-document latency and cost; required TPM/RPM quotas; Batch vs on-demand recommendation; concurrency plan; projected 10-day wall-clock and dollar cost; risks if quotas are denied.

Steady-state refresh volumes (new filings) are secondary; the POC must still show the architecture can absorb them after the backfill.

---

## 6. Validation and data security

**Q: Success measures, target accuracy, ground truth and edge cases.**

**A:**

| Criterion | Gate |
|---|---|
| Locked bake-off sample | Versioned before models are ranked |
| Quality vs Gemini / ChatGPT baseline | Keep ≥ **95%** of baseline **accepted** guidance items on the locked sample (or another band we set in the SOW after seeing the sample); report drops by reason |
| Evidence / provenance | Every extract logs model ID, prompt version, tokens, cost, document and quote hashes |
| 10-day universe plan | Written plan + measured pilot slice showing the full NSE/BSE eligible pass fits ~10 days at stated quotas and concurrency |
| Cost | Transparent unit economics (per piece and full-universe estimate) on Bedrock; SageMaker only if needed |
| Product boundary | No second relevance/GCI engine; no production write of published scores without CiteAlpha acceptance |
| Edge cases | Same family as production: ranges, revisions, conditionals, direction-only, weak attribution — scored against gold where labeled |

Ground truth: CiteAlpha-provided for the bake-off sample where available.

**Q: Deployment in your AWS account or CloudThat environment? Confidentiality and LLM restrictions?**

**A:** Preferred: **CiteAlpha-controlled AWS account**, India region (`ap-south-1`) or another region we agree in writing — needed for realistic Bedrock quota and cost work. LLM terms: no training on CiteAlpha data; no retention beyond the engagement; model and prompt versions logged. Prompts, fine-tunes and eval artefacts on our documents are **assigned to CiteAlpha** on payment. Support cases for Bedrock quotas may be raised jointly. NDA before sample corpus, schema, architecture detail and gold labels.

---

## 7. Inputs requested

| Input | Status |
|---|---|
| POC scope document (summary) | Will provide — summary version focused on AWS model swap + 10-day NSE/BSE throughput |
| Parameter taxonomy for selected companies | Scoped sample under NDA at kickoff |
| Sample source documents with dates, including revisions | Will provide (stored bake-off corpus) |
| Output schema and ground-truth examples | Schema under NDA; ground truth where available |
| Architecture or data-flow overview | High-level under NDA at kickoff (ECS + LLM client + Bedrock path) |

---

## Explicit non-goals (for the SOW)

- Does not replace CiteAlpha relevance classification or GCI scoring logic  
- Does not publish index levels or write production scores without acceptance  
- Does not introduce a parallel document system of record  
- Does not invent actuals or synthetic score history  
- Does not produce Buy/Hold/Sell or investment recommendations  
- Does not require SageMaker if Bedrock meets quality and the 10-day cost/throughput target  

---

*Legal entity: Ocotillo Innovation Private Limited · Product: CiteAlpha · Confidential — for CloudThat engagement use after owner approval.*
