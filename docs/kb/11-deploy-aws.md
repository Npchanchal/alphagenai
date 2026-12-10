# 11 — Deploy & AWS

## Local

```bash
docker compose up --build -d
# API :8000 · web :8080 (or Vite :5173 in dev)
curl -sf http://127.0.0.1:8000/health
```

## AWS

- Stack: `deploy/aws/` (ECS Fargate **ARM64 on-demand**, 1 task + ECR + **ALB** + EFS). ~$40/mo — see `docs/AWS_COST.md`.
- `cpu_architecture` in `terraform.tfvars` drives the image platform; the deploy script pushes images before `terraform apply`.
- Scripts: `aws-deploy.sh`, `aws-app-url.sh`, `aws-idle.sh`, `aws-wake.sh`.
- Region default historically `ap-south-1`.
- **Credentials:** run with `AWS_PROFILE=ocotillo` (account 884686184601, see `deploy/aws/OPERATOR_OCOTILLO.md`). The `default` profile's key is invalid (`InvalidClientTokenId`).
- **Static review URL:** ALB DNS via `./scripts/aws-app-url.sh`.
- Package claims audit: `docs/PACKAGE_CLAIMS_GAPS.md`.
- Cost notes: `docs/AWS_COST.md`; procedure: `docs/AWS_DEPLOYMENT.md`.

## CiteAlpha Analyst settings on AWS

| Env | Default | Notes |
|---|---|---|
| `ANALYST_MONITORS` | on | New-filing Monitors after each refresh |
| `ANALYST_LLM` | off | Optional model summary (still verified per sentence) |
| `ANALYST_EVENT_FILINGS` | off | NSE event announcements for the India event Skills. Not wired in `main.tf`; add to the task environment to turn on |
| `PUBLIC_API_RPM` | 60 | Per-key limit on `/api/v1` + `/api/mcp`. Not wired in `main.tf` |
| `RADAR_DIGEST` | — | No effect since 2026-10-17 (digest and webhooks moved to CiteAlpha Analyst); still set by `main.tf` |
| `INTELLENS_GUIDANCE_REVIEW` | **0 on API task** · **1 on worker** | Overnight review + archive cron starve the single Uvicorn worker (ALB latency >50s). Dedicated ECS service `intellens-gci-aws-worker` runs `python -m app.jobs.pipeline_worker`. |
| `INTELLENS_INDIA_COVERAGE` / `US` | **0 on API task** · **1 on worker** | Same reason — walks run on the worker task that shares the EFS data volume. |
| `META_CACHE_SECONDS` | 300 | Homepage meta payload cache; rebuild is expensive on one worker. |
| `INTELLENS_GRIL` | 1 | Needed GRIL gate (non-relevant / conditional / personal-governance). |
| `INTELLENS_GRIL_EXTENDED` | 1 | Direct/Indirect, formula links, §5 metrics, Discovery annotate (does not flip published Integrity). |

Analyst stores (`analyst_*.json`, `analyst_house_style/`, `analyst_uploads/`) live under `INTELLENS_DATA_DIR` on EFS. Team accounts in `protected_users.json` are re-applied on every start and open on India once per `universe.version`.

## Filing archive (S3)

`deploy/aws/filing_archive.tf` (on with `enable_filing_archive` in the production overlay) creates three private buckets in `ap-south-1`, SSE-S3, public access blocked:

| Exchange | Bucket | Holds |
|---|---|---|
| NSE | `intellens-gci-aws-filings-nse-884686184601` | NSE-hosted files and other Indian issuer filings |
| BSE | `intellens-gci-aws-filings-bse-884686184601` | BSE-hosted files and BSE-only issuers |
| Other markets | `intellens-gci-aws-filings-intl-884686184601` | SEC exhibits and every non-India market |

Keys: `text/<company>/<doc_type>/<date>_<hash16>.txt` (extracted body) and `raw/…/<date>_<sha16>.pdf|html` (file as served). Object metadata carries `doc-id`, `source-url`, `filing-date`, `public-available-at`, `content-sha256`. The task gets `INTELLENS_FILING_S3_NSE|BSE|INTL`.

Filing reads use gpt-oss-120b (`INTELLENS_DISCLOSURE_MODEL=openai.gpt-oss-120b-1:0`) on Bedrock in `ap-south-1`. Preferred auth is the ECS task role (`deploy/aws/bedrock.tf`: `Converse` + `InvokeModel`). An optional runtime key `AWS_BEARER_TOKEN_BEDROCK` in Secrets Manager (`bedrock_api_key`) overrides IAM when set and valid. Research embeddings use Amazon Titan (`amazon.titan-embed-text-v2:0`). Web search for new issuer links stays on Gemini when the process provider is not `bedrock`. India extract is on (`INTELLENS_INDIA_COVERAGE_EXTRACT=1`). A missing volume text file is read back from the NSE or BSE bucket.

Daily on AWS (`INTELLENS_GUIDANCE_REVIEW=1` on the **worker** task, not the API): `python -m app.jobs.pipeline_worker` runs `jobs/guidance_review.serve()` — India + US coverage walks, S3 filing archive, one-market guidance review, sleep until 02:30 IST — plus a side thread that POSTs `/api/ingest/refresh` every `INTELLENS_REFRESH_HOURS`. A separate archive timer also copies every `INTELLENS_FILING_ARCHIVE_INTERVAL_SEC` (production `7200`, two hours) so a long India walk does not leave a backlog until the next morning. Manual: `/admin?section=filings` (system.ops) or `python -m app.jobs.archive_filings [--dry-run] [--limit N]`. The admin page shows last walk and S3 status (lookback reached, budgets, pending, last upload).

## Mail (SES)

Product mail uses Amazon SES in `ap-south-1` (`deploy/aws/ses.tf`). The task role calls `ses:SendEmail`. `INTELLENS_MAIL_TRANSPORT=ses` and `SMTP_FROM` are set when the domain is managed and `smtp_host` is empty. An `SMTP_HOST` still wins, for a staging inbox.

Hostinger keeps the apex MX. SES adds three Easy DKIM CNAMEs, an MX and SPF on `ses.citealpha.com`, and `include:amazonses.com` on the apex SPF. `sales@citealpha.com` is covered by the domain. `contact@ocotilloinnovation.com` gets a one-time SES verification message until the account is out of the sandbox. Pilot requests go to `PILOT_REQUEST_TO` (default those two addresses).

At this volume SES is about $0.10 per 1,000 messages. It does not change the ~$40/month stack.

## Rules

- Do not force-push or destroy infra unless explicitly requested.
- After web/API image push, wait for ECS stable before claiming live.
- Verify `/health`, `/api/meta`, and UI asset hash when checking deploys.

## Idle / wake

Use idle/wake scripts to control cost on non-prod; document URL changes if EIP/ALB shifts.
