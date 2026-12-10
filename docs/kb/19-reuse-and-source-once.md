# 19 — Reuse what exists; read a source once

Standing rule for every change. Owners below are the only implementation. A stored filing, extract, listing, or score is reused. The network or the model runs only for a URL or chunk the store does not have.

Rules: `reuse-before-add`, `source-once`. Skill: `citealpha-reuse-sources`.

## Before adding a module, route, page, or fetch

1. Search this table and the progress logs in `docs/PLAN_WORLDCLASS_GCI.md` §7, `docs/PLAN_CITEALPHA_ANALYST.md` §11, and `docs/PLAN_WHITESPACE.md` §8.
2. Extend the owner. Add a new file only when the owner cannot express the case, and add a row here in the same change.
3. Call the lookup. Do not open a second client for NSE, BSE, EDGAR, issuer sites, FMP, Gemini, or Bedrock (`llm_client` serves both model providers).

The browser does not call those hosts. UI goes through `frontend/src/lib/api.ts`.

## Owners

| Job | Owner | Store / skip |
|---|---|---|
| Filing bytes, any market | `app/data/doc_store.py` | `find_by_url` (`url_key`), `find_by_hash`, `stored_preview`, `upsert_document` (same hash + company returns the row). Lookups are indexed in memory; do not scan `list_documents` for a URL. Body over 4,000 chars in `doc_text/<hash>.txt`; file as served in `doc_raw/<raw_sha256>` with `public_available_at` |
| Filing copy in S3 + admin archive browser | `services/filing_archive.py`, `jobs/archive_filings.py`, `/admin?section=filings` | Copies stored text and `doc_raw/` to one bucket per exchange (NSE, BSE, other markets) after the daily walks. `filing_archive.json` ledger: a `doc_id` already copied is not uploaded again. Never fetches a source host |
| India exchange + issuer filings | `services/exchange_filings.py` | `ingest_company_urls` records `already_stored` and does not GET |
| SEC results releases | `services/sec_filings.py` | `ingest_company` skips exhibit URLs already stored |
| Disclosure model read (48k) | `services/disclosures.py` | `{INTELLENS_DATA_DIR}/disclosures/{id}.json`. `read_documents` skips known chunk keys; a file fully read at 12k is not read again |
| Guidance extract (12k) | `services/extract_pipeline.py` | `llm_extract_ledger.json` `seen` map. Failed calls are retried; successes are not |
| Match, score | `services/matching.py`, `services/gci_scoring.py` | Pure. No HTTP. Lists read `data/gci_score_cache.py` `load_cache`. GCI Core v2.4 shadow is `compute_core_detail` in the same file; GCI Integrity shadow is `compute_integrity_detail` (`gci_integrity_v1`) in the same file — not a second scorer module. Plan: `docs/PLAN_GCI_INTEGRITY.md` |
| GRIL relevance (not the GCI scorer) | `services/gril.py` + `feature_flags.gril_core_enabled` / `gril_extended_enabled`; Core gates in `score_policy.core_route`; optional annotate + narrative in `disclosures`; Discovery prompts via `labeling_queue` kind `taxonomy_discovery` | Needed gate default on. Extended (formula link, Direct/Indirect, narrative, triggers, Qual track, Discovery draft, extra metrics) off until `INTELLENS_GRIL_EXTENDED=1`. Never a second classifier module. Plan: `docs/PLAN_GRIL.md` |
| GRIL taxonomy / formalisation / ops governance | `data/metric_catalog.py` (formalisation fields, `TAXONOMY_VERSION`); `services/taxonomy_governance.py`; jobs `taxonomy_governance`, `gril_eval`, `gril_ops`; `/api/taxonomy/*` | Extends the catalog — no parallel taxonomy store. Formula sign-off, quarterly review, 8q retirement, retro-identify stay out of published GCI unless change control. Qual 80/20: `QUAL_COMPOSITE_PUBLISH_APPROVED` in `gci_scoring` (True; Keystone still shadow until `CORE_ENGINE_APPROVED`) |
| GRIL ops UI (Admin System) | `services/gril_jobs.py`; `/api/admin/portal/gril/jobs`; Admin Portal `?section=system#gril-ops` | In-process runners for the five CLI jobs; not a second job framework |
| Pipeline / cron observability (super) | `services/pipeline_runs.py` + `admin_portal.system_status`; Admin `/admin?section=system`; `AdminPipelineStatus.tsx` | Live progress in `pipeline_progress.json`, finished runs in `pipeline_runs.json` on `INTELLENS_DATA_DIR`. Written by India/US coverage, guidance review, filing archive, GCI refresh, and `POST /api/ops/pipeline/daily`. Not a sibling Pipeline page |
| Organisation GRIL page | `OrgGrilPage.tsx` at `/org/gril`; links from Organisation menu, Workspace nav, Labeling | Single desk surface for taxonomy status, formalisation sign-off, discovery queue, and ops runners |
| Off-nav route map (admin) | `lib/offNavRoutes.ts` + `OrgRoutesPage.tsx` at `/org/routes`; Organisation admin bar → Surfaces | Catalog of App routes not in the primary top nav; org owner/admin or platform admin only |
| Core routes, reason codes | `services/score_policy.py` (`core_route`, `CORE_REASON_CODES`) | Pure |
| Market disclosure profile | `data/markets.py` (`GCI_CORE_PROFILES`, `core_publication_status`, `company_market_id`) | Static; extend the profile, not a new market table |
| Calculation snapshots | `services/score_ledger.py` (`snapshot_payload`, `replay_snapshot`) | `calc_snapshots/<sha256>.json` beside the ledger; content-addressed, written once |
| GCI Core Qual branch | `services/commitments.py` (`qual_family`) → `gci_scoring.core_qual_branch` | Reads accepted rows via `commitment_store.list_commitments`. Shadow only; never written into the published GCI. The Commitment Delivery companion calls `core_qual_branch`; no second commitment scorer |
| GCI method lab | `gci_scoring` lab section (`LAB_METHODS`, `lab_run`, `lab_behaviour`) + Workbench `MethodLabPanel` | Research only; never feeds a published GCI. A new candidate method is a `LAB_METHODS` entry and a `lab_row_score` branch, not a new module or page. Inputs come from `core_inputs` |
| Core inputs | `jobs/validation_gates.core_inputs` | The one place that gathers outcomes, market, FY end, flags, commitments and stored `public_available_at` for `compute_core_detail` (routes, gate 8, ledger, publication). Reads the store; never fetches |
| Companion indexes, record diagnostics | `services/guidance_profile.py` (`companion_indexes`, `guidance_diagnostics`) | Pure; never feed the GCI. Add a new describe-the-record measure here, not in a new module |
| Stock Management Dossier | `guidance_profile.management_dossier` · `parse_speaker` / `speaker_records` / `director_group_score` · `repository.get_company_management_dossier` · `GET /api/companies/{id}/management` · `/companies/:id/management` (`ManagementDossierPage`) | Extends the profile owner. Position catalog → member + group delivery readings, companions, charts, diagnosis. Never feeds GCI. Link from company dossier — not a second scorer |
| Same-day statement precedence | `services/disclosures.statement_precedence` | Applied in `reconcile`; conflicts queue through `labeling_queue.sync_reconcile_findings` |
| Release gates, publication requests, sign-offs | `jobs/validation_gates.core_release_gates`; `services/score_ledger` (`request_publication`, `decide_publication`, `record_signoff`) | Events on `data/audit_log.py`; no second event store |
| Coverage sentence | `services/coverage.py`, `india_coverage.py`, `us_coverage.py` | `coverage_status.json`. One status per scrip |
| India / world lists | `data/india_listings.py`, `data/us_listings.py` (every market outside India: `world_universe`, `find_world_listing`), `jobs/refresh_index_lists.py` (`--india`: NSE master, Nifty 50 / Bank, AMFI size rank) | `data/listings/{nse_equity,bse_equity,nifty500,nse_indexes,amfi_mcap}.json`, `data/listings/{us,gb,jp,hk,cn,eu,sg,au,kr,br,ca}_equity.json`. Refresh refuses a short file and keeps the previous one. BSE's APIs refuse scripts; `bse_equity.json` is not refreshed by the job |
| Quote check | `services/source_verify.py` | Reads stored text. At most once per 24h when `INTELLENS_VERIFY_SOURCES=1` |
| Commitments (not GCI) | `services/commitments.py`, `commitment_store.py`, `commitment_extract.py`, `commitment_monitor.py` | `commitments.json`. Types `personal` and `governance` (GRIL) stay on the record and never enter `qual_family` |
| Holdings look-through | `services/holdings.py` | Org file under `holdings/`. Reads `gci_score_cache` and the Commitment Record. Does not write a score. The saved file keeps the delivery tilt and the scheme change, and the page reloads that file. |
| Financial Ninja | `services/ninja.py`, `api/ninja_routes.py` | Worksheets from desk inputs, saved on the organisation file. Org-scoped layer notes and a five-question desk sheet per layer. Counts of the published delivery record. The company page shows cited quotes only, with no sheet level. Does not write a GCI. |
| Excel add-in (`=CITEALPHA.GCI`) | `services/agent/public_api.sheet_levels`, `GET /api/v1/sheet` in `api/connector_routes.py`, `frontend/public/office/` | Reads the dossier payload and `score_ledger.levels_as_of`. Does not compute or cache a GCI on the server |
| Analyst model on a project | `services/agent/projects.py` | The analyst's figure, assumptions, sources, and what was not found. Does not write a GCI. |
| Analyst skills, runs, exports | `services/agent/*`, `app/skills/*.json`, `api/analyst_routes.py` | Runs, projects, monitors, uploads, house style, destinations under the data dir |
| Export Standard v1.5 Facts pack | `services/agent/export_standard.py` via `exports.to_xlsx` | results_prep layout 1.5; plan `docs/PLAN_EXPORT_STANDARD.md` |
| Event filings | `services/event_filings.py` | Flag `ANALYST_EVENT_FILINGS` |
| Hand-label UI | `/labeling` (board) · `/labeling/:companyId` (AI review) · `/labeling/:companyId/hand` · `LabelingPage` · `LabelingCompanyPage` · `LabelingHandPage` · `LabelingBoard` · `LabelWorkbench` · `LabelingCrumbs` · `services/labeling.board` · `list_ai_candidates` / `promote_candidate` | Desk `?tab=labeling` redirects; `?company=` redirects to `/labeling/:id`. One stage per URL; do not stack board + candidates on one page. AI matrix reads `disclosures.load_extracts` — not Desk `pending_extracts`. Workflow: `docs/labeling/WORKFLOW.md` |
| Filing Search / chat | Research terminal (`/research`) | Not a second search stack |
| Sights pages that remain | `services/sights.py` | Themes, street, field, grid, deep dive, fundamentals. Flags: `SIGHTS`, `SIGHTS_DEEP_DIVE`, `SIGHTS_GRID`, `SIGHTS_WEB_ASSIST` |
| Prices (never in the GCI) | `services/fmp_client.py` | Optional EOD only |
| Shared JSON writes | `app/data/store_lock.py` | Documents, coverage, extracts, ledger, dataset saves. Network and model calls stay outside the lock |
| Product mail | `services/mailer.py` | SMTP if `SMTP_HOST` is set, otherwise SES when `INTELLENS_MAIL_TRANSPORT=ses`. Pilot intake notifies from `services/pilot_request.py`. The recorded-owner invite is `orgs.invite_recorded_owner` (same `create_invite` token) |
| Delivery alerts (email, SMS, browser push, daily and weekly notes) | `services/notifications.py` | Subscriptions, phone tokens, schedules, and the outbox in `{data_dir}/notifications.json`. Email goes through `mailer.py`. SMS is `services/sms.py`. Browser push is `services/web_push.py`. iOS and Android tokens go through `services/device_push.py`. Domain writes call `note_ledger`, `note_filing`, `note_guidance`, `note_commitment`. Daily and weekly notes are `queue_due_digests` on the same dispatch job. Not a second Radar feed: the screener rail stays `repository.list_alerts`, and Analyst monitors stay the skill-memo path. PRD: `docs/prd/PRD_ALERTS.md` |
| Pilot intake → HubSpot CRM | `services/pilot_request.py` + `services/hubspot_crm.py`; embeds `HubSpotFormEmbed` + `lib/hubspotForms.ts` | Native `/pilot` form is the owner. CRM sync only when `HUBSPOT_PRIVATE_APP_TOKEN` is set (sales contact upsert — no marketing list enroll). Research Brief / Desk Demo are opt-in HubSpot forms, not a second pilot intake |
| HubSpot / Apollo MCP (Cursor agents) | Official remotes in `.cursor/mcp.json` → `https://mcp.hubspot.com`, `https://mcp.apollo.io/mcp` | Do not add a second local HubSpot or Apollo MCP server. HubSpot needs MCP Connector OAuth client env; Apollo uses OAuth (or master `APOLLO_API_KEY`). Setup: `docs/MARKETING_PLAN.md` §11 · `.env.mcp.example` |
| CiteAlpha FinOps (sister product) | `services/finops.py`, `api/finops_routes.py`, `pages/finops/*`, `lib/finops.ts`, `nginx.finops-host.conf` | Org-scoped JSON under `{data_dir}/finops/`. Feature `finops`. Reuse `PilotRequestForm` for intake. Connector sync is upload/snapshot — no second document store. Canonical host `finops.citealpha.com`. Plan: `docs/PLAN_FINOPS.md` |

## Ledgers that already throttle a refetch

| File | Window |
|---|---|
| `filing_fetch_budget.json` | Daily filing fetch and discovery caps |
| `web_search_ledger.json` | Per company, every 30 days |
| `ir_crawl_ledger.json` | Per company, every 30 days |
| `llm_extract_ledger.json` | Chunk seen, plus the UTC-day model cap |
| `disclosures/{id}.json` | Chunk of that filing already read |

## Already shipped — do not add a second copy

From `docs/PLAN_CITEALPHA_ANALYST.md` §11 (through 2026-10-17): verifier, skills, monitors, projects, uploads, exports, digest, event skills, org API keys, public API, MCP, destinations, house style. UI is `/analyst` and `/analyst` settings.

Merged the same day, redirects or `410` + `moved_to`:

| Retired | Use |
|---|---|
| `/sights/search`, `/sights/ask`, `/sights/boards` | `/research` |
| `/sights/agents`, `/sights/export` | `/analyst` |
| `/api/radar/digest/*`, `/api/radar/webhooks` | Analyst digest and destinations |
| Desk Agents, Cite Export, Notify Hooks | `services/agent/` |

From `docs/PLAN_WORLDCLASS_GCI.md` §7: W1 (citeable PIT only, tiers, ledger, changelog) is done. Later rows shipped dual citation, labeling governance, source verify, copy sweep, OpenAPI allowlist, and the index files. Read §7 before starting a workstream id.

Filing walk (India Nifty 500, US S&P 500, FY22 extracts kept): `docs/kb/18-filing-walk.md`.

## Planned leftovers — extend the owner

| Leftover | Extend |
|---|---|
| Postgres + pgvector for analyst stores | `services/agent/run_store.py` and the JSON stores named in kb 17. Not a second runtime |
| Commitment panel on the dossier | `commitment_store` readers. The panel does not enter `gci_scoring` |
| Sensex commitment review (A1 exit) | Reviewer actions on `api/analyst_routes.py`. Not a new extractor |
| W2 labeling depth | `citealpha-guidance-review` on stored filings. Do not refetch a `url_key` hit |

## When a second read is the right call

- No `url_key` and no content hash in `doc_store`.
- Chunk key missing from the disclosure file and from `llm_extract_ledger.json`.
- The matching ledger says the refresh window has elapsed (web search, IR crawl, nightly verify, index-list job).
- Tests pass `fixture_text` or a stub `fetch` and never hit the network.
