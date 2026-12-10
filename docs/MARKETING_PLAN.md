# CiteAlpha Marketing Plan (18 months)

**Product:** CiteAlpha Guidance Credibility Index (GCI)  
**Entity:** Ocotillo Innovation Private Limited  
**Beachhead:** Indian institutional equity research (buy-side / PMS / AIF / sell-side)  
**Constraint:** Factual research only — no Buy / Hold / Sell, no retail tip marketing.

---

## 1. Positioning

| Do say | Don’t say |
|---|---|
| Evidence-linked management guidance vs delivery | Stock tips / trade signals |
| Credit score for guidance accountability | “Beat the market” |
| India-first Sensex → Nifty depth | “Full Nifty 500 labeled today” unless true |
| Complements your market terminal | Replaces Bloomberg / AlphaSense |

**One-liner:** *A credit score for management guidance — with citations.*

**Category:** Guidance credibility / management delivery analytics (not sentiment).

---

## 2. ICP & messaging pillars

### Primary ICP (next 12 months)
1. **Buy-side / PMS / AIF** — IC memos, chronic miss screening  
2. **Sell-side associates** — auditable guidance-vs-actuals tables  
3. **Quant / platform** — PIT GCI API (smaller count, higher ACV)

### Message pillars
1. **Evidence** — every score point has a trail  
2. **India spine** — NSE/BSE + IR + concall reality  
3. **HITL** — Accept/Edit/Reject before GCI math  
4. **Compliance posture** — research tool, not advice  

---

## 3. Channel mix (priority order)

| Channel | Role | Cadence |
|---|---|---|
| **Founder-led outbound** | Pilots (15–20 desks) | Weekly target list |
| **SEO + blog** | Inbound education | 2 posts/month after initial 20 |
| **LinkedIn** | Category education + pilot CTAs | 3–4 posts/week |
| **Customer pack** | Sales enablement | Always current |
| **Webinars / desk demos** | Conversion | 1× / month once pilots exist |
| **Partnerships** | Broker research / IR tools / EM platforms | Opportunistic Year 1–2 |
| **Paid ads** | Optional LinkedIn ABM only | After messaging proven |

Paid consumer CAC is **out of scope**. Capital goes to labeling depth + enterprise sales, not retail ads.

---

## 4. SEO & content program

### Live now
- Technical SEO: `robots.txt`, `sitemap.xml`, canonicals, per-route titles/OG, Organization/WebSite/BlogPosting JSON-LD  
- Content: **20** research blog posts at `/blog`  
- Public URLs indexed: landing, Tracker, Desk, Research, Package, Rankings, About, Help, Trust, Blog  

### Keyword themes (India + institutional)
- guidance credibility / management guidance vs actuals  
- earnings guidance tracker India  
- concall guidance extraction  
- point-in-time fundamental alt-data  
- SEBI-safe research tooling (educational, not advice)

### Cadence after launch
| Month | Content |
|---|---|
| 1–2 | Amplify the 20 posts; 1 case-style workflow article from pilot feedback |
| 3–6 | Sector explainers (banks, IT, auto) using **public method**, not stock picks |
| 6–12 | API/PIT developer notes + Trust Center deep dives |

### Technical follow-ups (ops)
1. Submit `https://citealpha.com/sitemap.xml` in Google Search Console + Bing Webmaster  
2. Verify OG image renders in LinkedIn/Twitter inspectors  
3. Consider prerender or SSR for blog HTML if crawl depth becomes an issue (SPA limitation)  
4. Add `hreflang` only when localized blog copies exist — don’t fake them  

---

## 5. Demand generation calendar (quarterly)

### Q1 — Credibility
- Ship Sensex-depth narrative + Trust Center  
- 15 outbound pilot conversations/week  
- Publish blog cluster; LinkedIn carousels from posts 1–5  

### Q2 — Habit
- Weekly desk workflow webinars (30 min)  
- Convert 30–40% of warm pilots to paid seats  
- First API evaluation with one EM/quant prospect  

### Q3 — Proof
- Anonymized “delivery history” research notes (no recommendations)  
- Expand coverage messaging only as labeling allows  
- Case studies (permissioned) on review-queue time saved  

### Q4 — Scale sales
- Formalize Desk vs Enterprise packages  
- Partner conversations (data platforms)  
- Japan/EM localization only if India ARR supports it  

---

## 6. Outbound playbook (founder-led)

**Target list:** top PMS/AIF + sell-side India coverage desks + India-dedicated EM PMs.  

**Sequence (email + LinkedIn):**
1. Problem: guidance remembered anecdotally  
2. Proof: one anonymized evidence-trail screenshot  
3. Offer: time-boxed pilot org + API key  
4. Ask: coverage list — reply with honest labeled vs demo status  

**Assets:** [ONE_PAGER](customer/ONE_PAGER.md), [COMPLIANCE](customer/COMPLIANCE.md), [PRICING](customer/PRICING.md), Package page, Trust Center, Blog.

**CTA:** `sales@citealpha.com` · in-product Package · `/register` for self-serve pilots.

---

## 7. Social / LinkedIn content formulas

1. **Definition** — “GCI ≠ sentiment”  
2. **Workflow** — Monday scan / dossier / watchlist  
3. **Compliance** — research vs advice  
4. **Product truth** — hand-labeled vs demo badges  
5. **India angle** — why local IR formats matter  

Never: price targets, “buy this,” performance claims vs Sensex.

---

## 8. Metrics (leading → lagging)

| Funnel | KPI |
|---|---|
| Awareness | Organic sessions to `/`, `/blog`, branded search |
| Interest | Package page views, Trust Center views, demo requests |
| Pilot | Active pilot orgs, weekly Desk DAU |
| Revenue | Paid seats, API ACV, logo retention |
| Moat | Hand-labeled statement count, Accept/Reject volume |

North star near-term: **weekly habit inside pilot desks**, not vanity traffic.

---

## 9. Budget sketch (directional)

| Bucket | Share |
|---|---|
| Labeling / HITL labor | 45–55% |
| Founder sales time | 20–25% |
| Product (crawl, API, UX) | 15–20% |
| Content + LinkedIn boost (optional) | 5–10% |
| Events / travel | Remainder |

---

## 10. Risks in go-to-market

| Risk | Mitigation |
|---|---|
| Over-claiming coverage | Quality badges + honest outbound |
| Confused with tips product | Disclaimer + no recommendation UI |
| SEO SPA crawl gaps | Sitemap + JSON-LD + prerender later |
| Long enterprise sales cycle | Pilot → seat → API ladder |

---

## 11. HubSpot (portal 248266031 · na2)

**Owners:** native `/pilot` form → CRM sync via `HUBSPOT_PRIVATE_APP_TOKEN` (`services/hubspot_crm.py`). Opt-in Research Brief + Desk Demo embeds on `/blog`, `/pilot`, `/products#plans` (`/package` redirects there). Pilot copy still says we do not add evaluation requests to marketing lists — do not embed `HUBSPOT_FORM_PILOT_REQUEST` for intake.

### Portal checklist (2026-12-08)

| Item | Status |
|---|---|
| Time zone Asia/Kolkata (`Asia/Calcutta`) | Done |
| Company currency INR | Done |
| Sample contacts Maria/Brian + sample tasks | Deleted |
| Marketing email drafts (sequences A/B/C) | 10 drafts in Marketing Emails |
| Lists: Research Brief nurture · Outbound · Pilot Convert | Created (list ids 20–22) |
| Form embeds on site | Desk Demo on `/products#plans`; Research Brief on `/blog` + `/pilot` |
| Connect `citealpha.com` hosting domain | Blocked on Free: `EXCEEDED_SECONDARY_DOMAIN_LIMIT` (only `*.hs-sites-na2.com`). Needs Starter+ or HubSpot support to replace primary |
| Workflows / campaigns | Locked — Free plan upgrade wall (`campaigns-access` / workflows nav) |
| Private App token | Create under Settings → Integrations → Private Apps; put `pat-na2-…` in `HUBSPOT_PRIVATE_APP_TOKEN` (never paste session cookies) |

### Cursor MCP (official remotes — do not build local clones)

Project config: [`.cursor/mcp.json`](../.cursor/mcp.json). Env template: [`.env.mcp.example`](../.env.mcp.example).

| Server | Endpoint | Auth |
|---|---|---|
| **hubspot** | `https://mcp.hubspot.com` | HubSpot MCP Connector → `HUBSPOT_MCP_CLIENT_ID` / `HUBSPOT_MCP_CLIENT_SECRET` |
| **apollo** | `https://mcp.apollo.io/mcp` | OAuth in Cursor MCP settings (or `X-Api-Key` master key for headless) |

**HubSpot connector setup**

1. HubSpot → **Development → MCP Connectors → Create**.
2. Redirect URLs: `http://localhost:8787/callback` (desktop) and `https://www.cursor.com/agents/mcp/oauth/callback` (web/agents).
3. Copy client ID/secret into env vars named above; reload Cursor → MCP → connect **hubspot** → authorize portal `248266031`.

**Apollo setup**

1. Reload Cursor → MCP → connect **apollo** → complete Apollo OAuth.
2. Headless only: set `"headers": { "X-Api-Key": "${env:APOLLO_API_KEY}" }` on the apollo entry (master key). Enrichment spends Apollo credits.

Private App token (`HUBSPOT_PRIVATE_APP_TOKEN`) remains for **unattended** pilot CRM sync in the API. MCP is interactive agent use; do not paste session cookies.

### Private App scopes (create in HubSpot → Settings → Integrations)

`crm.objects.contacts.read` · `crm.objects.contacts.write` · `crm.objects.companies.read/write` · `crm.objects.deals.read/write` · `crm.lists.read/write` · marketing email write when you paste sequences below.

Env: `HUBSPOT_PRIVATE_APP_TOKEN`, optional `HUBSPOT_API_BASE=https://api-na2.hubapi.com`, `HUBSPOT_PORTAL_ID=248266031`.

### Email sequences (paste into HubSpot; no Buy/Hold; CTA = pilot / package / trust)

**A — Founder outbound (3 touches, 7 days)**  
1. Subject: `Guidance vs delivery — not another sentiment feed` · Body: problem (guidance remembered anecdotally) → one anonymized evidence-trail screenshot → CTA `/pilot`.  
2. Subject: `What a CiteAlpha pilot covers` · Body: Sensex hand-labeled evidence + Workbench; honest labeled vs demo; CTA Trust Center + `/products#plans`.  
3. Subject: `Coverage list?` · Body: ask for tickers/sectors; reply with labeled status; offer 30/45/60-day pilot.

**B — Research Brief nurture (4 emails, biweekly · Marketing subscription only)**  
1. `GCI ≠ sentiment` — definition + Methodology link.  
2. `How desks use the Screener on Monday` — workflow, no tips.  
3. `Why India IR formats matter` — NSE/BSE/concall reality.  
4. `Evaluation without overclaim` — Trust Center + `/pilot`.

**C — Pilot → Desk convert (3 emails after pilot start · 1:1 sales)**  
1. Day 3: habit checklist (open Screener, one dossier, one cited note).  
2. Day 14: mid-pilot — coverage honesty + questions.  
3. Day −7 before end: Desk seat proposal path (₹45k/seat illustrative); Data only if quant buyer.

### Metrics (HubSpot + product)

Weekly: outbound touches · pilot form submits · brief opt-ins · Package views · active pilots with weekly Desk habit · cited notes · paid seats / Data ACV.

---

## Related

- [BUSINESS_PLAN.md](BUSINESS_PLAN.md)  
- [SOCIAL_MEDIA_KIT.md](SOCIAL_MEDIA_KIT.md) — account setup, bios, launch posts  
- [customer/ONE_PAGER.md](customer/ONE_PAGER.md)  
- [PRODUCT_DEFINITION.md](PRODUCT_DEFINITION.md)  
- Live blog: `/blog` on citealpha.com  

© Ocotillo Innovation Private Limited. Not investment advice.
