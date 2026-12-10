# CiteAlpha Export Standard v1.5

Applies to every downloadable file in the Analyst login, for **any company, sector, market or reporting calendar**. Formats: Excel, CSV, MD, PDF, PPTX, DOCX. Users: equity research (buy-side, sell-side), credit analysts, IR officers, risk managers. Derived from the audit of `citealpha-results-prep-infy-2026-12-06` (xlsx + pptx), then checked against CiteAlpha's public company page, methodology summary and changelog. The full audit is in `CiteAlpha_INFY_sample_audit_INTERNAL.md` and is not shipped to users.

## 1. Principles

1. **One row, one data point.** No numbers inside prose.
2. **Every data point is clickable** to its own source (rules in section 7.1).
3. **Numbers are numbers.** Ranges are low/high columns; results are formulas.
4. **Facts is the only source of truth.** Every view (Delivery_Record, Guidance_History, Quarterly) is a formula that looks up Facts by `fact_id`. A hard-coded number in a view is a defect.
5. **Uncertain is labelled, not hidden.** `status = review` plus a per-fact flag. Never silently relabel a fact.
6. **Absence is explicit.** Missing data is a placeholder row in Gaps and a grey `n/a` cell in the view, never a blank or an unrelated filler (section 7.2).
7. **Nothing company- or sector-specific in the core.** Sector differences live in extension packs (section 5).
8. **One data model, many renderings.** XLSX, CSV, MD, PDF, PPTX and DOCX are views of Facts and carry the same fact_ids.

## 2. Universal conventions (what makes it sector- and country-neutral)

| Topic | Rule |
|---|---|
| Company key | `company_id` = `EXCHANGE:TICKER` (e.g. `NSE:INFY`), `id_scheme = exchange:ticker`. Free to use, and what end users recognise. A bare ticker is not allowed: the same ticker can exist on several exchanges (the INFY pack cites both NSE and SEC filings). ISIN or LEI may be added later as optional columns without changing existing ones |
| Fiscal calendar | Never assume a year-end. Store `period_end` (ISO date) for every fact. `period_label` (FY26, Q2 FY27) is a convenience. State the company's fiscal year-end in README. 52/53-week filers use the actual period-end date |
| Period types | `FY`, `H` (half), `Q`, `YTD`, `TTM`, `POINT` (balance-sheet date). Semi-annual reporters use `H`; no quarter is invented |
| Period basis | `stated` (source gives the date), `derived` (computed from fiscal year-end), `inferred` (not stated; needs confirmation) |
| Currency | ISO 4217 in `currency`. Money normalised to **millions** of that currency (`unit = currency_mn`). Reported scale (crore, lakh, billion, thousand) is converted and noted |
| Ratios | Decimal fractions (0.031 = 3.1%), `unit = ratio`, displayed as % |
| Accounting basis | Stated in README (IFRS, US GAAP, Ind AS, local GAAP) and per fact in `accounting_standard` |
| Basis | `reported`, `cc` (constant currency), `organic`, `adjusted`, `pro_forma`. Taken from the source wording, not guessed |
| Comparison | `yoy`, `qoq`, `ytd`, `n/a`. Kept out of the metric code so growth of any metric uses the same code |
| Languages / scripts | Quotes stored verbatim in the filing language; optional `quote_translation` column, labelled as translation |
| Dates | ISO 8601. `published_date` is the date of the source document, never the date a guide was first given |

## 3. File naming

`citealpha_{pack}_{company_key}_{as_of YYYY-MM-DD}_v{layout version}.{ext}`. `company_key` is the ticker, or `EXCHANGE-TICKER` where the same ticker exists on several exchanges. Companion CSVs add `_facts`, `_gaps`, `_flags`, `_company`, `_score_history`.

## 4. Data dictionary: Facts / CSV (25 columns)

| Column | Type | Rule |
|---|---|---|
| fact_id | text | `{EXCHANGE}-{TICKER}-{PERIOD_END yyyymmdd}-{PERIOD_TYPE}-{METRIC_CODE}-{BASIS}-{COMPARISON}-{VALUE_TYPE}`, upper case, unique. Placeholders reserve their id |
| company_id, id_scheme | text | `EXCHANGE:TICKER`, `exchange:ticker` |
| period_type, period_label, period_end, period_basis | text/date | `FY`, `H`, `Q`, `YTD`, `TTM`, `POINT`; label is a convenience; ISO date; `stated`, `derived` or `inferred` |
| metric_code, metric | enum, text | Core or extension code (section 5) and human label |
| basis, comparison, scope | enum | `reported`, `cc`, `organic`, `adjusted`, `pro_forma`; `yoy`, `qoq`, `ytd`, `n/a`; `consolidated`, `standalone`, a segment or geography name, or `not stated`. A side marked `not stated` is treated as unknown |
| value_type | enum | `actual`, `guide_low`, `guide_high`, `guide_point`, `guide_floor`, `guide_cap`, and `_revised` variants. Directional guidance is text and stays in Commentary |
| value, unit, currency | number, enum, ISO 4217 | Ratios as fractions (`ratio`); money in millions (`currency_mn`); also `count`, `x`, `days`, `bps` |
| accounting_standard | text | `IFRS`, `Ind AS`, `US GAAP`, local GAAP, or `not stated`. Never assumed |
| status | enum | `verified` (supported by its snippet as stored, or confirmed by CiteAlpha with the reason in note), `review` (needs a human check), `placeholder` (data not available; lives in Gaps, never in Facts) |
| flags | text | `;`-separated flag codes from section 7.3 |
| published_date | date | Date of the source document |
| src_id | int | Key to Sources |
| snippet_link, document_link | URL | Snippet page (may be shared or missing: see 7.1); original filing |
| corroborating_src | text | `;`-separated src ids restating the same fact. A results filing never corroborates a promise (6.1) |
| note | text | Reason for review, caveats |

## 5. Metric codes: core plus sector packs

**Core (every company):** `REVENUE`, `REV_GROWTH`, `GROSS_PROFIT`, `GROSS_MARGIN`, `EBITDA`, `EBITDA_MARGIN`, `OP_INCOME`, `OP_MARGIN`, `NET_INCOME`, `NET_MARGIN`, `EPS_DILUTED`, `CFO`, `CAPEX`, `FCF`, `TOTAL_DEBT`, `CASH`, `NET_DEBT`, `NET_DEBT_EBITDA`, `INT_EXPENSE`, `INT_COVERAGE`, `DPS`, `HEADCOUNT`.

**Sector packs (extension codes; proposed starting vocabulary, to be tested against filings).** A pack applies when a company's filings report those metrics. No classification is needed to select one.

| Pack | Example extension codes |
|---|---|
| Oil, gas, metals and mining | `PRODUCTION_VOLUME`, `REALISATION`, `RESERVES`, `AISC`, `REFINING_MARGIN`, `CAPACITY_UTILISATION` |
| Industrials and capital goods | `ORDER_BOOK`, `BOOK_TO_BILL`, `BACKLOG` |
| Consumer and retail | `SSSG`, `STORE_COUNT`, `UNIT_SALES`, `ASP`, `VOLUME_GROWTH`, `PRICE_MIX` |
| Health care and pharma | `RND_PCT_SALES`, `PIPELINE_COUNT`, `ANDA_FILINGS` |
| Banks and lenders | `NII`, `NIM`, `GNPA_RATIO`, `NNPA_RATIO`, `CASA_RATIO`, `CET1_RATIO`, `CAR`, `CREDIT_COST`, `LOAN_GROWTH`, `DEPOSIT_GROWTH`, `COST_INCOME` |
| Insurance and asset managers | `GWP`, `COMBINED_RATIO`, `VNB`, `VNB_MARGIN`, `SOLVENCY_RATIO`, `AUM`, `NET_FLOWS` |
| Technology and IT services | `LARGE_DEAL_TCV`, `ATTRITION`, `UTILISATION`, `ARR`, `NRR` |
| Telecom and media | `ARPU`, `SUBSCRIBERS`, `CHURN` |
| Utilities | `PLANT_LOAD_FACTOR`, `GENERATION_VOLUME`, `REGULATED_ASSET_BASE` |
| Real estate | `NOI`, `FFO`, `OCCUPANCY`, `PRE_SALES` |
| Credit overlay (any company) | `DEBT_MATURITY_1Y`, `LIQUIDITY`, `COVENANT_HEADROOM`, `RATING_ACTION`, `RATING` |

Rules: a new code needs a definition, unit, a `direction` (6.1) and a note on what the filing calls it. Codes are never reused with a different meaning. Company-specific KPIs use `metric_code = CUSTOM:<slug>`.

### 5.1 Industry classification: not in scope

Decision (CiteAlpha, Dec 2026): downloads carry no sector or industry classification. The company's exchange-qualified ticker is the identifier. Reasons: proprietary schemes such as GICS need a licence even for internal use, and open schemes (ISIC, NAICS, NIC) need a CiteAlpha-owned company-to-code assignment. If added later, it enters as new optional columns (`classification_scheme`, `classification_code`, `classification_source`) and no existing column changes. Peer comparison is then done by the analyst's own peer list, keyed on `company_id`.

## 6. Guidance shapes and history

Range (low/high), point, floor, cap, directional text. A guide is numeric only if the filing states numbers. Every issuance is its own row in `Guidance_History`: metric, basis, period, event (`initial`, `revised`, `current (unconfirmed)`), published date, low, high, midpoint, change vs the prior issuance (pp), `latest for period` (formula), status, source. A revised guide never overwrites the initial one. A period with no captured revision is shown as not captured, never as "no revision".

### 6.1 Delivery rules (aligned with CiteAlpha's published methodology and changelog)

- The promise is the **opening guided band**. In-year revisions are separate rows and never replace it.
- Outcome vocabulary, as on the company page: `exceeded` (above the band), `met` (inside), `missed` (below), `pending` (guide or actual missing), `not comparable`.
- A row is comparable only if the guide and the actual share the same basis, and the same scope when both are stated; the promise is dated before the result; and the promise and the result cite **different filings**. Otherwise it stays outside every count and shows `not comparable` (CiteAlpha changelog entries of 2026-10-24 and 2026-11-16).
- Each metric code carries a `direction`: `higher_is_better` (default), `lower_is_better` (e.g. working-capital days), or `outside_is_miss` (e.g. capex, R&D spend).
- `Result` in an export is the plain band test. The score itself applies further rules (direction, a minimum half-width for single-figure guides, revision penalties) and is not recomputed in the file.

## 7. Workbook layout

| Sheet | Purpose | Required |
|---|---|---|
| README | Metadata, score block, source-of-truth and placeholder rules, sheet index, run log (last) | Yes |
| Delivery_Record | Guided vs reported per fiscal year, one block per metric, result, variances and a comparability check as formulas | Per pack |
| Guidance_History | One row per issuance (section 6) | Per pack |
| Quarterly | Eight-quarter series, wide, with calculated changes | Per pack |
| Score_History | One row per published score change, from the ledger and changelog | When a score is shown |
| Commentary | Quotes with topic, signal and `include_in_default` | Per pack |
| Facts | Master long table, identical to `_facts.csv` | Yes |
| Gaps | Placeholders with reserved fact_id, persona, reason, owner, priority | Yes |
| Flags | Per-fact flags with severity | Yes |
| Sources | One row per source: links, full SHA-256, verification columns | Yes |

The company dimension ships as `_company.csv` (and in multi-company workbooks), not as a one-row sheet. The internal audit of the generator is never shipped.

**README required fields:** company, company_id, pack type, data-as-of, generated (UTC), run id, skill and schema version, source-of-truth statement, placeholder convention, fiscal year-end, accounting standard, reporting currency, units, basis definitions, score block (7.4), status counts, "not found" items.

### 7.1 Link rules

- A numeric cell links to the source record that supports **that** value (guide cells to the guidance source, actual cells to the results source).
- Use the CiteAlpha snippet link **only if it is unique to that source**. If one snippet page is shared by several sources, or none exists, link to the original filing and raise `SHARED_SNIPPET_PAGE` or `NO_SNIPPET_LINK`. A link must never point to a page that cannot contain the value.
- Both links stay in Facts and the CSV.
- A fact whose only source is a platform note (for example a changelog statement) is `review`, flagged `QUOTE_FROM_PLATFORM_NOTE`, and links to the filing the note cites.
- Text that cites several sources is split into one row per source. Where two sources support one cell, use `corroborating_src`.
- Verification columns in Sources: `link_check` and `quote_in_doc_check` take `not run`, `pass` or `fail`; `checked_at` is a UTC timestamp. A pack with `not run` says so in README.

### 7.2 Placeholders and Gaps

- A data point that should exist for the persona but is not available is a row in Gaps (`status = placeholder`) with a reserved `fact_id`, so it can move into Facts unchanged when the data arrives.
- Views show a grey `n/a` cell; formulas return `pending` or `n/a`, never an error and never a guess.
- Candidate values under review (e.g. a quarantined quote) are described in Gaps, not entered as numbers.
- Gaps carry `persona`, `owner` (Platform or Source) and `priority` (High, Medium, Low).
- `_gaps.csv` is shipped with the pack.

### 7.3 Flags

One row per fact per flag: `flag_id`, `severity`, `fact_id`, `flag_code`, `message`, `status`, `owner`. Codes (controlled list): `PERIOD_INFERRED`, `LABEL_NOT_IN_SNIPPET`, `SNIPPET_NOT_VERBATIM`, `NO_SNIPPET_LINK`, `SHARED_SNIPPET_PAGE`, `CORROBORATION_NOT_VERBATIM`, `CORROBORATION_IS_RESULT_FILING`, `ROUNDED_VALUE`, `SNIPPET_DEBRIS`, `QUARANTINED`, `QUOTE_FROM_PLATFORM_NOTE`, `SCORE_TIER_INCONSISTENT`. Severity: High = can change a number or a conclusion; Medium = misleads or blocks reuse; Low = cosmetic. The `flags` column in Facts lists the codes for filtering.

### 7.4 Score block

Any score shown carries, in README and in the MD front matter: name (Guidance Credibility Index), value, method and version (GCI Integrity v1), tier with its rule (Provisional: under 3 closed periods or 1 metric; Established: 3+ periods and 2+ metrics; Deep: 5+ periods and 2+ metrics), data-as-of (the date of the latest closed-period result in the score, not the pack date), closed periods and metrics counted, the companion indexes shown beside it (not part of the score), and links to the methodology page and the changelog. `Score_History` (and `_score_history.csv`) lists each published change: date, event, from, to, tier, what changed, where recorded. Where the changelog and the ledger or company page disagree, both are shown and the pack is flagged `SCORE_TIER_INCONSISTENT`.

## 8. Format profiles (same facts, different jobs)

| Format | Job | Rules |
|---|---|---|
| XLSX | Model feed, screening | Section 7. Live formulas, no merged cells, no hard-coded numbers in views, freeze panes, filters |
| CSV | Pipeline feed | One file per table, UTF-8 with header, no formatting: `_facts`, `_gaps`, `_flags`, `_company`, `_score_history` |
| MD | Reading, LLM and wiki ingestion | YAML front matter with the README fields; one table per section (delivery record, guidance history, quarterly, score history, commentary, flags, gaps, sources), plus the score block; fact_ids in flags; inline links; `n/a` for placeholders |
| DOCX | Reports, memos | Footnote per fact with fact_id and link; tables from Facts; metadata block on page 1; no hashes |
| PDF | Fixed record | Rendered from DOCX or PPTX; clickable links; fact_ids in footnotes; README block on the last page |
| PPTX | Meetings, committee packs | One claim per bullet; link on each number; sources as an appendix capped at two slides; full list in the companion XLSX |

Every non-tabular file ships with the companion XLSX/CSV and names it in its footer.

## 9. Persona views (all drawn from the same Facts, no extra data)

| User | What they need | Where it comes from |
|---|---|---|
| Equity research, buy-side, sell-side | Guide vs reported, margin and growth series, quote trail | Facts core, Delivery_Record, Guidance_History |
| Credit analyst | Leverage, coverage, maturities, liquidity, covenants, rating actions | Core debt codes plus credit overlay |
| IR officer | Track record vs own guidance, revision trail, wording consistency across calls, peer comparison | Delivery_Record, Guidance_History, Commentary |
| Risk manager | `status`, severity flags, score history, run id, hashes, change log between versions | Flags, Score_History, Sources, README |

A pack with no data for a persona's core need lists it in Gaps. It never fills the gap with unrelated text (the original sample's "Debt" row held an AI-investment quote).

## 10. Severity scale

High = can change a number or a conclusion. Medium = misleads or blocks reuse. Low = cosmetic.

## 11. Findings that drive the standard (INFY sample)

| Sev | Finding | How the standard handles it |
|---|---|---|
| High | A label contradicted its snippet ("EBITDA margin guided 21.1%" quoted an operating-margin actual) | `QUARANTINED` flag; value kept out of Facts; candidate described in Gaps |
| High | Guidance at stake listed only closed years; the live guide had no fiscal year | `Guidance_History`; `PERIOD_INFERRED`; FY27 initial guide is a placeholder |
| High | One link per statement; rows citing 2-10 sources linked to one | Per-cell links (7.1) |
| High | CiteAlpha snippet pages are shared across sources (guide and actual of each fiscal year; 18 of 35 sources) and missing for 8 | Link to the filing when shared or missing; `SHARED_SNIPPET_PAGE`; platform fix |
| High | Views duplicated numbers from Facts | Views are lookups (principle 4) |
| High | Corroborating sources 14 and 16-19 are the results filings themselves; a promise cited from the result filing is not a prior promise (CiteAlpha rule, 2026-11-16) | `CORROBORATION_IS_RESULT_FILING`; Comparable? column (6.1) |
| Med | Snippets for some sources look platform-normalised, not verbatim; hashes prove only that the stored string is unchanged | `SNIPPET_NOT_VERBATIM`, `CORROBORATION_NOT_VERBATIM`; `quote_in_doc_check` |
| Med | No margin guidance history, no FY27 initial guide, no debt or liquidity | Placeholders in Gaps (G-01 to G-08) |
| Med | Company page shows tier Provisional; the changelog says Deep (2026-10-24, 2026-12-05); its ledger table has no Infosys row after 2026-09-29 | `SCORE_TIER_INCONSISTENT`; both shown in Score_History |
| Med | Pack said "beat"; the company page says "Exceeded" | Outcome vocabulary (6.1) |
| Med | The platform already holds data the pack lacked: FY24 operating margin (guided 20-22%, actual 20.7%), revision trails, companion indexes | FY24 margin added as `review` with its source; the rest are Gaps G-13 and G-14 |

PPTX audit (18 slides): links only on the [n] markers of slides 2-7 (26 links; a number is not itself clickable); closed-year guidance presented as "at stake"; 10 of 18 slides are back-matter (6 Sources, 4 receipt) with no hyperlink runs found; slides 5 and 6 carry 2,364 and 1,595 characters. Handled by the PPTX profile in section 8.

## 12. Platform changes needed upstream (cannot be fixed in a downloaded file)

| Change | Why | Priority |
|---|---|---|
| One snippet page per snippet, with page and character offset; text-fragment deep link for HTML filings | Click lands on the exact sentence; removes `SHARED_SNIPPET_PAGE` and `NO_SNIPPET_LINK` | High |
| Run `link_check` and `quote_in_doc_check` on every source before export and carry the result | Proves the snippet exists in the cited filing; the company page already describes such a check | High |
| Ingest FY27 initial guidance, margin guidance history and each year's revision trail as guidance records | Fills G-01 to G-04, G-13; enables guided-vs-actual margin | High |
| Trailing quarterly series (8 to 12 quarters) | Fills G-06; supports models and trend reads | High |
| Debt, cash, liquidity, maturities, coverage, rating (credit overlay) | Fills G-07, G-08; credit analysts | High |
| Verifier checks: label type vs snippet wording; a promise cite must not be the results filing; "cut against" must contradict a stated read | Would have caught the quarantined label and the mis-bucketed evidence | High |
| Carry the score block into exports (method version, tier and its basis, closed periods and metrics counted). Reconcile the changelog, ledger table and company page, which disagree on Infosys's tier. The ledger and changelog endpoints already exist (`/api/v1/index/ledger`, `/api/v1/index/changelog`) and can feed `Score_History` | Fills G-12 | Medium |
| Emit `accounting_standard` and `scope` per fact (the platform can already record basis, unit and scope per scored row) | Fills G-11 | Medium |
| Carry the companion indexes and revision count, direction and average move | Fills G-14 | Medium |
| Relevance rule for Commentary (replaces the manually assigned signal) | Keeps low-signal quotes out of the default download | Medium |
| Clean OCR/spacing defects at ingestion | Cosmetic | Low |

## 13. Resolved and open items

| # | Item | Status |
|---|---|---|
| 1 | Does Infosys guide EBITDA margin? | Resolved: confirmed by CiteAlpha. Snippet to be replaced with a span naming EBITDA (`LABEL_NOT_IN_SNIPPET`) |
| 2 | Verbatim vs normalised snippets | **Partly resolved.** For sources 2-11 the company page's quotes appear inside the stored quotes, with the same dates and SEC accession numbers (not checked against SEC itself). Still open: 12 and 13 (earnings-call transcript PDFs, short strings), 14 and 16-19 (results filings with template-style strings), 22 and 23 (internal field keys, an analyst-style note). `quote_in_doc_check` will settle it |
| 3 | FY27 guide | Open: per CiteAlpha not yet declared or ingested. The 2026-10-28 transcript snippet stays `review`; the FY27 initial guide is a placeholder |
| 4 | Which security the pack covers | Open: SEC 6-K sources suggest a US-listed security with the same ticker. Facts are company-level, so the key holds today |
| 5 | Shared snippet pages (QA-18) | Open: confirm what a shared CiteAlpha page shows (one snippet, several, or the document) |
| 6 | GCI tier for Infosys | **Open:** company page shows Provisional; changelog says Deep (2026-10-24 and 2026-12-05); its ledger table has no later Infosys rows. Confirm the current tier |
| 7 | Methodology formula | **Open:** the methodology page returned only its summary when fetched, so the formula is not reproduced. Supply it, or confirm exports should link to it only |
