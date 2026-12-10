# 06 — Frontend UX

## Surfaces

| Page | File | Job |
|---|---|---|
| GCI Screener (`/tracker`) | `HomePage.tsx` | Universe table first; search/sort; alerts rail |
| Dossier | `CompanyDetailPage.tsx` | **Evidence-first**; sticky TOC; toast on review. The evidence table and promise-thread columns open on the latest period, with period and metric filters on the table. Promise threads are a heatmap: cumulative GCI, actual, revisions (expand for each step), opening guidance; latest year on the left. The thread chart reads older to newer, with the revision range as a bar and GCI on a 0–100 scale. A source click opens the filing beside the highlighted extract. Period documents and the period matrix stay latest period first. Link to Stock Management Dossier (`/companies/:id/management`) |
| Management dossier | `ManagementDossierPage.tsx` | Separate page: speaker tenure slices, delivery mix / range donuts, companion bars, revision + surprise lines, metric delivery, integrity patterns, diagnostics. Descriptive only — never a second GCI |
| Analyst Workbench (`/desk`) | `DeskPage.tsx` + `DeskConsole.tsx` | Sticky company + `?tab=` · **Console** = multi-pane GCI terminal |
| Guidance Labeling (`/labeling`) | `LabelingPage.tsx` + `LabelWorkbench` + `LabelingQueuePanel` | Dedicated hand-label desk; Desk `?tab=labeling` redirects here |
| Organisation GRIL (`/org/gril`) | `OrgGrilPage.tsx` | One desk page for taxonomy, formalisation, discovery/conditional queue, and GRIL measurement jobs |
| Filing Search (`/research`) | `ResearchPage.tsx` | Modes via `?tab=`; cite-only chat |
| Package / Help | `PackagePage`, `HelpPage` | Tours, glossary, source policy, and captures of the screener, search, evidence, and period documents |
| About / Trust | `AboutPage`, `TrustPage` | Company story · procurement posture |
| Nav | `NavMenu.tsx` | Jobs, left to right: GCI Screener · Research (Filing Search, CiteAlpha Analyst, Public Snapshot) · Workspace (Analyst Workbench, Disclosure Explorer, Financial Ninja, Holdings) · Pricing · Learn (Workflows, methodology, changelog, blog, help, FAQ, about, Trust, API, status, press). Pricing and Learn stay on working routes. FinOps is not in this nav (Products / footer only). Billing stays in the account menu. An admin bar (`AdminMenuBar`) sits under this nav only for an organisation owner, organisation admin, or platform role. |
| Top bar | `SessionMenu` + `GciMethodSelect` | Market, **GCI method** (desk/labeling/analytics seat), language, account. Method select is a **preview preference** (`preferences.gci_method`); Classic stays the published index. Non-Classic shows `GciMethodPreviewBanner` and overlays Screener / dossier header via Core bulk/detail. **Prefer this method** writes `preferred_gci_method` for CiteAlpha review. |
| Blog | `BlogIndexPage`, `BlogPostPage` | SEO research articles (`/blog`) |

## Next development

Role seats and the screens they open are specified in `docs/BRD_ROLES.md`, `docs/PRD_ROLES.md`, and `docs/TRD_ROLES.md`. The 28 Oct 2026 walk that fed them is `docs/PLAN_ROLE_UX.md`. Density, the year pivot, and the docked citation pane stay in `docs/prd/PRD_TERMINAL.md`. This page stays the map of what ships today.

## Design system

Full reference: [`docs/DESIGN_SYSTEM.md`](../DESIGN_SYSTEM.md) · living preview `/design-system` · kb [21-design-system](21-design-system.md). Extend tokens in `styles.css`; do not invent a parallel palette.

## Design rules (institutional)

1. One composition per viewport — not widget soup.
2. Brand **CiteAlpha** is a hero-level mark in the shell.
3. Fonts: Source Serif 4 + IBM Plex Sans (not Inter/Roboto defaults).
4. Paper/ink palette — no purple SaaS glow, no Buy/Hold chrome.
5. Cards only for interactive containers; prefer panels + typography.
6. Always show **level + confidence tier + as-of**; show Δ (MoM/QoQ/YoY/PoP) **only** when the series is citeable.
7. Quality badges always visible (Hand-labeled vs sample data).
8. SEBI-oriented disclaimer on GCI and vernacular surfaces.

## Crawler and answer-engine view

Every public route is prerendered with a real body (`scripts/prerender-seo.mjs` + `scripts/seo-shared.mjs`), so a crawler that runs no JavaScript reads the page. Dossiers with a published GCI are indexable, titled with GCI, tier and data date, and carry the evidence table with both filings. Unknown paths are a real 404 (`nginx.spa-routes.conf`). `llms-full.txt` lists the published levels at build. Standards: rule `seo-marketing`; checks: skill `citealpha-search-visibility`.

## Shared components

`EvidenceTable`, `ChangeChip`/`ChangeTriple`, `TabBar`, `CompanyPicker`, `QualityBadge`, `ScoreReveal`, `Toast`, `Skeleton`, `InfoTip`, `Disclaimer`, `CitationCard`, `SourceViewer` (citation click → highlighted document), `GciMethodSelect` / `GciMethodPreviewBanner` (desk method preview), `GciAlgorithmPicker` (Workbench; shares `gci_method` preference).

## API

Only via `lib/api.ts`. Styles: `styles.css` design tokens.

## Prompt for rebuilds

`docs/prompts/PROFESSIONAL_SITE_PROMPT.md`
