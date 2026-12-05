# CiteAlpha — Response to CloudThat POC Questionnaire

**Version 3.2 | 5 December 2026**  
**Entity:** Ocotillo Innovation Private Limited (CiteAlpha)  
**Status:** External-ready after owner review · Prefer NDA before kickoff materials  
**POC framing:** Candidate detectors + internal validation scorecard that feed CiteAlpha’s existing classify and score APIs — not a second GRIL and not a second scorer.

---

## Positioning (read first)

CiteAlpha already ingests filings, extracts guidance candidates, classifies relevance, and computes GCI in its own stack. CloudThat’s POC proves **high-recall candidate detection** from noisy PDFs/transcripts, packages detectors for our AWS working environment, and produces an **internal validation scorecard**. Relevance class, formula linkage, revision policy and GCI scores remain CiteAlpha-owned and are consumed via API or fixtures. Do not reimplement those rules in Bedrock prompts as the production classifier.

---

## 1. GCI and POC scope

**Q: Confirm the POC focuses on identifying relevant guidance parameters and extracting values, revisions and audit trail, with GCI scoring and revision weighting out of scope.**

**A:** Partially confirmed, with a clearer split of ownership:

- **In POC (CloudThat):** high-recall candidate detection (quote, character offsets, document hash, optional metric guess); packaging for our existing AWS stack; audit fields on each candidate; internal validation scorecard that **displays** CiteAlpha-returned class/score where available.
- **Out of POC (CiteAlpha-owned):** relevance classification, formula linkage, revision weighting, recency treatment, GCI scoring and publication.

CloudThat may propose a provisional label for error analysis only; CiteAlpha APIs remain authoritative.

**Q: Does the product include a component for identifying and extracting guidance? How does it work, what are its limits and accuracy? Extend or replace?**

**A:** Yes. CiteAlpha runs a production extraction and classification path on its existing AWS stack (ECS, Amazon Bedrock, current data stores) with human review. Internal design, prompts, taxonomy and accuracy figures are proprietary and will be shared only under NDA, and only to the extent needed for API integration.

The POC should **extend**, not replace, that path: deliver candidate detectors that our flow can call. The POC is detector evaluation and packaging against our APIs — not a new cloud platform and not a second classifier.

**Q: Suggest one to three companies and reporting periods.**

**A:** Five to ten Indian listed companies across at least two industries (for example financials, industrials, and consumer/retail), covering roughly the last two fiscal years. Final names and the gold-set document list are confirmed at kickoff (Appendix at SOW). CiteAlpha covers public listed companies only; private companies are out of scope. Any non-India detector eval stays internal to CiteAlpha and is not a POC deliverable.

**Q: Engagement model, standalone or production-ready, and timeline.**

**A:** End-to-end POC delivered by CloudThat, with CiteAlpha providing documents, a scoped taxonomy sample, gold labels and reviewers. Detectors should be packaged to run against our existing AWS working environment so a later integration SOW is possible — but **this POC does not include production write-back or cutover**. Proposed duration: about six to eight weeks, confirmed in the SOW.

---

## 2. Parameter taxonomy

**Q: Share the parameter taxonomy for the selected companies with definitions.**

**A:** A **scoped** taxonomy for the pilot companies (definitions sufficient for detector evaluation) will be shared at kickoff under NDA. The full taxonomy, formula graph and admission policy remain proprietary and are not transferred by this engagement.

**Q: How do you determine which parameters are relevant, especially for multi-segment companies? Should the POC identify only taxonomy parameters or also discover new ones?**

**A:** Relevance is decided by CiteAlpha after candidates are proposed. For the POC:

1. Detectors should surface candidates that look like forward-looking guidance tied to financial or operating metrics in the shared scoped taxonomy.
2. Detectors may also flag clear out-of-taxonomy metric-like statements as **discovery candidates** for human review.
3. Discovery candidates are never auto-added to the taxonomy and are never scored by CloudThat.

Segment vs consolidated cues in the quote should be preserved when present; CiteAlpha maps segments.

**Q: Other closely related parameters the system should distinguish beyond reported vs constant currency and EBIT vs EBITDA margin?**

**A:** For detector quality, preserve distinctions visible in the text where possible, including for example:

- Standalone vs consolidated  
- Gross sales vs net sales / revenue  
- Point value vs range vs one-sided bound  
- Percentage growth vs absolute level  
- Annual vs half-yearly vs quarterly cadence  
- Unit / scale cues (thousands, millions, crores) and currency when stated  

Authoritative parameter IDs and accounting-basis normalisation are applied by CiteAlpha, not reimplemented in the detector.

---

## 3. Guidance extraction rules

**Q: How to distinguish formal guidance from aspirations, targets, historical results and general commentary?**

**A:** CiteAlpha applies those policies after candidates are proposed. For the POC, detectors should prefer issuer-attributable, forward-looking statements with a period and (where present) a number or clear direction, and should still capture borderline candidates rather than drop them. Worked public examples will be walked at kickoff under NDA. The transferable rulebook is not included in this response.

**Q: Is qualitative guidance in scope? Rules to avoid duplicating information already captured quantitatively?**

**A:** Direction-only (non-numeric) forward-looking statements are in scope as **candidates**. CiteAlpha assigns track and deduplication against numeric records. Detectors should not invent a parallel qualitative scoring model; emit the quote and let CiteAlpha classify.

**Q: How to link initial guidance with reiterations, revisions and withdrawals? Treatment of ranges, conditions and conflicts?**

**A:** Revision linkage, change type, range handling, conditions and conflict adjudication are CiteAlpha-owned. Detectors should:

- Preserve the quote, any stated range endpoints, and publication/public-availability time  
- Prefer linking candidates that clearly refer to the same metric and target period when obvious from the document  
- Not silently drop conflicting mentions — emit them with evidence for CiteAlpha adjudication  

**Q: Should the POC extract actual results? How to handle unreported actuals (for example capex)?**

**A:** Detectors may surface result-like statements as candidates when they appear in supplied filings. CiteAlpha decides which rows are scored actuals and how missing actuals are marked. CloudThat must not invent actuals or treat a missing actual as zero.

---

## 4. Output, traceability and look-ahead bias

**Q: Review the proposed fields; hash for document, value or both; immutable change log; existing schema.**

**A:** The proposed fields are a good base. For each **candidate**, we expect at least:

- Parameter guess (optional), value or range if stated, unit, currency, fiscal period cues  
- Guidance / document date, source document ID, publication or public-availability timestamp, extraction timestamp  
- Page or section reference, supporting quote, character offsets  
- SHA-256 of source document bytes **and** of the extracted quote (algorithm recorded)  
- Model / prompt version  

CiteAlpha will add class, formula link, track, family/vintage and QC fields after classify. Full output schema shared under NDA at kickoff. Eval and candidate logs should be append-only (no overwrite of earlier records). CiteAlpha remains system of record; POC stores are working copies only.

**Q: Additional controls for look-ahead bias and how to validate?**

**A:** Use exchange or issuer **public-availability** time as the as-of date, never ingestion time. Never use a later document to interpret an earlier one. Validate by replaying a historical cut-off and confirming outputs equal what was knowable then (CiteAlpha will supply leak-test cases on the gold set).

**Q: Standardising fiscal periods, units, currencies; consolidating duplicates; source of record.**

**A:** Store the issuer’s fiscal calendar, unit and currency **as reported**. Standardise only in CiteAlpha’s comparison layer. Duplicate mentions across documents should be retained as linked occurrences for audit; earliest public occurrence informs issuance time. CiteAlpha sets the source-of-record rules.

---

## 5. Source documents and current architecture

**Q: Which document types and formats? Other languages?**

**A:** For the POC: quarterly and interim results, investor presentations, earnings call transcripts and exchange filings (annual reports only where needed for context). Formats: digital PDF primarily, some HTML, some scanned PDFs. English only for the POC. Source priority for materials we supply: exchange filings first, issuer website second.

**Q: Architecture walkthrough and integration preference.**

**A:** A technical walkthrough is arranged under NDA at kickoff. High-level only for this reply: production runs on ECS with Amazon Bedrock and existing data stores; we do not want a parallel document system of record (no DynamoDB SoR for CiteAlpha data). Preferred integration: detectors expose an API or batch job that emits candidate JSON into our existing flow; S3 holds working copies and eval artefacts only.

**Q: Volumes, frequency and turnaround; performance and cost at scale?**

**A:** POC volume: on the order of 50–100 documents across the selected companies and about two fiscal years (exact list at kickoff). Report per-document cost and latency. Production-scale load testing is not a POC exit criterion; production volume targets are shared later if a follow-on SOW is agreed.

---

## 6. Validation and data security

**Q: Success measures, target accuracy, ground truth and edge cases.**

**A:** Success is measured against a CiteAlpha-locked **gold set** (versioned by end of week 1):

| Criterion | Gate |
|---|---|
| Gold set | Locked and versioned before recall is scored |
| Detector recall on gold Direct / in-scope guidance | Target ≥85%; stretch 95% — report both |
| Precision | ≥90% of detector→CiteAlpha-Direct items confirmed by CiteAlpha review |
| Evidence trail | 100% of candidates carry quote, offsets and document hash |
| Ownership | CiteAlpha remains authoritative for class and score; no production writes |
| Scorecard | Internal validation pack (PDF/Excel) for in-scope companies; factual-data disclaimer; not investment advice |

Edge cases to exercise: conditionals, ranges, revisions/withdrawals, narrative-only text, undated commitments, direction-only statements, and out-of-taxonomy discovery candidates. Ground truth is provided for selected companies where available.

**Q: Deployment in your AWS account or CloudThat environment? Confidentiality and LLM restrictions?**

**A:** Preferred: CiteAlpha-controlled AWS account or dedicated environment, in the India region or another region we agree in writing. LLM terms: no training on CiteAlpha data; no retention beyond the engagement; model and prompt versions logged. Prompts, fine-tunes and eval artefacts trained on CiteAlpha materials are assigned to CiteAlpha on payment. Final terms in the SOW and a data-protection agreement. Prefer NDA before taxonomy sample, schema, architecture detail and gold labels.

---

## 7. Inputs requested

| Input | Status |
|---|---|
| POC scope document (summary) | Will provide — summary version only |
| Parameter taxonomy for selected companies | Will provide — scoped sample under NDA at kickoff |
| Sample source documents with dates, including revisions | Will provide |
| Output schema and ground-truth examples | Schema under NDA; ground truth where available |
| Architecture or data-flow overview | High-level under NDA at kickoff |

---

## Explicit non-goals (for the SOW)

- Does not replace CiteAlpha relevance classification or GCI scoring  
- Does not write to CiteAlpha production stores or publish scores  
- Does not introduce a parallel document system of record  
- Does not invent actuals or synthetic score history  
- Does not produce Buy/Hold/Sell or investment recommendations  

---

*Legal entity: Ocotillo Innovation Private Limited · Product: CiteAlpha · Confidential — for CloudThat engagement use after owner approval.*
