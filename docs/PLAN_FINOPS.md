# Plan — CiteAlpha FinOps

**Owner:** Ocotillo Innovation Private Limited  
**Canonical host:** `finops.citealpha.com`  
**PRD:** `docs/prd/PRD_FINOPS.md`

## Progress

| Date | Change |
|---|---|
| 2026-12-08 | **MVP app:** `services/finops.py` + `/api/finops/*` — Tally/Zoho sync upload, bank statements + match, Cash Centre, payouts + maker-checker, GST packs (no auto-file), lender consent/portal, kill switch. Feature `finops` on desk/enterprise/onestop (+ `finops_granted` on pilot). UI: `/finops/app` and siblings. |
| 2026-12-08 | Public FinOps site: `/finops` (+ modules, trust, pilot), host shell `FinOpsApp`, nginx `finops-host.conf`, ACM SAN + Route53 `finops.`, SEO/prerender/llms, Products + footer links. |

## Next

1. Native Tally desktop agent (binary) and Zoho OAuth against live APIs.  
2. Real payout rail / UPI instruction export.  
3. GSP/GSTN filing assist (still human-confirm).  
4. CA multi-client portal polish.

## Do not

- Rename GCI to FinOps or merge scoring into FinOps.  
- Auto-post to ledgers without human approval.  
- Change CiteAlpha brand asset files for FinOps chrome.
