# Production page review — 16 Nov 2026

**Site:** https://citealpha.com  
**Session:** signed-out guest, fresh browser storage, narrow viewport (about 620px wide). Menu, search, dossier tabs, and Compare Grid were exercised.  
**Coverage:** every top-level route returned a response. Interactive product pages were opened in a browser. Marketing, legal, and blog pages were read from the HTML the server sends plus the live page where noted. All 20 blog posts returned HTTP 200 with their own title and H1.

**Published set that day:** 6 Indian companies, all Provisional. Established or Deep, and so rankable: 0. Sensex scored: 2 of 30. API version 0.5.2.

Severity in this note:

- **Defect** — a reader can be misled, a control fails, or a published number is attached to the wrong evidence.
- **Improvement** — the page works and the copy or layout can be tighter.

---

## Fix these first

These show up on more than one page. The page notes below point back here.

1. **A published row often cites the result as if it were the promise.** On several dossiers the guidance quote already contains the reported actual, the guidance link and the actual link are the same PDF, or the promise date is after the result date. The homepage worked example, the dossiers, Filing Search snippets, and the Public Snapshot counts all inherit this.
2. **The sentence under the score names a different metric from the metric that produced the number.** Apollo Hospitals, Cipla, and HDFC Life.
3. **US names sit on the India surfaces.** Screener alerts, the changelog, and the Disclosure Explorer company list include US companies. The Plans page offers twelve markets for sale. The screener itself says scoring covers India only.
4. **A sample transcript is in production search.** Filing Search for Infosys returns `sample_transcript` / “INFY sample concall” ahead of the filings.
5. **A year-over-year change is printed on a Provisional score.** Infosys shows YOY +11.7% on the screener and on the dossier. Axis Bank, with one closed period, correctly shows an em dash.
6. **First visit stacks two overlays.** The screener tour and the analytics banner cover each other and the alerts.

---

## Home — `/`

Opened in the browser. HTTP 200. Title and H1 are clear. Coverage counts do load (about 2 seconds): 2 of 30 Sensex scored, 6 published, 0 rankable, 10 companies held as sample data and marked not for citation, 5,397 other listings browsable.

**Defect.** The Infosys worked example includes FY25 operating margin as MET, 20–22% versus 21.1%. The promise link is dated 28 Jul 2026, after the result date 17 Apr 2025, and the quote is a cover letter (“TO ALL STOCK EXCHANGES… transcripts of the press conference”), not the margin guidance. The points cell is an em dash, and the same row is still counted in “1 met”.

**Defect.** The crawler HTML still says “Loading coverage counts…”. A reader with JavaScript sees the numbers. A crawler that does not run JavaScript does not.

**Improvement.** “5 closed result(s)” and “8 open guidance item(s)”. Dates in the worked example are ISO (`2026-04-23`) while the dossier title uses `23 Apr 2026`.

**Improvement.** The screener card says scores are shown “with change”. A change belongs only on a citeable point-in-time series. See the Infosys YOY chip on `/tracker`.

---

## GCI Screener — `/tracker`

Opened in the browser, including a fresh visit after clearing storage. Defaults to BSE Sensex, scored-only (2 rows), then “All companies (30)” was opened.

| Row | What a guest sees |
|---|---|
| Axis Bank | 90.7, hand-labeled, Provisional, 1 closed, Δ shown as — |
| Infosys | 76.5, hand-labeled, Provisional, 5 closed, **YOY +11.7%** |
| Other Sensex names | “Promise and result not yet both quoted” or “Promise on file; the result is not yet filed.” Unscored rows sort after scored rows. |

**Defect.** Alerts on the India Sensex screener lead with US companies: AbbVie (ABBV), Archer Daniels Midland (ADM), Ameren (AEE), Akamai (AKAM), Align (ALGN), AMD. Adani Ports is the only India name in the first screen of alerts. Each US miss is also badged LARGE CHANGE.

**Defect.** Infosys prints YOY +11.7% beside a Provisional score. A change chip belongs on a citeable point-in-time series. Axis correctly shows —.

**Defect.** On a first visit the guided-tour dialog and the analytics banner occupy the same band. Decline is partly covered. The alerts underneath are US misses, so the first thing a new reader can parse is the wrong market.

**Improvement.** The quality filter offers “Demo” on a public screener. Sample rows are described on the homepage as not for citation. The filter label can say that in the control itself.

**Improvement.** Twelve markets are in the market control. Choosing one shows “GCI scoring covers India only” and an unscored constituent list. That is honest, and it is a long way from the India beachhead a first-time reader came for. A stored index of SPX, left over from an earlier session, briefly painted the India screener as “SPX” with an empty universe before it corrected to BSE Sensex.

**Improvement.** Guest rows carry a watch star. Corpus, citeable, and “filings not yet read” are internal words in the filters. On a narrow screen the quality badge is clipped (the table can scroll; the first screen does not show the tier). The sticky header sits on top of controls, so a tap near the top of the table hits the header instead of the control.

---

## Company dossiers — `/companies/:id`

Opened: Infosys, Apollo Hospitals, and a missing id. The other four published dossiers were read from the public dossier payload the page renders (`/api/public/seo-dossiers` and `/api/v1/companies/{id}/gci`).

Shared behaviour: the live page replaces the prerendered dossier with “Loading dossier…” before the evidence arrives. An unknown id stays on HTTP 200 (see below).

### Infosys — `/companies/infy`

Title is right: GCI 76.5 · Provisional · Data as of 23 Apr 2026. Sentence matches the revenue-growth record: met or beat in 4 of 5 closed years; missed FY24. The score block says the 76.5 is revenue growth in constant currency, five closed results. “Checked against the source documents · 29 Sept 2026.” There is no named reviewer.

**Defect.** FY25 operating margin is shown as MET and the grid itself adds “Promise date is after the result date.” The delivery chips still count that row as the one MET (4 exceeded, 1 met, 1 missed, 8 pending).

**Defect.** The revision trail treats a reported figure as guidance: “EBITDA margin guided at 21.1% for FY25.” 21.1% is the FY25 operating-margin actual.

**Defect.** YOY +11.7% sits next to the Provisional score.

**Improvement.** “5 closed period(s) · 1 metric(s)” and “5 closed result(s)”.

### Apollo Hospitals — `/companies/apollohosp`

**Defect.** The line under 60.4 says “Met or beat Revenue growth % guidance in 1 of 1 closed years.” The metric line under the chips says the 60.4 is ARPOB growth %, one closed result, and that the one closed figure came in above the range. The evidence grid then shows ARPOB FY24 exceeded (11% vs 6–7%) and FY25 missed (5.4% vs 6–7%). The sentence, the score, and the grid describe three different records.

**Defect.** FY25 EBITDA margin is MET with “Promise date is after the result date” (promise 12 Aug 2026, result 30 May 2025). The promise quote in the published payload is OCR debris (“APOLLO HOSPITALS… OSPITALS”, “Jollo e OSPITALS”). FY27 EBITDA is guided at 6–8%, which is not an EBITDA-margin band.

**Defect.** Data as of 30 May 2024, while the grid contains later periods. “Checked against the source documents · 1 Oct 2026.”

**Improvement.** “Score changes appear after 4 reviewed reporting dates (3 so far)” is the right substitute for a change chip. The same rule is not applied to Infosys.

### Axis Bank — `/companies/axisbank`

Score 90.7, Provisional, data as of 28 Apr 2025. One row: FY25 net interest margin, guided 3.8–3.8, actual 3.98, exceeded. The promise and the actual are the same document and the same date, and the quote already states both the “guidance” and the 3.98% result.

**Defect.** A same-day investor line that already includes the result is published as the promise.

### HDFC Life — `/companies/hdfclife`

Score 87.8 from operating RoEV. The public sentence says “Met or beat APE / new business growth % guidance in 5 of 7 closed years; missed FY24, FY25.”

**Defect.** The sentence is about APE. The score is RoEV. FY25 operating RoEV is labeled met at 16.7% against a 17–18% band; 16.7 is below the band, and the quote itself calls it a mild undershoot. FY24 APE appears twice, once met (guided 10–15, actual 11) and once missed (guided 12–15, actual 11). Several promise quotes are a 22 Jul 2026 listing-department cover letter, dated after the result.

### Cipla — `/companies/cipla`

Score 65.5 from EBITDA margin, one period in the score. The public sentence says “Met or beat R&D spend % of revenue guidance in 1 of 1 closed year.”

**Defect.** The sentence is about R&D. The score is EBITDA margin. FY25 EBITDA actual 25.9% against a guided band of 24.5–25.5% is labeled met. A result above the band is an exceed. The same FY25 EBITDA comparison is stored twice, and one of those rows dates the actual to 10 May 2024.

### Adani Ports — `/companies/adani_ports`

Score 58.7. Sentence matches the only closed year: missed FY25 cargo volume, guided 460–480 MMT, reported 450 MMT.

**Defect.** The promise quote, the actual quote, the promise URL, and the actual URL are the same 14 May 2025 investor file, and the quote already contains both the band and the 450 MMT actual.

### Unknown company — `/companies/not-a-company`

**Defect.** HTTP 200. Title stays “Company GCI Dossier — CiteAlpha”. The body resolves to “Company not found” with no H1 and no suggested companies. A crawler treats this as a real page.

---

## Public Snapshot — `/rankings`

Opened in the browser. Six Provisional rows. The page correctly refuses a rank until 20 companies are Established, and it offers CSV and a permalink.

**Defect.** The eyebrow says “citeable only”. Every row is Provisional.

**Improvement.** Sort order is unexplained. Infosys 76.5 is above HDFC Life 87.8 and Axis Bank 90.7. Say that the list is a delivery record in a named order (for example closed-result count), and show that order.

**Improvement.** “As of 2026-11-16” is the day the page was generated. Company last-filing dates are older, and Cipla’s last filing on this table is 10 May 2024 while the dossier payload contains a later FY25 actual. Label the snapshot date and the filing date as two different dates.

---

## Methodology — `/methodology`

Served HTML read. HTTP 200. H1 “How the Guidance Credibility Index is built.” The page states what counts as guidance, that open periods stay pending, and that a company cannot buy a change in its score.

**Improvement.** Tie one worked numeric example on this page to a row whose promise date is before the result date and whose quote does not already contain the actual. The homepage example currently fails that test (Infosys FY25 margin).

---

## Changelog — `/changelog`

Opened in the browser. The ledger renders (the page text is very long). The 16 Nov 2026 methodology entry is honest that newly stored filings are not being read by the model yet and that published hand-labeled levels are unchanged.

**Defect.** The same page then publishes US score moves: Accenture 92.2 → 92.7, and a second 14 Nov 2026 entry that uses internal ids (`us_acn`, `us_adbe`, `us_avy`) with different before/after numbers for overlapping names. A reader of the India index cannot tell which of those numbers is the published level, or why a US name is in this ledger.

**Improvement.** “Listing masters”, “INE ISIN”, and “model reading” in the 16 Nov entry are operator notes. Say which filings were stored and that published India levels did not move.

---

## Answers — `/answers`

Served HTML read. HTTP 200. FAQ is present, including a direct statement that the product does not issue Buy, Hold, or Sell. Canonical and description are in place.

**Improvement.** Keep the coverage answer in step with the live counts (6 published, 2 of 30 Sensex, 0 rankable). A stale sentence here will outlive the homepage counter.

---

## About — `/about`

Served HTML read. HTTP 200. The build story (collect, extract, match, score, cite) is in plain language.

**Improvement.** “A reviewer accepts each figure” is stronger than the dossier stamp, which says “Checked against the source documents” and does not name a reviewer. Use one phrase in both places.

---

## Products and plans — `/products`

Opened in the browser. Pilot, Desk seat, and Enterprise API are described. Prices are on an order form. Payment is stated not to move a score. Guest allowance of eight filing searches is stated.

**Defect.** “Published GCI scores stay open for every market,” and the page then sells the United States, United Kingdom, Japan, Hong Kong, China, the Eurozone, Singapore, Australia, and further markets. The screener tells a guest that those markets are constituent lists and are not scored.

**Improvement.** The page still carries an appendix of older product names (CiteAlpha Score, Cite, Radar, Ledger, Data). The surfaces a buyer can open are GCI Screener, CiteAlpha Analyst, Filing Search, Disclosure Explorer, Analyst Workbench, and the API.

**Improvement.** “This browser keeps the count” and “EM factor JSON” are internal. Pilot copy says “evaluate on Sensex” while 2 of 30 Sensex names are scored. Say that in the plan card.

`/package` and `/about/tiers` return HTTP 200 with the products page and a canonical link to `/products`. A 301 would match the redirect a signed-in browser already performs.

---

## Workflows — `/workflows`

Served HTML read. HTTP 200. Four jobs, each linked to a route that exists. The Coverage Monitor is described as quoting a filing and not publishing a new score.

No separate defect beyond the shared evidence problems on the company pages those jobs open.

---

## Filing Search — `/research`

Opened in the browser. A search for “constant currency” on Infosys ran and the allowance moved from 8 of 8 to 7 of 8.

**Defect.** The first hit is `sample_transcript`, titled “INFY sample concall”, with a CFO line about FY26 guidance. That is sample text in a production search of a published company.

**Defect.** Later hits quote a results line that already contains both the guided band and the actual (“guidance 1%–3% CC; actual 4.2% CC”). Search is repeating the promise/actual collapse from the dossiers.

**Defect.** The focus-company control lists Infosys and Cipla only. Axis Bank, HDFC Life, Apollo Hospitals, and Adani Ports have published scores and are absent.

**Improvement.** The search field has no accessible name (placeholder only). The synonym checkbox is exposed as read-only. Tabs AI Chat, Desk snapshot, and Watchlist are visible and then require an evaluation; the gate is fine, and the tab names can say “evaluation” before the click.

---

## Analyst Workbench — `/desk`

Opened in the browser. Signed-out visitors get a gate: review and labeling need a Pilot or Desk plan, with Log in, Register, and Plans.

**Defect.** There is no H1 on the live gate (the server HTML has one; the client replaces it).

**Improvement.** The sentence “Pilot seats (complimentary, 30–60 days) and Desk seats.” is printed twice. The same block is on Holdings, Financial Ninja, and CiteAlpha Analyst.

---

## CiteAlpha Analyst — `/analyst`

Opened in the browser. H1 is present. The gate describes cited workflows (results prep, earnings-call questions, peer delivery, India event briefs) and points at Log in.

**Improvement.** Duplicate plan sentence, as on the Workbench. “Company ramp” and “DRHPs” need a plain gloss, or they belong in Help.

`/sights/agents` and `/sights/export` return HTTP 200 with this page and a canonical link to `/analyst`.

---

## Holdings — `/holdings`

Opened in the browser. Gate: a book opens on a Desk plan or an approved evaluation. Link back to the screener is present. No live H1.

**Improvement.** “The book” and the duplicate plan sentence. Same gate pattern as the Workbench.

---

## Financial Ninja — `/ninja`

Opened in the browser. Gate matches Holdings. No live H1. Copy says the worksheet figure is the desk’s and is separate from the GCI. That distinction is the right one, and a guest cannot see the worksheet.

`/ninja/indices` and `/ninja/tests` return HTTP 200, `noindex`, title “CiteAlpha”, and an empty H1 in the server HTML. Give them the parent title or fold them into `/ninja`.

---

## Disclosure Explorer — `/sights`

Hub opened in the browser. Six sections, a note that sell-side notes are not redistributed, and a pointer that search now lives in Filing Search. Coherent.

**Improvement.** The retirement note still says “cite-only Ask”, “Desk Agents”, and “Skills”. Those names are not on the pages a guest can open.

### Delivery themes — `/sights/themes`

Opened. Table headers THEME and COUNT, and no rows and no empty-state sentence. Live H1 is “Disclosure Explorer”, not “Delivery themes”.

**Defect.** An empty table with no explanation.

### Street context — `/sights/street`

Opened. Company list of 20 names, default Axis Bank. The list includes Amgen, American Tower, and Cardinal Health. After the control, no street items and no empty-state sentence.

**Defect.** US names in the India explorer, and a selected company with nothing under it.

### Compare Grid — `/sights/grid`

Opened. The only control is “Run grid”. There is no question field. The heading says “The same prompt across covered companies.”

**Defect.** Run grid executed a hidden default, “margin guidance” for Axis Bank, and returned listing-department cover letters (address blocks) as the cited cells, plus the sentence “Axis Bank Ltd. GCI is 90.7.” The citations do not contain a margin figure.

### Field, deep dive, fundamentals — `/sights/field`, `/sights/deep-dive`, `/sights/fundamentals`

Server HTML has the right H1 and a one-line description. Not exercised past that. Treat them as the same family as Themes and Street until each one shows either cited rows or an explicit empty state.

### Settings — `/sights/settings`

HTTP 200, `noindex`, title set, no H1 in the server HTML. Expect a sign-in gate with an H1, matching the Workbench.

Retired paths `/sights/search`, `/sights/ask`, and `/sights/boards` return HTTP 200 with the Filing Search document and a canonical link to `/research`. A 301 (or 410 with `moved_to`) would match the retirement rule. They are currently `index,follow` in the served robots tag even though the canonical points at `/research`.

---

## Pilot request — `/pilot`

Server HTML read. HTTP 200. H1 “Request a CiteAlpha evaluation.” The same form is on the homepage (name, work email, firm, role, team size, notes, a small arithmetic check).

**Improvement.** The homepage form and this page should share one success and error state. This review did not submit a request, so delivery to `sales@citealpha.com` was not confirmed.

---

## Developers — `/developers`

Opened in the browser. Public read list is concrete, and a real Infosys row is shown (FY26 revenue growth, 0–3, actual 3.1, exceeded, promise 17 Apr 2025, result 23 Apr 2026, tier provisional, scorer `gci_scoring_v4`).

**Improvement.** “The sample row loads from the published dossier payload,” “WHEN NULL”, and “The file is on the Enterprise plan” are notes to the builder. Say which file, and that the sample is one published Infosys outcome.

---

## Status — `/status`

Opened in the browser. “API: up (0.5.2).”

**Defect.** “Latest index file: gci_levels_20260929.csv” with a truncated sha256. The file name is 29 Sep 2026. The Public Snapshot on the same day says as of 16 Nov 2026. A buyer cannot tell whether the frozen file is seven weeks behind the page.

**Improvement.** Show the file date in the same style as the snapshot (“Index file dated 29 Sep 2026”) and drop the raw filename from the public sentence.

---

## Help — `/help`

Server HTML read. HTTP 200. Glossary and “where to work” links are present, including the rule that a GCI change appears only when the series can be cited.

**Improvement.** Point the “Demo” glossary entry at the homepage sentence that sample rows are not for citation, and at the screener filter that still says “Demo”.

---

## Trust Center — `/trust`

Server HTML read. HTTP 200. Security and claim-hygiene links, including `llms.txt`. Short, and it does not over-claim a certification.

**Improvement.** Add the live coverage line (6 published, 0 rankable) so a buyer’s checklist matches the screener.

---

## Press — `/press`

Server HTML read. HTTP 200. Boilerplate, definition link, and `sales@citealpha.com`. Usable as a media page.

No defect found in the served copy.

---

## Blog — `/blog` and `/blog/:slug`

Index opened in the browser. Twenty posts, each HTTP 200 with its own H1. Newest post is dated 14 Jul 2026. This review was on 16 Nov 2026.

**Improvement.** The index has been still for four months. Titles and blurbs use HITL, PIT, “category whitespace”, and “local spine”. Several posts describe peer ranks, sector averages, and delta alerts as the product. The live snapshot has no rank, and the only delta on the screener is the Infosys YOY chip called out above. Bring the posts in line with what a guest can open, or mark them as design notes.

Individual posts were not read paragraph by paragraph. Titles, descriptions, and H1s are unique and the pages return 200.

---

## Login — `/login`

Opened in the browser. Email, password, forgot-password link, SSO, terms checkbox (Terms v2026-09-29), arithmetic check, continue-as-guest, and a register link. H1 “Log in”.

**Defect.** The intro says “Guest access covers the GCI Screener, Analyst Workbench and Filing Search.” The Workbench gate on `/desk` refuses a guest. Filing Search is eight searches, not the full product.

**Improvement.** A terms checkbox and an arithmetic question on a returning login add friction that belongs on register. “Continue as guest” from the login page needs a destination (the screener), or it reads as a second copy of the page the reader just left.

---

## Register, forgot password, reset, verify, accept invite

`/register`, `/forgot-password`, `/reset-password`, `/verify-email`, `/accept-invite`. Each is HTTP 200, `noindex`, with a title and no H1 in the server HTML. The live login page does grow an H1, so these likely do too after JavaScript. Reset, verify, and accept-invite were not submitted (they need a token).

**Improvement.** Give each a visible H1 in the first HTML, and a sentence for the no-token case (“This reset link is missing or has expired”) so a bare `/reset-password` is understandable.

---

## Account — `/account`

Opened in the browser while signed out. Preferences render: language, market, Sensex index, density, watchlist (empty state is clear), analytics choice.

**Defect.** “Show experimental price series” is on by default. A price series is not an input to GCI, and a guest should not land with it enabled.

**Improvement.** The live H1 is “Preferences” while the title is “Account”. The register link is the lowercase word “register”. “Funnel analytics (GA4 / Plausible)” can say “optional analytics”, which is what the banner already says.

---

## Organisation settings and billing — `/org/settings`, `/billing`

HTTP 200, `noindex`, titles set, no H1 in the server HTML. Not signed in, so the signed-in forms were not exercised. Expect the same gate pattern as Account: an H1 and a link to log in.

---

## Admin — `/admin`

Opened in the browser. H1 “Platform admin portal.” A guest is told to sign in and that a platform role is assigned by a super admin. Organisation admin does not unlock the portal. Appropriate for a noindex operator page.

**Improvement.** “Back to Desk” sends a guest to another gate. Send them to the screener or to login.

---

## Terms — `/terms`

Opened in the browser. Version 2026-09-29, effective 2026-09-29, thirteen sections, entity and contact present, advice disclaimer present.

**Improvement.** Section 2 still defines the product with the older names Score, Cite, Radar, Ledger, and Data. Section 4 says `org_id` and “labeling queue”. Use the names on the Plans page.

---

## Privacy — `/privacy`

Opened in the browser. Version 2026-09-29. Controller, DPDP mention, what is collected, processors, cookies.

**Improvement.** “This deployment”, “when SMTP is configured”, and “when that feature is keyed” are operator conditions. State the processors that are actually on (AWS, and analytics if the visitor accepts).

---

## Not found — `/404` and an unknown path

`/404` is HTTP 200 with H1 “Page not found” and links to the screener, home, about, blog, help, FAQ, and evaluation.  
`/this-page-does-not-exist` is a real HTTP 404 with the same body. That split is correct.

**Defect.** `/companies/not-a-company` does not use this page. It is HTTP 200 with a generic dossier title. See the dossier section.

---

## Menu, footer, and shared chrome

The menu opens from the header and contains GCI Screener, Research, Workspace, Pricing, Learn, market, language, and account. Footer columns match. Skip-to-content is present. LinkedIn is linked.

**Improvement.** The menu says “Pricing”. The footer says “Plans and pricing”. Pick one. The market control in the menu lists twelve countries on every page, including Terms and the changelog. On a narrow screen the sticky header covers the first row of controls (observed on the screener).

---

## What held up

- Unknown top-level paths are a real HTTP 404.
- The snapshot refuses a rank while zero companies are Established, and it says so.
- Unscored Sensex rows explain why they have no number.
- Workbench, Analyst, Holdings, Ninja, and Admin refuse a guest with a path to log in or request an evaluation.
- The Infosys revenue-growth rows on the homepage (FY22–FY26 constant-currency growth) cite SEC exhibits with promise dates before result dates. That block is the standard the margin row on the same page does not meet.
- Disclaimer language on the pages opened does not issue Buy, Hold, or Sell.
