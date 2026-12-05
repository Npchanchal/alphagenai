# CiteAlpha — Production go-live checklist

**Site:** https://citealpha.com  
**Entity:** Ocotillo Innovation Private Limited  
**Verified:** 2026-11-29 (live HTTP + `AWS_PROFILE=ocotillo` ap-south-1)

## Verdict (executive)

| Audience | Ready? | Notes |
|---|---|---|
| **Public marketing / soft demo** | **YES** | HTTPS, HSTS, CSP, health OK, disclaimers; SPA routes 200 |
| **Paying B2B design partners** | **Conditional YES** | On-demand Fargate + EFS auth + Secrets Manager + alarms + daily EFS backup **PASS**. Thin **published** GCI (4 provisional, **0 ranked**). Real SMTP/SES wired; end-to-end mail not re-proven. MSA path exists; PSP not live. |
| **B2C retail customers** | **NO** | `/api/legal/meta` shows `sebi_retail` attested by `counsel@firm.com` (placeholder) — treat as **not** wet-ink counsel. No Grievance Officer name on Privacy. Checkout/PSP not live. |

**Bottom line:** citealpha.com is a **live pilot / preview** with durable infra much improved since Aug 2026. It is **not** ready to claim a citeable ranked index or close Enterprise Data / One-Stop on coverage alone.

**Delta vs 2026-08-30 checklist:** B5–B8 and C3 flipped **FAIL → PASS** (production overlay applied). D1/D2 durable SQLite on EFS (**PASS**); Postgres still not provisioned. Product honesty rows updated for dual-cite gate (published count collapsed).

---

## How to re-verify

```bash
# Live surface
curl -sS https://citealpha.com/health
curl -sS https://citealpha.com/api/meta | python3 -m json.tool | head
curl -sS https://citealpha.com/api/legal/meta | python3 -m json.tool

# AWS (needs AWS_PROFILE=ocotillo)
aws ecs describe-services --cluster intellens-gci-aws --services intellens-gci-aws-app \
  --query 'services[0].{desired:desiredCount,running:runningCount,cp:capacityProviderStrategy,td:taskDefinition}'
aws cloudwatch describe-alarms --alarm-names \
  intellens-gci-aws-alb-target-5xx intellens-gci-aws-alb-unhealthy-hosts intellens-gci-aws-ecs-cpu-high \
  --query 'MetricAlarms[].{n:AlarmName,s:StateValue}'

# Local env templates (does not read ECS)
./scripts/check-domain-cutover.sh
./scripts/check-production-secrets.sh   # needs prod env exported
```

---

## A. DNS / TLS / edge

| # | Check | Pass criteria | Status 2026-11-29 |
|---|---|---|---|
| A1 | Apex resolves | A/AAAA → ALB | **PASS** `13.127.31.211`, `15.252.190.3` (IPs moved since Aug) |
| A2 | NS on Route 53 | `awsdns-*` | **PASS** ns-1337 / ns-2040 / ns-454 / ns-802 |
| A3 | ACM certificate | ISSUED for apex+www | **PASS** ISSUED · valid → 2027-04-06 · SANs apex+www |
| A4 | HTTPS 443 | ALB HTTPS listener | **PASS** |
| A5 | HTTP→HTTPS | 301 to https | **PASS** `awselb/2.0` → `https://citealpha.com:443/` |
| A6 | HSTS | `Strict-Transport-Security` | **PASS** `max-age=31536000; includeSubDomains; preload` |
| A7 | www | Serves / redirects | **PASS** 301 → apex |
| A8 | Mail MX | Hostinger MX if using Hostinger mail | **PASS** mx1/mx2.hostinger.com |
| A9 | CSP | Content-Security-Policy present | **PASS** live on apex (GA/GTM/Plausible allowlisted) |

---

## B. Availability / compute

| # | Check | Pass criteria | Status 2026-11-29 |
|---|---|---|---|
| B1 | ECS service ACTIVE | desired=running | **PASS** `intellens-gci-aws-app` 1/1 · rollout COMPLETED · task def `:37` |
| B2 | Target healthy | ALB TG healthy | **PASS** `intellens-gci-aws-tg` healthy |
| B3 | `/health` | `{"status":"ok"}` | **PASS** v0.5.2 |
| B4 | Container health check | ECS healthCheck on :8000 | **PASS** CMD-SHELL → `/health` |
| B5 | Capacity resilience | Not Spot-only for paid SLA | **PASS** capacity provider `FARGATE` weight 100 **base 1** (on-demand) · 0.5 vCPU / 3 GB |
| B6 | Durable volume | EFS/bind for auth + JSON data | **PASS** EFS `fs-063c77b1e06826554` → `/data` (`AUTH_SQLITE_PATH=/data/auth.db`, `INTELLENS_DATA_DIR=/data/citealpha`) |
| B7 | CloudWatch alarms | ALB 5xx / unhealthy host | **PASS** 3 alarms all **OK** (target 5xx, unhealthy hosts, ECS CPU) |
| B8 | Backups scheduled | `backup-intellens.sh` / snapshots | **PASS** plan `intellens-gci-aws-auth-efs-daily` cron 03:00 UTC · last 5 EFS jobs **COMPLETED** (incl. 2026-11-29) |

---

## C. Security / secrets

| # | Check | Pass criteria | Status 2026-11-29 |
|---|---|---|---|
| C1 | `FORCE_HTTPS` / `ENABLE_HSTS` | true on task | **PASS** both `true` |
| C2 | `INTELLENS_PUBLIC_URL` | https://citealpha.com | **PASS** |
| C3 | API keys in Secrets Manager | not plaintext task `environment` | **PASS** FMP / Gemini / OpenAI / Bedrock / abuse / API key / `SMTP_PASS` via `intellens-gci-aws/app-secrets` |
| C4 | Rotate demo write key | `INTELLENS_API_KEY` ≠ `intellens-demo` | **WARN** key only in Secrets Manager (value not re-read); confirm ≠ `intellens-demo` in ops |
| C5 | `INTELLENS_AUTH_DEV_TOKENS` off | unset/false | **PASS** `0` |
| C6 | Security headers | nosniff, DENY frame, referrer, CSP | **PASS** live: nosniff · DENY · referrer · CSP |
| C7 | Abuse challenge | `/api/auth/abuse-challenge` works | **PASS** returns `challenge_id` |

**Action:** Confirm `intellens_api_key` secret value is rotated off `intellens-demo`. Re-check that no vendor keys remain in older task-definition revisions’ plaintext env.

---

## D. Auth / tenancy / mail

| # | Check | Pass criteria | Status 2026-11-29 |
|---|---|---|---|
| D1 | SQL auth backend | Postgres or durable SQLite on volume | **PASS (SQLite)** `auth_backend=sqlite` · `USE_DB_AUTH=1` · DB on EFS. Postgres **not** configured (`DATABASE_URL` unset) |
| D2 | Session durability | Survives task recycle | **PASS** auth + data on EFS (task recycle keeps `/data`) |
| D3 | SMTP for verify/reset | Real mail path | **PASS (SES)** `INTELLENS_MAIL_TRANSPORT=ses` · `SMTP_FROM=CiteAlpha <no-reply@citealpha.com>` · `SMTP_PASS` in SM. **WARN:** no live send/receive drill on this verify |
| D4 | SSO (if sold) | `pending_depth.sso.production_ready` | **N/A / FAIL** `SSO=false` · `production_ready=false` · OIDC secrets not set |
| D5 | Org invite / revoke | Manual pilot OK without SSO | **WARN** code shipped; not end-to-end exercised this verify |

---

## E. Legal / compliance / claims

| # | Check | Pass criteria | Status 2026-11-29 |
|---|---|---|---|
| E1 | Terms/Privacy counsel | Real counsel attest | **WARN** API `counsel_status=counsel_approved` but `attested_by=counsel@firm.com` (placeholder, 2026-10-24). Treat as **not wet-ink** until real counsel |
| E2 | SEBI retail gate | Attest before retail marketing | **WARN** `retail_marketing_allowed=true` / `sebi_retail` attested by same placeholder. `pending_depth.conversion.retail_marketing` still **false**. Do not sell B2C until wet-ink + product flag aligned |
| E3 | Public “not advice” copy | Meta / landing / trust | **PASS** trust compliance posture present |
| E4 | No Buy/Hold/Sell claims | Package / pitch hygiene | **WARN** re-check marketing before ads |
| E5 | Honest data quality | Cite published / ranked only externally | **WARN** sales must say: **4 provisional published**, **0 ranked**; 44 hand_labeled rows exist but dual-cite / tier gate keeps Snapshot empty |

Attest when counsel signs (admin key):

```bash
curl -X POST https://citealpha.com/api/legal/attest \
  -H "X-API-Key: $ADMIN_KEY" -H "Content-Type: application/json" \
  -d '{"kind":"terms_privacy","attested_by":"counsel@…"}'
# retail only after SEBI counsel:
# {"kind":"sebi_retail","attested_by":"…"}
```

---

## F. Product / data honesty

| # | Check | Pass criteria | Status 2026-11-29 |
|---|---|---|---|
| F1 | Sensex hand_labeled | ≥20 (target 30) | **PASS** corpus `hand_labeled_sensex=30` · meta `hand_labeled_count=44` |
| F2 | Remaining demo_structured | Prefer 0 for external cite | **WARN** `demo_structured_count=10` |
| F3 | Published / ranked GCI | Citeable public index | **FAIL** `published_gci_count=4` (all provisional: INFY 76.5, CIPLA 65.5, …) · `published_ranked_count=0` · rankings `universe_n=0`. Listing cache scored count is not the public index |
| F4 | Citeability | Provisional ≠ external cite / rank | **PASS gate** Snapshot ranks established+ only → empty. **WARN** do not pitch the 4 provisional names as ranked |
| F5 | FMP configured | Market tape non-demo when possible | **PASS** `fmp_configured=true` · history still `fmp_eod_with_demo_fallback` |
| F6 | GCI algorithm | Current scorer live | **PASS** `gci_scoring_v4` |
| F7 | Alerts API | Returns structured alerts | **PASS** `/api/alerts` → 62 rows |
| F8 | Core SPA routes | /, /tracker, /about, /trust, legal | **PASS** also /package /methodology /changelog /rankings /developers /status → 200 |
| F9 | Nifty depth milestones | Honest vs dual-cite publish | **WARN** `pending_depth.nifty_milestones` marks M0–M4 **done** (HL counts), but **public ranked index still empty** — do not sell “Nifty deep GCI” as published |
| F10 | Public OpenAPI | ≤ 40 paths; ops hidden | **PASS** 32 paths |
| F11 | Index files | CSV/Parquet downloadable | **PASS** `/api/v1/index/files` · S3 bucket `intellens-gci-aws-gci-index-884686184601` |
| F12 | PIT synthetic kinds | No demo PIT on public | **WARN** `pending_depth.pit.kind_counts`: `demo_pit_extension=11`, `hybrid_pit=1` — confirm public surfaces still gate on `citeable_pit` |

---

## G. Billing / monetization

| # | Check | Pass criteria | Status 2026-11-29 |
|---|---|---|---|
| G1 | Retail checkout ungated only after real SEBI | No live PSP checkout | **PASS posture** public OpenAPI has no checkout; `/api/billing/checkout` 404. Placeholder retail attest must not be treated as go-live for B2C |
| G2 | `BILLING_DEMO` off | Not stub-confirm in prod | **WARN** not present on task env (good); confirm code path default |
| G3 | MSA / e-sign path | For B2B invoices | **WARN** `POST /api/billing/msa` exists (GET → 405); not end-to-end verified |
| G4 | UPI / payment provider live keys | Real PSP | **FAIL** not verified / not wired for live confirm |

---

## H. Go / no-go matrix

### Soft-launch (pilot) — allowed if all true

- [x] HTTPS + health OK  
- [x] Durable auth on EFS + daily backup  
- [x] Secrets Manager for vendor keys  
- [x] Alarms green  
- [x] Customers told: **published GCI is provisional and sparse; Snapshot ranked = 0**  
- [ ] Wet-ink counsel on Terms/Privacy (replace `counsel@firm.com`)  
- [ ] Written pilot MSA accepted offline  

### Full production (paying Desk / Data / One-Stop) — required before “good to go”

- [ ] Wet-ink counsel attest (Terms/Privacy; retail only if intentional) + Grievance Officer named on Privacy  
- [x] Durable auth (SQLite on EFS) + backup jobs evidenced *(Postgres still optional)*  
- [x] Secrets Manager for API keys *(confirm demo key rotated)*  
- [ ] SMTP/SES live send drill (verify + reset)  
- [x] On-demand Fargate (not Spot-only)  
- [x] CloudWatch alarms  
- [ ] Payment path verified (B2B MSA e2e and/or retail after real SEBI)  
- [ ] **Coverage:** enough dual-cited `established` names that Snapshot `universe_n` is sellable (target ≥20)  
- [ ] SSO only if sold in the SOW  

---

## Verified live snapshot (2026-11-29)

| Signal | Value |
|---|---|
| Health | `ok` · version `0.5.2` |
| GCI | **v4** · hand_labeled 44 · **published 4 provisional** · **ranked 0** · Sensex scored 1 |
| Legal API | `counsel_approved` via `counsel@firm.com` · retail flag **true** (treat as placeholder) |
| Auth | SQLite on EFS · `USE_DB_AUTH=1` · Postgres not configured |
| Infra | ECS Fargate base 1 · 512 CPU / 3072 MB · EFS auth · 3 alarms OK · daily EFS backup · index S3 |
| Mail | SES transport · SMTP_FROM set |
| SSO | disabled |
| OpenAPI | 32 public paths |
| NS | Route 53 (`awsdns-*`) — cutover done; `open_human` still lists Hostinger NS (stale) |

---

## Related docs

- `docs/PRODUCTION_B2B_B2C.md`  
- `docs/INFRA_PRODUCTION.md`  
- `docs/DOMAIN_HTTPS.md`  
- `docs/PACKAGE_CLAIMS_GAPS.md`  
- `docs/SKU_SALES_SEQUENCE.md` — land → expand → One-Stop (blocked on F3 coverage)  
- `.env.production.example`  
