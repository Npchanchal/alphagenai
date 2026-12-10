# PRD — CiteAlpha FinOps

**Product:** CiteAlpha FinOps · **Legal entity:** Ocotillo Innovation Private Limited  
**Public hosts:** `https://finops.citealpha.com` (canonical) · `https://citealpha.com/finops` (apex mirror)  
**Status:** Marketing + FinOps MVP app (connectors, cash, payouts, GST packs, lender portal)  
**Owners:** `services/finops.py`, `api/finops_routes.py`, `frontend/src/pages/finops/*`, `lib/finops.ts`, `nginx.finops-host.conf`  
**Related:** Architecture diagram (Cash Command Centre stack) · sister product GCI on citealpha.com

---

## Prime requirement — what the visitor learns in one glance

An owner or CA opens FinOps to learn whether Ocotillo’s operating-finance product fits their books — not to confuse it with the Guidance Credibility Index. The first viewport names **CiteAlpha FinOps**, states that it sits on Tally / Zoho / banks without replacing the ledger, and offers one primary action: request a pilot. Sister-product copy points to citealpha.com for GCI.

### Surfaces that ship now

| Route (apex) | Route (finops host) | Job |
|---|---|---|
| `/finops` | `/` | Home — promise, modules preview, connect list, journeys, pilot form |
| `/finops/modules` | `/modules` | Full module + AI layer map |
| `/finops/trust` | `/trust` | Consent, encryption, audit, maker-checker, kill switch, residency, out of scope |
| `/finops/pilot` | `/pilot` | Dedicated pilot intake (`PilotRequestForm` source `finops-pilot`) |
| `/finops/app` | `/app` | Live Cash Command Centre (feature `finops`) |
| `/finops/connectors` | `/connectors` | Tally / Zoho register + bank statement + match accept |
| `/finops/approvals` | `/approvals` | HITL queue (payments, GST packs, lender shares) |
| `/finops/payouts` | `/payouts` | Payout drafts → approval → sent status |
| `/finops/gst` | `/gst` | ITC mismatch resolve + filing pack (human files on portal) |
| `/finops/lender` | `/lender` | Consent + share pack; read-only portal via token |

Canonical URLs always use `https://finops.citealpha.com/…`. Apex `/finops` pages set the same canonical.

### What does **not** ship yet

- Native Tally desktop agent binary / Zoho OAuth live against GSTN production  
- Autonomous payments or GST filing without human confirm  
- Credit underwriting / loan decisioning

---

## Users

| Persona | Job on the site |
|---|---|
| Business owner / CFO | Understand FinOps vs GCI; request a pilot |
| Accountant / CA | See modules (recon, GST, close) and trust controls |
| Lender (curious) | Read that the portal is consented read-only — not built yet |
| Desk / GCI visitor | Reach FinOps from `/products` or footer without leaving CiteAlpha chrome on apex |

---

## Requirements

**FO-R1.** Every FinOps page names Ocotillo Innovation Private Limited as owner and CiteAlpha FinOps as the product.  
**FO-R2.** AI copy always says propose / draft; humans approve writes.  
**FO-R3.** No Buy / Hold / Sell; no claim that FinOps replaces Tally or decides credit.  
**FO-R4.** Pilot form reuses `PilotRequestForm` / `postPilotRequest` (no second intake stack).  
**FO-R5.** `finops.citealpha.com` serves FinOps shell (nginx Host + `FinOpsApp`); unknown paths 404.  
**FO-R6.** ACM includes `finops.citealpha.com`; Route53 A alias points at the same ALB as apex.  
**FO-R7.** Brand logo asset files are unchanged (`brand-assets`).

---

## Module map (product promise — build later)

Cash Command Centre · Collections · Payables · Bank reconciliation · GST & ITC · Month-end close · Approvals · RBAC; AI: OCR, entity resolution, matching, forecast, anomaly, recommendations, HITL, audit. Trust pillar: consent, encryption, audit, maker-checker, kill switch, model monitoring, India residency.

---

## MVP phases (connectors)

| Phase | Ships |
|---|---|
| **Now** | Public site, SEO, pilot, DNS/TLS |
| **MVP** | Tally connector + bank statement upload + Cash Centre + recon + AR aging + AP OCR draft + approvals (web) + audit |
| **v1.1** | Zoho, WhatsApp approvals, GST 2B mismatch, CA portal |
| **v1.2** | Payout rails, maker-checker thresholds, 30/90 forecast |
| **v2** | Lender portal, Busy/SAP, mobile, advanced anomaly |

---

## Acceptance (this build)

1. `https://citealpha.com/finops` renders FinOps home with pilot CTA.  
2. After deploy + terraform apply, `https://finops.citealpha.com/` serves FinOps (not GCI landing).  
3. `nginx -t` passes with `finops-host.conf` included.  
4. `test_seo_crawl_surface` includes `finops` in the spa map and FinOps host wiring.  
5. Crawler body for `/finops` contains “CiteAlpha FinOps” and Ocotillo.
