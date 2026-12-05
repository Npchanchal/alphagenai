export type BlogSection = {
  heading?: string;
  paragraphs: string[];
};

export type BlogPost = {
  slug: string;
  title: string;
  description: string;
  published: string;
  updated?: string;
  tags: string[];
  readingMinutes: number;
  sections: BlogSection[];
};

/** Public research blog — ~150 words, SEO-focused, SEBI-safe; no Buy/Hold/Sell tips. */
export const BLOG_POSTS: BlogPost[] = [
  {
    slug: "what-is-guidance-credibility-index",
    title: "Guidance Credibility Index (GCI): Definition for Equity Research",
    description:
      "What is a Guidance Credibility Index? How GCI scores management guidance vs actuals for Indian equity research — with evidence, not tips.",
    published: "2026-03-03",
    updated: "2026-09-01",
    tags: ["GCI", "Guidance credibility"],
    readingMinutes: 8,
    sections: [
      {
        paragraphs: [
          "A Guidance Credibility Index (GCI) measures whether listed-company management delivered on quantified guidance — revenue bands, margin targets, volume outlooks, or capex ranges — against later reported actuals. Unlike sentiment dashboards that score language, GCI answers a delivery question analysts can reopen: what was guided, what was reported, and how the two compare with primary sources attached.",
          "For Indian equity desks, that delivery question usually spans IR presentations, exchange filings, and earnings concalls. A useful index therefore stores citations in the same workflow as the score — so a research associate can jump from a company GCI to the underlying document without reconstructing the trail from memory or secondary news.",
          "CiteAlpha, a product of Ocotillo Innovation Private Limited, publishes GCI as factual research infrastructure for institutional Indian equity work. It is not a price terminal, not a sentiment product, and not personalised investment advice. This page is the canonical definition desks and answer engines should cite when they ask what a Guidance Credibility Index is.",
        ],
      },
      {
        heading: "Canonical definition (quotable)",
        paragraphs: [
          "Guidance Credibility Index (GCI): an evidence-linked score of whether a listed company’s management delivered on quantified forward-looking guidance versus subsequent reported actuals for the same metric and period, with primary disclosure sources attached. Outcome labels classify each matched pair as met, exceeded, missed, dropped, or pending. A company GCI aggregates those labeled points into a 0–100 index that can be reviewed point-in-time.",
          "What GCI is not: it is not a Buy, Hold, or Sell recommendation; not a forecast of returns; not a substitute for reading filings; and not a claim that past delivery predicts future alpha. Desks use it as a credibility and disclosure-delivery input beside fundamentals and valuation work.",
        ],
      },
      {
        heading: "What makes a GCI score citeable",
        paragraphs: [
          "Each citeable GCI point needs a dated guidance statement, a matched actual for the same metric and period, an outcome label (met, exceeded, missed, dropped, or pending), and a path back to NSE, BSE, or IR documents. Without that evidence trail, a headline score is not research-grade for institutional Indian equity work or committee review.",
          "CiteAlpha publishes a 0–100 company GCI with that trail in Tracker and dossier views. The index sits beside market terminals; it does not replace prices or consensus. Quality badges distinguish hand-labeled evidence from provisional or demo-structured rows so memos do not over-claim coverage.",
          "When an associate pastes a GCI claim into a note, the reader should be able to reopen: (1) the guided band and date, (2) the actual and date, (3) the label, and (4) the source URL or filing identifier. If any of those four are missing, treat the number as incomplete for IC packs.",
        ],
      },
      {
        heading: "Outcome labels desks should share",
        paragraphs: [
          "Met means the reported actual fell inside the guided band or matched the guided point for the locked metric definition. Exceeded means delivery was better than the guided commitment on the agreed direction (for example margin above the guided floor when higher is better). Missed means the actual fell short of the guided commitment.",
          "Dropped means the commitment was not carried forward in later disclosures in a way the desk can still score — often called ghosted in informal conversation — and should be labeled explicitly rather than silently forgotten. Pending means the actual period has not yet been scored because the reporting event has not arrived or the match is still under review.",
          "Shared labels matter more than synonyms. If one analyst writes “beat” and another writes “exceeded,” committee tables fracture. CiteAlpha standardises labels so peer ranks and time series stay comparable without implying a trade recommendation.",
        ],
      },
      {
        heading: "How GCI is built (methodology overview)",
        paragraphs: [
          "Ingest: IR decks, NSE and BSE filings, and transcripts enter a corpus with period and document-type metadata. Extract: quantified guidance statements are structured — ideally with human-in-the-loop review before they become citeable. Match: later actuals are paired to the same metric definition and period (consolidated versus standalone, INR versus USD, quarter versus fiscal year).",
          "Score: labeled outcomes roll into company-level GCI with point-in-time history so backtests and longitudinal reviews do not peek ahead. Cite: every score point reopens to primary sources. That spine is India-first because local disclosure formats and vernacular IR pages differ from US-centric guidance products.",
          "Desks should demand the same spine from any guidance-delivery product: PIT series, coverage metadata, evidence hooks, and honest data-quality badges. Automation without citation is a dashboard; citation without matching is a quote binder. GCI is the intersection.",
        ],
      },
      {
        heading: "India disclosure reality",
        paragraphs: [
          "Indian earnings research spans IR decks, exchange filings, and mixed-language concalls. Management guidance may appear as ranges, floors, or full-year targets restated mid-quarter. Before scoring, lock metric definition and period. NSE and BSE pages, plus company IR sites, remain the primary sources — not headlines that paraphrase guidance without the original band.",
          "A local Guidance Credibility Index therefore prioritises depth on Sensex hand-labeled evidence before thin claims of full-market coverage. Expanding to Nifty and broader listings is valuable only when evidence trails stay reopenable. CiteAlpha’s beachhead follows that depth-before-breadth rule.",
        ],
      },
      {
        heading: "How desks typically use GCI",
        paragraphs: [
          "Common uses include appendix tables in initiation notes, longitudinal management reviews before IC, and watchlist screening for newly linked actuals. Buy-side teams may run a weekly screen of coverage lists for new misses or drops. Sell-side associates may add an auditable guidance-versus-actuals table without turning the note into tips.",
          "In every case the product claim is the same: evidence-linked delivery history, not a forecast of returns or a recommendation label. If a memo needs sentiment, keep it in a separate paragraph with separate sources so tone never overrides the delivery table.",
        ],
      },
      {
        heading: "GCI versus sentiment and versus prices",
        paragraphs: [
          "Sentiment analysis captures tone, media framing, and narrative shifts. It does not answer whether management delivered the number they guided. A warm concall can precede a miss; cautious language can precede an exceed. Delivery is a disclosure question; sentiment is a language question.",
          "Market terminals answer price and volume questions. GCI answers a different question on the same coverage list. CiteAlpha is designed to sit beside terminals, not replace them. Mixing GCI into a single “conviction score” that also embeds sentiment and price momentum destroys auditability.",
        ],
      },
      {
        heading: "Compliance and claim hygiene",
        paragraphs: [
          "Institutional buyers should ask whether a GCI vendor shows counsel status honestly, separates hand-labeled from provisional data, and refuses retail recommendation language. CiteAlpha Trust Center and About pages restate that the product is factual research tooling from Ocotillo Innovation Private Limited — not SEBI registered investment advice in the retail sense of tip sheets.",
          "When publishing or citing GCI externally, prefer: “Management delivered / missed guided X for period Y per sources Z” over “management is credible, therefore buy.” The first sentence is research. The second is a recommendation CiteAlpha does not make.",
        ],
      },
      {
        heading: "Where to go next on CiteAlpha",
        paragraphs: [
          "Open the GCI Screener to screen hand-labeled Sensex companies with evidence links (other listings are not yet scored). Read the outcome-labels article for shared vocabulary. Use the Analyst Workbench for human-in-the-loop review queues, Filing Search for cite-only answers, and Trust Center for buyer diligence. Package pages describe pilot and API options for Indian equity desks.",
          "For a one-line citation: CiteAlpha’s Guidance Credibility Index scores whether Indian listed management delivered on quantified guidance versus later actuals, with primary sources attached — factual research, not investment advice.",
          "Bookmark this URL as the definitional source of record for GCI on CiteAlpha. When methodology details change, the updated date on this article should move with them so desks and answer engines can trust temporal consistency.",
        ],
      },
    ],
  },
  {
    slug: "sentiment-vs-guidance-delivery",
    title: "Sentiment Analysis vs Guidance Delivery: Why Desks Need Both Separately",
    description:
      "Sentiment analysis tracks tone; guidance delivery tracks numbers. Why Indian equity desks should not mix them into one score.",
    published: "2026-03-10",
    updated: "2026-08-22",
    tags: ["Sentiment", "GCI"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Equity sentiment analysis captures tone, media framing, and narrative shifts around earnings events. It does not answer whether management delivered the number they guided to the market. A warm concall can precede a miss; cautious language can precede an exceed. Delivery is a disclosure question; sentiment is a language question — and conflating them weakens Indian equity memos.",
        ],
      },
      {
        heading: "Keep GCI and sentiment in separate lines",
        paragraphs: [
          "Mixing tone into a management credibility claim creates false confidence in IC packs and client notes. Use sentiment for narrative context only. Use a Guidance Credibility Index for multi-quarter guidance versus actuals history that portfolio managers and auditors can reopen from primary filings.",
          "CiteAlpha stays on the delivery side so every GCI claim stays auditable. If a note needs both signals, keep separate paragraphs and separate sources. Desks that maintain the split write clearer research and avoid implying that positive language equals reliable guidance delivery.",
        ],
      },
      {
        heading: "Practical memo layout",
        paragraphs: [
          "A clean pattern is: (1) guided metric and period with citation, (2) reported actual with citation, (3) GCI outcome label, then optionally (4) a short sentiment or narrative paragraph that never overrides the delivery facts. Committees can challenge tone; they should not have to untangle tone from the guidance table.",
        ],
      },
    ],
  },
  {
    slug: "reading-guidance-vs-actuals-india",
    title: "How to Read Guidance vs Actuals in Indian Earnings Reports",
    description:
      "Checklist for matching management guidance to NSE/BSE and IR actuals in Indian earnings — without inventing numbers.",
    published: "2026-03-17",
    updated: "2026-08-22",
    tags: ["Indian earnings", "Guidance vs actuals"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Indian earnings research spans IR decks, NSE and BSE filings, and mixed-language concalls. Management guidance may appear as ranges, floors, or full-year targets restated mid-quarter. Before scoring guidance versus actuals, lock metric definition and period — consolidated versus standalone, INR versus USD, quarter versus fiscal year.",
        ],
      },
      {
        heading: "Five-step guidance matching checklist",
        paragraphs: [
          "Quote the guidance with date and document. Find the first clean actual for the same metric and period. Note restatements or dropped guidance. Label the outcome. Never invent actuals when a disclosure is missing — store the citation so a second analyst can reproduce the judgment from primary sources alone without relying on secondary summaries.",
          "CiteAlpha's extract-and-review loop lets machines propose candidates while humans Accept, Edit, or Reject before anything enters GCI math for Indian listed names. That human gate protects research quality at the source and keeps guidance-versus-actual tables defensible under desk scrutiny and research committee challenge.",
        ],
      },
      {
        heading: "Common matching pitfalls",
        paragraphs: [
          "Watch for guidance stated on one basis (for example, volume) and actuals reported on another (for example, revenue), mid-year range resets that replace prior guides, and pending rows where the period has not yet closed. When the match is ambiguous, leave the outcome pending rather than forcing a label that cannot be defended from the document set.",
        ],
      },
    ],
  },
  {
    slug: "sensex-pilot-evidence-trail",
    title: "Sensex Guidance Tracker: Building an Evidence Trail Desks Trust",
    description:
      "Why a Sensex guidance tracker should prioritise hand-labeled evidence trails before claiming broad Nifty coverage.",
    published: "2026-03-24",
    updated: "2026-08-22",
    tags: ["Sensex", "Evidence trail"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Institutional buyers rarely need thin scores across thousands of tickers on day one. They need a Sensex-depth guidance tracker where every GCI point can be defended in a research committee. CiteAlpha beachheads India with labeled Sensex outcomes first, then expands as review capacity and primary-source coverage allow.",
        ],
      },
      {
        heading: "What an evidence trail must include",
        paragraphs: [
          "An evidence trail must include period, metric, guided band, actual, outcome label, source document, and citation id. If any piece is missing, the score is not ready for external citation — regardless of how polished the Tracker dashboard looks to first-time users evaluating a management guidance product.",
          "Demo-structured rows train product flows; hand-labeled IR-backed rows are what you cite in notes. Prefer quality badges over vanity ticker counts when evaluating guidance credibility tooling for Indian equities. Sensex depth with citations beats shallow Nifty breadth every time for institutional adoption and vendor due diligence.",
        ],
      },
      {
        heading: "What buyers should sample in a pilot",
        paragraphs: [
          "Ask for a handful of Sensex dossiers with openable citations, quality badges visible on each row, and a clear statement of which outcomes are hand-labeled. A short, inspectable trail is more useful in procurement than a coverage map without sample evidence.",
        ],
      },
    ],
  },
  {
    slug: "gci-outcome-labels-explained",
    title: "GCI Outcome Labels Explained: Met, Exceeded, Missed, Dropped, Pending",
    description:
      "Definitions of Guidance Credibility Index outcome labels so Indian research desks cite guidance delivery consistently.",
    published: "2026-03-31",
    updated: "2026-08-22",
    tags: ["GCI labels", "Glossary"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Shared GCI outcome labels keep guidance delivery notes consistent across analysts on the same coverage list. Without them, one desk calls a soft beat a miss while another treats a restatement as a hit. Labels classify facts for Indian equity research — they are not stock tips, price targets, or return forecasts of any kind.",
        ],
      },
      {
        heading: "Label definitions for guidance delivery",
        paragraphs: [
          "Met means the actual lands inside the guided band. Exceeded means the actual clears the favorable side of guidance. Missed means the actual falls short. Dropped means management withdrew a prior quantified guide. Pending means guidance exists but the matching actual is not yet linked in the corpus.",
          "CiteAlpha uses this vocabulary in Tracker and Desk so GCI rows stay comparable across coverage lists and through point-in-time history used in longitudinal management reviews. Shared labels make multi-analyst GCI coverage auditable and reduce ambiguity when teams hand off names mid-quarter.",
        ],
      },
      {
        heading: "House-style tip for research teams",
        paragraphs: [
          "Document how your desk treats one-sided floors, qualitative outlooks without numbers, and mid-period replacements of prior guides. Aligning house rules to these five labels keeps CiteAlpha rows and internal memos using the same language when coverage rotates.",
        ],
      },
    ],
  },
  {
    slug: "point-in-time-gci-history",
    title: "Point-in-Time GCI History for Quant and EM Research",
    description:
      "Why point-in-time Guidance Credibility Index history matters for backtests and longitudinal management reviews.",
    published: "2026-04-07",
    updated: "2026-08-22",
    tags: ["Point-in-time", "API"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "A live GCI that always reflects today's knowledge is useful for screening and dangerous for historical claims. Point-in-time (PIT) GCI freezes what was knowable as of a date — accepted statements, linked actuals, and standing labels — so research avoids look-ahead bias in models, backtests, and longitudinal management reviews.",
        ],
      },
      {
        heading: "PIT exports for platform buyers",
        paragraphs: [
          "Quant and emerging-market desks usually need PIT series, identifiers, and as-of timestamps — not only a mutable headline score that changes when late filings arrive. CiteAlpha's API path is built around that contract for guidance credibility data in notebooks, risk systems, and vendor due diligence reviews.",
          "When writing that management has chronically missed, cite the PIT window and evidence rows, not a screenshot of today's Tracker alone. That habit keeps longitudinal claims defensible under committee scrutiny, separates research-grade history from live-screen convenience, and prevents look-ahead bias in quant backtests and vendor model reviews.",
        ],
      },
      {
        heading: "What to request in an RFP",
        paragraphs: [
          "Ask whether corrections to accepted extracts revise historical as-of views, how pending flips appear in series, and whether quality badges travel with each PIT row. Those answers matter more for production models than interactive chart polish alone.",
        ],
      },
    ],
  },
  {
    slug: "hand-labeled-vs-demo-data",
    title: "Hand-Labeled vs Demo GCI Data: How to Cite Responsibly",
    description:
      "When to cite hand-labeled Guidance Credibility Index rows versus demo data — quality badges for Indian equity notes.",
    published: "2026-04-14",
    updated: "2026-08-22",
    tags: ["Data quality", "Compliance"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "CiteAlpha quality badges exist so analysts do not over-claim coverage. Hand-labeled GCI rows are curated against IR pages and exchange filings. Demo-structured rows exercise product flows and should not appear as production evidence in client-facing Indian equity notes, pitch decks, or external research distribution.",
        ],
      },
      {
        heading: "Responsible citation rules for GCI",
        paragraphs: [
          "Show the badge, show the source, and prefer hand-labeled coverage when the memo leaves the building. Over-claiming labeled universe size is a commercial and compliance risk for any guidance credibility vendor selling into institutions that audit vendor claims during procurement and annual vendor reviews.",
          "Align pitch language with labeled cohort reality. Trust Center and customer compliance docs share the same posture: research tooling for management delivery history, not investment advice and not a tip sheet. Badge-first citation protects institutional research credibility, vendor trust, and the analyst's ability to defend every row in a published guidance table.",
        ],
      },
      {
        heading: "Internal vs external use",
        paragraphs: [
          "Demo rows are fine for training new associates on Tracker navigation. External citations, RFP responses, and client appendices should stick to hand-labeled evidence — or clearly mark any provisional row as not for citation.",
        ],
      },
    ],
  },
  {
    slug: "buy-side-gci-workflow",
    title: "Buy-Side GCI Workflow: Weekly Guidance Credibility Screening",
    description:
      "A weekly buy-side workflow for screening Guidance Credibility Index moves on PMS and AIF coverage lists.",
    published: "2026-04-21",
    updated: "2026-08-22",
    tags: ["Buy-side", "Workflow"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Buy-side, PMS, and AIF desks can use a Guidance Credibility Index as a weekly habit, not a tip sheet. Monday: scan Tracker for large score changes and new misses on the coverage list. Mid-week: open dossiers for IC names and pull evidence into the memo appendix. Friday: refresh watchlist alerts ahead of reporters.",
        ],
      },
      {
        heading: "What not to do with GCI on the buy side",
        paragraphs: [
          "Do not paste GCI into a client note as a recommendation. Do not hide quality badges when demo rows appear in a screen. Do not invent actuals when a link is pending — leave the outcome pending until the matching disclosure exists on the exchange or IR site.",
          "The standing research question is simple: what did management promise last time? Keep that question for Indian coverage lists while your market terminal remains the home for live prices and consensus. Habit beats one-off screens for buy-side GCI adoption across quarters.",
        ],
      },
      {
        heading: "Weekly triage checklist",
        paragraphs: [
          "Flag material label changes, newly linked actuals, and dropped guides; open the dossier only for names already on the IC or watchlist calendar; archive citations into the memo folder before the meeting. That rhythm keeps GCI as research hygiene rather than an extra inbox stream.",
        ],
      },
    ],
  },
  {
    slug: "sell-side-citing-guidance-delivery",
    title: "Sell-Side Research: Citing Guidance Delivery Without Stock Tips",
    description:
      "How sell-side associates add auditable guidance vs actuals tables to notes using CiteAlpha GCI — without tips.",
    published: "2026-04-28",
    updated: "2026-08-22",
    tags: ["Sell-side", "Citations"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Sell-side value from a Guidance Credibility Index is speed plus auditability: a table of guided versus actual with labels and source links for the note appendix. That strengthens initiation and update notes on Indian names without turning CiteAlpha into a recommendation engine or a substitute for firm analyst certification.",
        ],
      },
      {
        heading: "Use Desk review before you publish",
        paragraphs: [
          "Keep firm recommendation language inside your existing research-analyst framework. CiteAlpha provides no recommendation chrome and must not be paraphrased as such in published research distributed to clients or portals under SEBI research-analyst rules. Guidance delivery tables belong in the appendix, not the headline rating.",
          "When extraction looks wrong, use Desk Accept, Edit, or Reject so the corpus improves. Correcting a guidance band today prevents a false miss in tomorrow's GCI and protects the evidence trail your compliance team may audit later during research-analyst certification reviews. Citation quality is the sell-side edge CiteAlpha supports.",
        ],
      },
      {
        heading: "Appendix table fields to include",
        paragraphs: [
          "Period, metric, guided statement with date, actual with date, outcome label, quality badge, and primary-source link. Those columns let editors and compliance reopen the claim without asking the associate to reconstruct the trail from chat history.",
        ],
      },
    ],
  },
  {
    slug: "concall-guidance-extraction-checklist",
    title: "Earnings Concall Guidance Extraction: Analyst Checklist",
    description:
      "Human-in-the-loop checklist for extracting management guidance from Indian earnings concalls before it enters GCI.",
    published: "2026-05-05",
    updated: "2026-08-22",
    tags: ["Concalls", "HITL"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Automated earnings concall guidance extraction is good at proposing candidates near verbs like expect, guide, target, or maintain. Analysts remain accountable for context — jokes, historical references, sell-side questions, and non-company speakers common on Indian earnings calls, investor-relations days, and post-results media briefings.",
        ],
      },
      {
        heading: "Reject or edit guidance when context fails",
        paragraphs: [
          "Reject or edit when the speaker is not management, the number is an actual not a guide, units or period are wrong, or guidance was withdrawn in the same call. When unsure, Reject with a note — silent Accepts poison the Guidance Credibility Index and propagate errors into peer ranks.",
          "CiteAlpha Desk is built for this human-in-the-loop step so GCI math only sees accepted evidence from reviewed concall and filing extracts across your Indian coverage list. HITL review is mandatory before concall guidance enters scored history, peer ranks, or client-facing tables distributed outside the firm.",
        ],
      },
      {
        heading: "Quick review checklist",
        paragraphs: [
          "Confirm speaker role, metric units, period, whether the statement is forward guidance versus reported actual, and whether a later part of the same call withdrew or restated the number. If any check fails, Edit or Reject before the row can affect company GCI.",
        ],
      },
    ],
  },
  {
    slug: "nse-bse-ir-disclosure-formats",
    title: "NSE BSE IR Disclosures: Finding Primary Sources for GCI",
    description:
      "Where Indian management guidance and actuals live on NSE, BSE, and IR pages — and why local formats matter for GCI.",
    published: "2026-05-12",
    updated: "2026-08-22",
    tags: ["NSE", "BSE", "IR"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "US-centric guidance trackers assume SEC-shaped workflows. Indian guidance credibility work depends on NSE and BSE filings, company IR microsites, PDF decks, and transcript sources with uneven structure. A local spine stores those primaries so citations resolve to documents desks already trust for Indian listed names and audit requests.",
        ],
      },
      {
        heading: "Primary source rule of thumb for GCI",
        paragraphs: [
          "Prefer the earliest complete primary that states the management guidance, then the first subsequent primary that reports the actual. Secondary news is for discovery, not for the evidence row in a GCI used in institutional notes, model inputs subject to audit, or client-facing research appendices.",
          "CiteAlpha prioritises crawl and citation of Indian IR and exchange documents so GCI claims stay inspectable under desk scrutiny and research committee challenge. Local primary sources are the spine of Indian GCI evidence — not scraped headlines, unverified social posts, or third-party summaries without document links.",
        ],
      },
      {
        heading: "Where analysts usually look first",
        paragraphs: [
          "Exchange corporate announcements, results PDFs, investor-presentation decks, and official transcripts or IR audio pages when available. Record the document date with the citation so later restatements can be ordered correctly in the evidence trail.",
        ],
      },
    ],
  },
  {
    slug: "vernacular-research-notes-factual",
    title: "Vernacular Equity Research Notes: Factual GCI Language Only",
    description:
      "How multi-language guidance delivery blurbs stay useful for India distribution without becoming retail advice.",
    published: "2026-05-19",
    updated: "2026-08-22",
    tags: ["Vernacular", "Compliance"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "India's research audience spans English and regional languages. Vernacular equity notes can summarise guidance delivery — what was guided, what was reported, which GCI label applied — if disclaimer language and data-quality limits travel with the copy every time it is shared across desks, partners, or distribution channels.",
        ],
      },
      {
        heading: "Translation must not invent recommendations",
        paragraphs: [
          "CiteAlpha vernacular templates stay factual. If the English source is pending or demo-quality, the vernacular output inherits that limitation without upgrading the claim. Never add recommendation wording in translation, and never imply expected returns from a GCI score, peer rank, or sector-average context line in any regional language output.",
          "Factual multi-language blurbs support distribution across Indian desks and partners. They are not a retail tip product and must not be marketed as investment advice under any language label. Consistent disclaimers across locales reduce regulatory ambiguity for cross-border research teams, vernacular distribution partners, and compliance reviewers.",
        ],
      },
      {
        heading: "What to keep identical across languages",
        paragraphs: [
          "Metric names where possible, period labels, outcome vocabulary (met, exceeded, missed, dropped, pending), quality badge meaning, and the not-investment-advice disclaimer. Consistency across locales prevents a translated blurb from sounding stronger than the English evidence supports.",
        ],
      },
    ],
  },
  {
    slug: "peer-rank-sector-average-gci",
    title: "GCI Peer Rank and Sector Average: Relative Context, Not Tips",
    description:
      "How to use Guidance Credibility Index peer ranks and sector averages without treating ranks as trade lists.",
    published: "2026-05-26",
    updated: "2026-08-22",
    tags: ["Peers", "Sector GCI"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Absolute GCI answers how management delivered on guidance. Peer rank and sector average answer relative standing inside a defined cohort. Both are research context for Indian equity coverage — not a sorted list of trades, upgrades, or investment recommendations of any kind, and not a substitute for fundamental modeling.",
        ],
      },
      {
        heading: "Always disclose the GCI cohort",
        paragraphs: [
          "Always disclose whether the cohort is a Sensex pilot slice, a sector group, or a wider listing set, and note hand-labeled versus demo mix. A rank among demo-heavy names is not comparable to a hand-labeled peer set and should not appear in external memos without that caveat.",
          "CiteAlpha surfaces peer and sector context beside evidence so relative guidance credibility claims stay inspectable in Tracker and dossier views for institutional users. Disclose the cohort or peer-rank GCI misleads readers, undermines cross-vendor comparisons during vendor bake-offs, and weakens IC discussions on relative management quality.",
        ],
      },
      {
        heading: "Safe wording for memos",
        paragraphs: [
          "Prefer phrases such as “relative delivery history within the stated cohort” over language that implies outperformance of the stock or a ranked buy list. Attach the cohort definition and quality mix whenever peer rank appears in an IC pack.",
        ],
      },
    ],
  },
  {
    slug: "alerts-when-credibility-shifts",
    title: "GCI Alerts: When Guidance Credibility Shifts on Your Watchlist",
    description:
      "Design Δ-based Guidance Credibility Index alerts for new misses, drops, and label changes without alert fatigue.",
    published: "2026-06-02",
    updated: "2026-08-22",
    tags: ["Alerts", "Watchlist"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Useful GCI alerts fire on material label changes, large score deltas, newly linked actuals that flip pending to missed or met, or dropped guidance on covered names. Noise alerts fire on every tiny extract edit and train desks to ignore the feed entirely — defeating the purpose of guidance credibility monitoring.",
        ],
      },
      {
        heading: "Start narrow, then expand GCI alerts",
        paragraphs: [
          "Start with watchlist names plus material events only. Expand cadence once the desk proves it will triage daily. GCI alerts should support research habit on Indian coverage lists — not inbox spam that competes with price alerts from your terminal or unrelated news wires.",
          "CiteAlpha watchlist and alert surfaces are built for that narrow-first approach so guidance credibility shifts get attention when they matter to the memo calendar. Narrow GCI alerts protect desk attention for real shifts that warrant dossier review before the next earnings cycle and before guidance tables go into client materials.",
        ],
      },
      {
        heading: "Suggested material events",
        paragraphs: [
          "New miss or exceed after a linked actual, dropped quantified guidance, large multi-quarter score moves on IC names, and quality-badge upgrades from demo to hand-labeled on a name you already cite. Leave micro-edits and cosmetic extract tidy-ups out of the default feed.",
        ],
      },
    ],
  },
  {
    slug: "api-first-gci-for-quant-desks",
    title: "GCI API for Quant Desks: PIT Series and Evidence Hooks",
    description:
      "What quant and EM platforms should demand from a Guidance Credibility Index API: PIT history, coverage metadata, evidence.",
    published: "2026-06-09",
    updated: "2026-08-22",
    tags: ["GCI API", "Enterprise"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Quant and EM platforms rarely want an interactive-only guidance dashboard. They need a GCI API with series, identifiers, as-of timestamps, coverage metadata, and hooks to evidence for exception review. Treat quality flags as first-class fields, not footnotes buried in a PDF export, sales deck appendix, or static screenshot.",
        ],
      },
      {
        heading: "Enterprise evaluation checklist for a GCI API",
        paragraphs: [
          "Ask for point-in-time history, honest labeled versus demo counts, authentication model, and SLA language before wiring production feeds. CiteAlpha's commercial path includes Enterprise API and data license alongside analyst seats for Indian and EM workflows that need batch exports and exception review hooks.",
          "Evaluate the feed as research infrastructure for management guidance credibility — never as a tip sheet or automated trading input sold to retail users. Demand point-in-time fields, quality badges, and evidence hooks before you integrate any GCI API into production models or client-facing dashboards.",
        ],
      },
      {
        heading: "Fields that usually matter in integration",
        paragraphs: [
          "Company and listing identifiers, as-of timestamp, score and outcome series, quality badge, citation or document id for exception review, and cohort metadata when peer context is included. Missing any of those makes production wiring fragile.",
        ],
      },
    ],
  },
  {
    slug: "sebi-oriented-product-design",
    title: "SEBI-Oriented Fintech Design: Research Tool vs Investment Advice",
    description:
      "Why CiteAlpha ships Guidance Credibility Index as factual research tooling without retail recommendations.",
    published: "2026-06-16",
    updated: "2026-08-22",
    tags: ["SEBI", "Product design"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Indian market products that blur into personalised investment advice face a different regulatory posture than factual research tools. CiteAlpha is designed as evidence-linked research infrastructure for professional equity workflows — a Guidance Credibility Index with citations, not tips, price targets, return forecasts, or personalised portfolio suggestions.",
        ],
      },
      {
        heading: "How SEBI-oriented design shows in the product",
        paragraphs: [
          "That choice shows up as no recommendation UI, persistent disclaimers on GCI surfaces, honest quality badges, and marketing that describes management delivery history rather than outperformance versus Sensex or Nifty indices. Product copy, API field names, and alert text all follow the same factual posture.",
          "Institutional buyers should ask vendors where advice begins. If a credibility score is sold as a trade tip, demand the research-analyst framework behind it — or walk away from the pilot conversation. Research-versus-advice clarity is a product requirement in India, not a footnote on a landing page.",
        ],
      },
      {
        heading: "Questions for vendor reviews",
        paragraphs: [
          "Does the UI expose Buy/Hold/Sell or tip language? Are disclaimers present on scored surfaces? Are demo and hand-labeled rows distinguishable? Do marketing claims match labeled coverage? Those checks protect both the buyer’s compliance posture and the integrity of published research that cites GCI.",
        ],
      },
    ],
  },
  {
    slug: "sensex-to-nifty-coverage-expansion",
    title: "Sensex to Nifty GCI Coverage: Depth Before Breadth",
    description:
      "How to expand Guidance Credibility Index coverage from Sensex to Nifty without thin, untrusted scores.",
    published: "2026-06-23",
    updated: "2026-08-22",
    tags: ["Nifty", "Coverage"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Moving a management guidance tracker from Sensex toward Nifty 500 only helps if extraction quality, human review capacity, and actuals matching keep pace. Thin GCI scores on hundreds of names destroy trust faster than a smaller labeled set ever will — especially when desks cite scores in external research.",
        ],
      },
      {
        heading: "India-first depth, then Nifty breadth",
        paragraphs: [
          "CiteAlpha's path is labeled India depth first, then breadth, with API export later — not a US-first rebuild with India bolted on. Coverage claims in sales decks should track hand-labeled reality, not ticker-count vanity metrics on a slide promising instant universe coverage without review capacity behind it.",
          "Desks evaluating vendors should ask for labeled statement counts by universe and evidence samples, not only total tickers on a coverage map. Labeling capacity should gate every Nifty coverage claim before procurement teams sign a multi-year data contract or cite scores in external research.",
        ],
      },
      {
        heading: "Expansion checklist",
        paragraphs: [
          "Confirm review throughput for new names, primary-source ingest for IR and exchange documents, actuals-matching rules for the added universe, and badge honesty for any provisional rows. Breadth without those gates is a coverage claim, not a research corpus.",
        ],
      },
    ],
  },
  {
    slug: "why-india-needs-local-guidance-tracker",
    title: "Why India Needs a Local Management Guidance Tracker",
    description:
      "Category whitespace: global guidance products vs Indian NSE/BSE disclosure reality — and CiteAlpha's local spine.",
    published: "2026-06-30",
    updated: "2026-08-22",
    tags: ["India", "Market"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Global guidance trackers prove that management accountability is a real research job. India's disclosure formats, languages, and IR practices are not a copy-paste of SEC workflows. A local management guidance tracker needs native ingest and labeling playbooks for Indian metrics, exchange filings, and concall conventions.",
        ],
      },
      {
        heading: "What a local GCI spine must include",
        paragraphs: [
          "A local spine means NSE- and BSE-aware document storage, concall extraction with human review, and go-to-market that speaks first to PMS, AIF, sell-side, and India-focused EM desks. CiteAlpha builds the Guidance Credibility Index on that spine rather than importing US-shaped schemas and relabeling them for Nifty names.",
          "API export to global platforms can follow. Rebuilding US-first and localising India later usually fails the evidence and citation test desks care about most when they buy research data. Local spine first is how India guidance tracking actually works in production — not as a late localisation pass.",
        ],
      },
      {
        heading: "Why localisation alone is not enough",
        paragraphs: [
          "Translated UI strings do not fix mismatched document types, metric conventions, or review workflows. Desks trust citations that open the Indian primary they already use — exchange filings and IR decks — with labels defined for that disclosure reality.",
        ],
      },
    ],
  },
  {
    slug: "desk-console-review-queue-hitl",
    title: "Research Desk Console: HITL Review Queue for GCI Quality",
    description:
      "How a research desk console turns concall extraction into accepted Guidance Credibility Index evidence.",
    published: "2026-07-07",
    updated: "2026-08-22",
    tags: ["Desk", "HITL"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "A research desk console is the operational heart for teams that own GCI data quality: review queue, corpus, reports, and API or point-in-time surfaces in one place. Human-in-the-loop is how institutional guidance corpora compound — not a temporary launch crutch to be removed once automation matures.",
        ],
      },
      {
        heading: "Accept, Edit, Reject as the GCI quality loop",
        paragraphs: [
          "Every Accept, Edit, or Reject teaches the next extract cycle and protects GCI from silent false misses. CiteAlpha Desk is built for that loop on Indian coverage workflows spanning filings, IR decks, and earnings concalls reviewed by analysts accountable for outcomes and audit trails.",
          "If your vendor hides review behind a black-box score, ask how corrections enter the historical series and whether point-in-time exports reflect those corrections for audit and model use. Review queues turn extraction noise into trusted GCI history desks can cite with confidence in notes and compliance reviews.",
        ],
      },
      {
        heading: "Operating rhythm for a review queue",
        paragraphs: [
          "Triage by coverage priority, clear ambiguous candidates the same day when possible, and require a short reject note when context fails. A visible queue ownership model keeps GCI quality from depending on a single associate’s inbox.",
        ],
      },
    ],
  },
  {
    slug: "trust-center-checklist-institutional-buyers",
    title: "Institutional Buyer Checklist: Trust Center for GCI Pilots",
    description:
      "Security, legal, and claim-hygiene questions before piloting a Guidance Credibility Index product in India.",
    published: "2026-07-14",
    updated: "2026-08-22",
    tags: ["Trust Center", "Enterprise"],
    readingMinutes: 2,
    sections: [
      {
        paragraphs: [
          "Before a GCI pilot, confirm legal entity, terms and privacy versions, data posture, authentication options including SSO where offered, audit expectations, and how demo versus production data is segregated in the UI for your firm. Procurement teams should treat guidance data like any other research vendor feed subject to annual review.",
        ],
      },
      {
        heading: "Next step for CiteAlpha pilot buyers",
        paragraphs: [
          "Ask for labeled coverage counts, SLA language, and an explicit not-investment-advice statement. Open the Trust Center and Package pages on citealpha.com, or email sales@citealpha.com for a time-boxed pilot with your coverage list, compliance questionnaire, and security review checklist attached.",
          "CiteAlpha is a product of Ocotillo Innovation Private Limited — factual GCI research tooling for Indian equity desks, not investment advice and not a retail tip product sold as trade signals. Run the Trust Center checklist before any paid GCI rollout, external citation in client materials, or firm-wide API integration.",
        ],
      },
      {
        heading: "Pilot claim-hygiene checklist",
        paragraphs: [
          "Verify legal entity naming, labeled versus demo counts for your universe, disclaimer presence on GCI surfaces, evidence samples for at least a few IC names, and that marketing language never frames the score as a tip or trade recommendation. Document the answers before the pilot expands beyond a time-boxed desk trial.",
        ],
      },
    ],
  },
  {
    slug: "how-indexes-are-built-finance-credit-macro-and-gci",
    title:
      "How Finance, Credit and Macro Indexes Are Built — and Where GCI Fits",
    description:
      "Comparative study of equity, bond, credit, rates, volatility, commodity, FX, housing and macro indexes: providers, scales, algorithms, boundary cases — plus CiteAlpha’s published Integrity level, customer compare methods, and Method lab research rules.",
    published: "2026-12-05",
    tags: ["GCI", "Index methodology", "Research"],
    readingMinutes: 22,
    sections: [
      {
        paragraphs: [
          "An index is a rules-based scalar that collapses a universe into one number so desks, risk managers and policymakers can compare states over time. The hard design work is not the arithmetic. It is choosing the universe, the weight, the rebalance rule, the scale, the continuity tool, and what the number is allowed to mean.",
          "This article is a comparative map of major finance, credit-market and economic indexes — who publishes them, what ranges they use, how the algorithms behave in normal and boundary cases — and a clear inventory of every Guidance Credibility Index (GCI) method on CiteAlpha, with pros and cons. It is factual research infrastructure copy for Indian equity desks. It is not investment advice and it does not recommend securities.",
          "CiteAlpha, a product of Ocotillo Innovation Private Limited, publishes GCI as an evidence-linked delivery score. Reading how other indexes are built makes the GCI design choices easier to audit: dual citation, confidence tiers, a score ledger, and companion indexes that stay out of the headline.",
        ],
      },
      {
        heading: "Family map: what each index family measures",
        paragraphs: [
          "Equity price and total-return indexes measure the market value of a listed basket in open-ended index points (often with a base of 100 or 1,000). The main design tension is capitalisation-weight momentum versus investability. Canonical examples include the S&P 500, Nifty 50, MSCI country indexes and the Dow Jones Industrial Average.",
          "Fixed-income indexes measure returns of investable debt, again in open-ended points, with yield and duration published beside the level. The tension is issuer size versus credit quality versus liquidity. The Bloomberg US Aggregate family is the default investment-grade bond beta for many portfolios.",
          "Credit-derivative and cash credit-spread indexes measure the cost of protection or funding, usually in basis points (or price for high-yield CDS indexes). Examples: CDX North America Investment Grade, iTraxx Europe, and transaction-based across-the-curve spreads such as AXI. Money-market risk-free rates such as SOFR, SONIA and €STR quote in percent per annum and optimise for transaction depth rather than a tradeable equity-style basket.",
          "Implied-volatility indexes (VIX, MOVE, India VIX) quote expected uncertainty in volatility points or basis points of yield volatility. Macro indexes measure inflation (CPI), activity (PMI diffusion 0–100 with 50 as unchanged), or cycle turning points (leading composites, Sahm Rule). Credibility indexes such as GCI score promise versus subsequent actual on a 0–100 scale with a confidence tier.",
        ],
      },
      {
        heading: "Cross-cutting parameters every methodology locks",
        paragraphs: [
          "Provider or administrator: who calculates and may change the rules (index house, exchange, central bank, statistics agency). Universe and eligibility: liquidity screens, rating floors, domicile, free float. Weighting: capitalisation, free-float capitalisation, equal weight, fundamental size, debt market value, trade volume, or fixed component weights.",
          "Rebalance and reconstitution frequency trade freshness against turnover and front-running. Caps and buffers limit concentration. A divisor, base value, series roll or append-only ledger keeps continuity when members change. Return type (price, total, excess) and revision policy (frozen market close versus revisable macro print) decide whether yesterday’s number can move.",
          "Boundary rules — zero-bid cuts on option strips, rating fences, maturity cuts, free-float factors, dual-citation gates — stop nonsense prints. Without published boundary behaviour, an index is a spreadsheet, not a benchmark.",
        ],
      },
      {
        heading: "Equity indexes: providers, scale and algorithm",
        paragraphs: [
          "Workhorse float-adjusted capitalisation formula: Index = sum of (price × shares × investable weight factor × FX) divided by a divisor. The divisor absorbs corporate actions and membership changes so the level jumps only for market moves.",
          "S&P Dow Jones Indices administers the S&P 500 (float-adjusted large-cap US beta; committee plus quantitative screens) and the Dow (30 names, price-weighted — a historical continuity choice, not modern economic weighting). NSE Indices publishes Nifty 50 on a free-float basis with base 1,000 on 3 November 1995; Asia Index / BSE publishes Sensex with free-float weighting. MSCI applies float and foreign-inclusion factors for cross-border investability. Research Affiliates fundamental indexes weight accounting size (book, sales, cash flow, dividends) to break the link between weight and price.",
          "Normal case: three stocks with float market caps 50, 30 and 20 and a calibrated divisor produce weights 50% / 30% / 20%. Boundary — thin float: full market capitalisation 100 with investable weight 0.03 contributes only 3 to the index, which is why free float matters in promoter-heavy Indian listings. Boundary — 2-for-1 split: price halves and shares double; float capitalisation and level stay continuous. Boundary — single-name cap: an 18% weight cut to 10% with redistribution keeps the basket investable under concentration rules.",
          "Equal-weight variants reset additional weight factors so each name is about 1/N on rebalance day, then drift with prices until the next reset. They diversify name risk and raise turnover. Price-weighting gives a one-dollar move in every name the same point impact — simple, but a high-priced stock dominates regardless of company size.",
        ],
      },
      {
        heading: "Bond indexes",
        paragraphs: [
          "Bloomberg Index Services market-value-weights investment-grade fixed-rate bonds that clear minimum outstanding and maturity screens (typically remaining maturity of at least one year). Monthly return weights lock at the start of the month so managers can replicate a stable basket; statistics may update more often.",
          "Credit quality usually takes the middle of Moody’s, S&P and Fitch ratings (if only two ratings exist, the lower). That two-of-three rule is the investment-grade fence. Option-adjusted duration and key-rate durations summarise interest-rate risk beside the index level.",
          "Normal case: market values 60 and 40 with returns +0.5% and +0.2% give an index return of about 0.38%. Boundary — ratings A / BBB / BB: middle BBB stays investment grade. Boundary — A / BB / BB: middle BB is high yield and leaves the Aggregate (fallen angel). Boundary — maturity rolls under one year: the bond leaves at rebalance. Structural critique: market-value weighting overweights the most indebted issuers — intentional for a market portfolio of debt, which is why some managers prefer GDP-weighted sovereign or equal-issuer variants.",
        ],
      },
      {
        heading: "Credit-market indexes: CDS baskets and cash spreads",
        paragraphs: [
          "CDX and iTraxx (S&P Global / Markit franchise) are equal-weighted baskets of liquid reference entities that trade as a single credit-default-swap contract. Official levels come from licensed dealer mid composites. The index spread is not a simple average of single-name spreads: each name’s present value is computed with a credit curve and standard recovery, then a flat index spread is solved so the basket present value matches.",
          "CDX.NA.IG typically quotes in basis points (calm markets often near the 40–60 area; historical stress has printed above 200, with November 2008 near 234 in descriptive samples). High-yield CDX often quotes in price. Series roll about every six months so on-the-run liquidity refreshes.",
          "Normal calm: most names near 50 basis points → index near 50. Boundary — one name at 500 basis points while 124 sit at 50: the index rises, but equal 1/125 weight prevents a single name from dominating the way debt-weighting would. Boundary — credit event: the triggered name settles under protocol rules; the series continues. AXI-style cash indexes (STOXX with SOFR Academy methodology) instead volume-weight TRACE and DTCC transactions of senior unsecured funding over Treasuries — a post-LIBOR funding-cost truth set, not a derivative hedge list.",
        ],
      },
      {
        heading: "Rates, volatility and macro",
        paragraphs: [
          "SOFR (Federal Reserve Bank of New York) is a volume-weighted median of eligible overnight Treasury repurchase transactions — designed to be deep and hard to manipulate after panel-based term LIBOR failed. SONIA and €STR follow similar overnight transaction central-tendency designs. Term SOFR restores a forward-looking tenor from derivatives markets without recreating contributor panels.",
          "VIX (Cboe) targets 30-day expected variance of the S&P 500 from an out-of-the-money option strip, interpolated between near and next expiries, quoted as volatility times 100. Historical daily closes have ranged roughly from about 9 to about 81, with a long-run median near the high teens; calm regimes often sit roughly 12–20. Zero bids in the wing stop after two consecutive zero-bid strikes. MOVE (ICE) is a Treasury implied-volatility composite in basis points of yield volatility (calm often below 60; extreme stress historically above 140, with a 2008 peak near 265 in published commentary).",
          "India VIX (NSE, using Cboe methodology under licence) applies the same model-free idea to Nifty options, with MIBOR discounting and cubic-spline fills where the order book is thin — the sparse-wing boundary case matters more than on SPX.",
          "CPI aggregates item-area price relatives with household expenditure weights (BLS CPI-U; India CPI from MoSPI / NSO for the RBI framework). PMI is a diffusion index: percent reporting increase plus half of unchanged, then a weighted headline (ISM manufacturing tradition weights new orders 30%, production 25%, employment 20%, deliveries 15%, inventories 10%). Scale is 0–100 with 50 as unchanged — not “good.” All unchanged → 50; all down → 0; all up → 100. The Sahm Rule triggers when the three-month average unemployment rate is at least 0.50 percentage points above its prior twelve-month low — a simple real-time recession rule with vintage sensitivity when labour data revise.",
        ],
      },
      {
        heading: "Further families: commodities, FX, housing, shipping, ESG",
        paragraphs: [
          "Commodity futures indexes (S&P GSCI, Bloomberg Commodity, FTSE CoreCommodity CRB) combine production and/or liquidity weights with explicit roll calendars. GSCI is production-weighted and energy-heavy; BCOM adds diversification caps (for example about 15% single commodity, 25% related, 33% group). Roll yield in contango can make excess return negative even when the spot narrative is unchanged — the distinctive commodity boundary case.",
          "The ICE US Dollar Index (DXY) is a geometric average of six currencies with weights frozen since the 1973 design (euro about 57.6%). It is tradeable and familiar, but it is not today’s full trade map — a large move in the Chinese yuan barely touches DXY while the Federal Reserve’s broad trade-weighted dollar moves. That frozen-basket boundary is the FX analogue of an outdated free-float factor.",
          "S&P Cotality Case-Shiller home-price indexes use repeat sales of the same house to hold quality constant, down-weighting extreme or very short-interval pairs and excluding non-arms-length transfers. Baltic Exchange dry and wet headline indexes composite route assessments into freight activity gauges — panel-based, not an exchange tape. ESG overlays (MSCI controversies on a 0–10 scale, weighted-average carbon intensity, Paris-aligned equity screens) constrain or exclude names using research scores and emissions intensity; data gaps and estimated Scope emissions are the boundary risk.",
          "Credit ratings remain ordinal notches (with multi-agency middle/lower rules feeding bond indexes). The Herfindahl–Hirschman Index sums squared percentage market shares on a 0–10,000 scale for concentration screens — a structural measure, not a price index. Private-market, crypto-basket and sentiment composites exist but often lack the governance of IOSCO-grade benchmarks; treat definition drift as a first-order risk.",
        ],
      },
      {
        heading: "Design logic: why parameters differ",
        paragraphs: [
          "Investable market beta forces float and liquidity screens, market-value weights and low-turnover buffers — giving up equal name risk (S&P 500, Nifty, Aggregate). A tradeable hedge forces a small equal-weight list and semi-annual rolls — giving up full-universe coverage (CDX, iTraxx). A hard-to-rig fixing forces trade tapes, volume medians and trimming (SOFR, AXI). Model-free risk pricing forces an option strip and constant maturity (VIX). Household inflation forces expenditure weights and sampling (CPI). Early cycle reads force diffusion surveys (PMI).",
          "Promise-versus-delivery scoring forces dual citation, closed periods only, confidence tiers and an append-only ledger — giving up instant full-universe ranks until evidence exists. That is the GCI design objective on CiteAlpha.",
        ],
      },
      {
        heading: "Where GCI sits among indexes",
        paragraphs: [
          "Market beta indexes answer what investable assets returned. Credit and volatility indexes answer what protection, funding or priced uncertainty costs. Macro indexes answer inflation, activity or cycle position. GCI answers whether management delivered against stated quantified guidance, with primary sources attached.",
          "Atomic inputs differ: prices and shares or debt; CDS quotes or TRACE prints; surveys and CPI quotes; versus a guidance quote plus a later actual quote. Continuity tools differ: divisor; series roll; seasonal factors and revisions; versus a score ledger and public changelog that never silently overwrites a published level. Quality labels differ: often none on a market print; on-the-run versus off-the-run in CDS; preliminary versus revised in macro; confidence tier (provisional, established, deep) beside every GCI.",
          "Borrowable lessons: name the provider; publish the scale and thresholds; show normal and boundary worked examples; keep continuity as strict as the central formula. CiteAlpha separates companion indexes — revision discipline, guidance visibility, commitment delivery, guidance setting, growth accuracy, guidance bias — so process and direction questions do not silently bend the headline delivery score. That is the same design instinct as publishing a volatility index beside an equity index rather than baking fear into the price level.",
        ],
      },
      {
        heading: "CiteAlpha named GCI methods — pros and cons",
        paragraphs: [
          "GCI Verity (v1) is the published level on every dossier, the GCI Screener and the index files. It is a proper range score on the opening guided band: a width charge for sandbagging plus distance outside the range; later in-year revisions do not replace the promise. Metrics enter the company composite by evidence depth; dual citation is required; confidence tiers gate ranking. Pros: principled interval scoring; no empty-range or sandbag reward in the headline. Cons: levels can differ from Canon v4; companions (bias, setting, revision discipline, continuity) must be read beside the number.",
          "GCI Canon (v4) remains available for Workbench comparison only. Inside the guided band (after a width floor) the row scores 100. Outside, distance decays with an exponential form; beats floor at 60; misses use a higher multiplier. Pros: familiar promise-keeping story. Cons: wide ranges reach 100 more easily than tight ones; retired as the public print.",
          "Earlier Canon v3 (beats decay toward 0) and v2 (legacy heuristic) remain available only in the Method lab.",
          "GCI Keystone (v2.4) runs in shadow: vintage scores relative to guided scale, revision-frequency penalty, lead-time factor, and an 80% quantitative / 20% commitments composite. Pros: explicit methodology with commitments and process in one number; snapshot and replay ready. Cons: blends accuracy, process and commitments; not approved for publication until release gates, ledger and changelog complete.",
          "GCI Contour (v2.4-R2) scores 100 inside the promise and scales misses by the larger of width, midpoint and a growth floor, with asymmetric revision weights. Pros: clear in-range reward; growth floor avoids tiny-band disasters. Cons: owner amendments still pending ruling — not a public print yet.",
          "GCI Outturn keeps accuracy with a growth floor and moves revision, lead-time and commitments into companion indexes. Pros: clean separation of questions. Cons: ignores process in the headline; not published. GCI Prospect holds v2.5 change-control proposals for impact analysis only — never a customer headline.",
        ],
      },
      {
        heading: "Method lab research rules (not published)",
        paragraphs: [
          "The Analyst Workbench Method lab compares research scoring rules on the same closed figures. Nothing there is stored, ranked or written to the ledger.",
          "GCI Span and GCI Gauge charge for range width and distance outside the band — the same proper-score spirit as published Verity. Pros: principled accuracy. Cons: research-only variants and knobs are not the public contract.",
          "GCI Midline ignores the band entirely. GCI Relative (MAPE-style) fails near zero growth. GCI Inside is binary inside/outside (optional tolerance) — easy for IR slides, silent on magnitude. GCI Skew is 50-centred and signed: it shows which side of the midpoint results land on, not whether guidance was reliable. GCI Dialogue pays for results above guidance — useful as a contrast, opposite of Verity promise-keeping.",
        ],
      },
      {
        heading: "Companion indexes (preview, never part of GCI)",
        paragraphs: [
          "Revision Discipline: share of closed figures never revised toward a weaker figure before results. Guidance Visibility: lead time over period length, capped at 100. Commitment Delivery: accepted non-numeric commitments scored on their own. Guidance Setting: share of figures that were neither over-wide nor cleared by a wide margin. Growth Accuracy: percentage points outside the opening growth range. Guidance Bias: 50-centred diffusion with metric direction — answers which side of mid, without replacing the headline GCI.",
          "Pros: keep separable questions separable. Cons: each needs enough closed figures; some constants remain uncalibrated; Guidance Bias must never be misread as the published GCI on methodology pages.",
        ],
      },
      {
        heading: "When to use which CiteAlpha method",
        paragraphs: [
          "Public and citable company level today: GCI Verity v1 with confidence tier. Avoid treating Method lab prints or Prospect proposals as Screener ranks. To compare process and commitments in one composite: review Keystone or Contour in shadow after gates — do not publish before gate review and ledger. To separate accuracy from process: Outturn plus companions. To compare the retired Canon print: Canon v4 in the Workbench. To show guide-high versus guide-low: Guidance Bias companion. For an IR “share met guidance” table: Hit rate beside Verity, never Hit rate alone.",
        ],
      },
      {
        heading: "Verity and Canon boundary behaviour desks should know",
        paragraphs: [
          "Verity opening band: the first guided range for the period scores the row; walk-downs and withdrawals show in companions and flags, not by rewriting the promise. Width charge and distance outside set the proper score. Dual citation and confidence tiers still gate what ranks. Canon width floor and beat floor remain visible only when comparing Canon in the Workbench.",
          "Those fences are the GCI analogues of free-float factors, rating fences, zero-bid cuts and divisors in market indexes. Without them the number is not citable.",
        ],
      },
      {
        heading: "Compliance note and where to go next",
        paragraphs: [
          "Observed ranges in this article are historical or typical commentary, not forecasts and not guarantees of future prints. Naming an index administrator describes who calculates a benchmark; it is not a product endorsement. CiteAlpha does not provide Buy, Hold or Sell recommendations.",
          "Open the GCI Screener for scored Indian companies with evidence links, Methodology for the live scoring contract, Changelog for every moved published level, and the Trust Center before a pilot. For the quotable GCI definition, use the canonical definition article on this blog. Email sales@citealpha.com for a time-boxed evaluation with your coverage list.",
          "One-line takeaway: every serious index publishes its provider, scale, weighting, boundary rules and continuity tool — GCI’s dual citation, tiers and ledger are that discipline applied to management guidance delivery.",
        ],
      },
    ],
  },
  {
    slug: "problems-when-companies-provide-guidance",
    title: "What Goes Wrong When Companies Provide Guidance",
    description:
      "A research inventory of corporate earnings-guidance problems — sandbagging, walk-downs, withdrawals, definition shifts, and India disclosure reality — for equity desks that score delivery, not tone.",
    published: "2026-12-05",
    tags: ["Guidance", "Research", "GCI"],
    readingMinutes: 9,
    sections: [
      {
        paragraphs: [
          "When listed companies publish forward-looking guidance — revenue bands, margin floors, volume outlooks, capex ranges — desks do not only ask whether the number later proved “right.” They ask whether the promise was set honestly, revised openly, defined consistently, and disclosed fairly. Most guidance failures are incentive problems dressed as forecasting noise.",
          "This article inventories those problems for Indian equity research: how guidance is set and revised, how metrics are redefined, how disclosure rules shape behaviour in India, and why a beat is not the same as reliable delivery. CiteAlpha’s Guidance Credibility Index (GCI) scores the delivery question with primary sources attached. Companion indexes and reviewer-set flags sit beside that headline so process and direction questions do not silently bend the level. This is factual research infrastructure from Ocotillo Innovation Private Limited — not investment advice and not Buy, Hold, or Sell recommendations.",
        ],
      },
      {
        heading: "The standing incentive: manage the bar, then clear it",
        paragraphs: [
          "Accounting research has documented for two decades that management forecasts are used to shape expectations, not only to inform. Studies of meet-or-beat patterns show that firms walk analyst consensus down toward beatable levels late in the horizon, and that markets historically reward clearing that bar. The price hit from a public walk-down often outweighs the later beat premium — yet the behaviour persists because the meet-or-beat narrative still travels through notes, IR decks, and compensation conversations.",
          "A large beat can therefore mean a weak forecast, not strong delivery. Persistent results above the guided midpoint are a bias pattern across years; they are not one-quarter proof that management “under-promised and over-delivered” in a way that deserves a higher credibility reading without measurement.",
        ],
      },
      {
        heading: "Problems in how guidance is set",
        paragraphs: [
          "Sandbagging (low-balling): guide below the true internal expectation so results land above the range or midpoint. Over-promising: guide above what the franchise can deliver under normal execution. Both distort the information content of the first print.",
          "Range design: ranges that are wider than management’s real uncertainty make almost any outcome look “met.” Point estimates or tight bands when visibility is poor create false precision. One-sided floors or ceilings can look perpetually met if the favourable side is the only hard edge.",
          "Metric selection: guide the easy line (revenue or volume) and stay silent on the hard one (margins, free cash flow, credit costs). Qualitative fog — “robust demand,” “maintain share” — avoids a number that can be scored later. Assumptions that matter (FX, tax rate, share count and buybacks, commodity prices, macro) stay unpublished, so the guide cannot be stress-tested.",
        ],
      },
      {
        heading: "Problems in how guidance is revised",
        paragraphs: [
          "Walk-downs cut the guide late so the street and the official band become easier to clear at results. Walk-ups reset the bar for optics. Mid-horizon replacements of a prior band without a clear trail make year-on-year delivery hard to reconstruct.",
          "Silent withdrawal or dropping a guided metric — stopping the reiteration without a dated replacement — is a governance event, not a free pass. Research on firms that stop guiding finds weaker prior performance on average and a poorer information environment afterwards. Work on the “obligation to update” when a prior annual guide is materially wrong shows many issuers change communication form: re-emphasise, unbundle from results, or withdraw the prior guide and tell investors not to rely on it. Withdrawals tend to bring worse near-term returns, higher volatility, and wider spreads than a clean numeric update.",
          "Emphasis games matter: a raise shouted in the headline versus a cut buried in footnotes is still a revision. Desks that only scrape the first paragraph miss the trail.",
        ],
      },
      {
        heading: "Definition, basis and perimeter games",
        paragraphs: [
          "Definition shifts change what “growth,” “margin,” or “organic” means inside the guided period. Basis switches move between GAAP and adjusted, reported and constant-currency, consolidated and standalone, or India and global perimeter. Recurring “one-offs” excluded from adjusted figures can make the guided line systematically easier than the reported franchise.",
          "Non-GAAP revenue guides (organic, constant-currency, or both) can help analysts separate M&A and FX from run-rate — and can also steer optimism after a miss when the organic definition is flexible. Horizon mismatch — scoring an annual guide against a quarterly print, or treating a 2030 aspiration as period guidance — produces false misses and false hits.",
          "Cross-metric divergence in the same period (revenue inside the band while margins miss, or the reverse) is information. Treating “guidance met” as a single company-level slogan hides which promise failed.",
        ],
      },
      {
        heading: "Disclosure fairness and India-specific reality",
        paragraphs: [
          "Selective soft talk to a subset of analysts or investors before the market sees the same outlook is an information-asymmetry problem everywhere Reg FD, MAR, or SEBI PIT apply. In India, formal numeric earnings guidance is voluntary. Once management chooses to give outlook, SEBI LODR and PIT rules push dissemination onto the exchange: material updates under Regulation 30, call recordings and transcripts under Regulation 46, and a ban on sharing unpublished price-sensitive information in closed rooms.",
          "That regime produces a distinctive pattern: fewer hard numeric bands than in many US large-caps, and more guidance buried in investor presentations, MD&A, order-book and capex commentary, and earnings-call Q&A. Qualitative outlook is safer from a liability standpoint and harder to score. Voluntary quarterly business updates can still cherry-pick strong operating metrics while soft-pedalling weak ones — a completeness problem, not only a forecasting problem.",
          "Cadence inconsistency — guiding in calm years and going quiet when visibility collapses — leaves coverage lists with holes exactly when desks need a delivery record most. Safe-harbour language that reads like a promise while disclaiming every assumption transfers risk to the reader without removing the market’s reaction to the words.",
        ],
      },
      {
        heading: "Real costs beyond the print",
        paragraphs: [
          "Guidance problems are not only about misleading investors on a slide. Survey evidence from CFOs (Graham, Harvey and Rajgopal) shows large majorities willing to cut discretionary spend — research, advertising, maintenance — and many willing to delay a value-creating project to hit an earnings benchmark. Quarter-end discounting and pull-forward of orders around guided names are the same family of distortion: the franchise bends to protect the narrative around a number.",
          "Litigation and reputation risk also shape form. Higher litigation exposure is associated with more conservative forecasts and with choices about precision and timing of bad news. That can improve honesty of downside warnings — or institutionalise sandbagging. Either way, the desk still needs a multi-year record, not a reputation label applied without citations.",
        ],
      },
      {
        heading: "Why desks should separate five questions",
        paragraphs: [
          "Delivery: did management deliver what it published for the metric and period? That is the GCI headline on CiteAlpha — promise-keeping with dual citation (guidance quote and later actual quote), confidence tier, and an append-only score ledger.",
          "Bias: do results land systematically above or below the guide across years? That sits in Guidance Bias as a companion reading, not in the published level. Range honesty and guidance setting ask whether the band was a fair statement of uncertainty or an over-wide envelope. Revision discipline and visibility ask how often and how early the guide moved. Withdrawals, restatements and mid-horizon definition shifts are reviewer-set audit flags with sources — they are not inferred from a keyword alone.",
          "Business quality and capital allocation are separate again. A company can deliver every guided margin and still be a poor franchise; a company can miss a growth band in a shock year and still run a clean disclosure process. Mixing those judgements into one “credibility” slogan is how research committees lose the audit trail.",
        ],
      },
      {
        heading: "A practical checklist before you trust a guide",
        paragraphs: [
          "Lock the metric definition, unit, currency and perimeter before comparing any actual. Quote the opening band with date and primary filing — presentation, exchange filing, or transcript — not a secondary paraphrase. Trace in-year revisions with dates; note walk-downs toward a weaker figure separately from raises. Check whether a metric that used to be guided simply disappeared.",
          "Ask which assumptions are stated and which metrics are absent. Reopen both the promise source and the result source. Prefer a labeled pending row over a forced outcome when the match is ambiguous. For India coverage, treat presentation and call language as first-class evidence only when the same substance is on the exchange trail desks can cite.",
        ],
      },
      {
        heading: "Compliance note and where to go next",
        paragraphs: [
          "Naming academic findings and disclosure rules describes how guidance markets behave. It is not a claim that any named issuer is a sandbagger without a measured, dual-cited record. CiteAlpha does not provide Buy, Hold or Sell recommendations and does not turn GCI into a forecast of returns.",
          "Open the GCI Screener for scored Indian companies with evidence links, Methodology for the live scoring contract, and the changelog for every moved published level. For vocabulary, see GCI outcome labels and the canonical Guidance Credibility Index definition on this blog. For how GCI sits among other indexes, see the index-design article. Email sales@citealpha.com for a time-boxed evaluation with your coverage list.",
          "One-line takeaway: guidance fails desks less often as a single wrong number than as a designed bar — set low or wide, walked down late, redefined mid-cycle, or dropped when inconvenient — and a citable delivery index has to measure that record without rewarding the game.",
        ],
      },
    ],
  },
];

export function listBlogPosts(): BlogPost[] {
  return [...BLOG_POSTS].sort((a, b) => (a.published < b.published ? 1 : -1));
}

export function getBlogPost(slug: string): BlogPost | undefined {
  return BLOG_POSTS.find((p) => p.slug === slug);
}
