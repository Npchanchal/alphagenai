# CiteAlpha Design System

Canonical UI/UX reference for **citealpha.com**. Agents and humans extend this system; they do not invent parallel palettes, type stacks, or chrome.

**Living preview:** `/design-system` (noindex) · **Tokens:** `frontend/src/styles.css` `:root` · **Fonts:** `frontend/src/fonts.css` · **Surface map:** `docs/kb/06-frontend-ux.md` · **Copy:** rule `public-copy-voice` · **Scores:** rule `index-integrity`

---

## 1. Product north star

CiteAlpha is institutional research infrastructure for Indian equity desks. The hero metric is the **Guidance Credibility Index (GCI)** — management guidance vs delivery, with a filing behind every point.

| We are | We are not |
|---|---|
| Evidence-first index + workbench | Price terminal, sentiment dashboard, or AI chat toy |
| Calm, dense, citable | Glow-fintech, purple SaaS, cream brochure, broadsheet clone |
| Factual research | Buy / Hold / Sell advice |

**Pitch line (do not dilute):** Keep your market terminal for prices; use CiteAlpha for **guidance delivery**.

**Brand lead on public surfaces:** **GCI by CiteAlpha**. Legal entity: Ocotillo Innovation Private Limited.

---

## 2. Design principles

1. **One composition per viewport** — one job, one hierarchy. Not widget soup.
2. **Brand is structural** — CiteAlpha (or GCI by CiteAlpha) is a hero-level signal in the shell; product area names are clear but secondary.
3. **Evidence before chrome** — a dated, dual-cited number beats ten panels. Guests see ≤ 6 dossier panels.
4. **Honesty over polish** — hand-labeled vs sample data, confidence tier, and “Data as of” always travel with a score. Never invent actuals or synthetic Δ.
5. **Cards are a last resort** — prefer panels, rules, and typography. Cards only when they bound an interaction.
6. **Desktop-first density, mobile-usable** — wide tables scroll; header + record remain readable at 390 px.
7. **Motion for presence** — 2–3 intentional transitions (panel enter, score reveal, nav active). No noise.
8. **Plain finance English** — write like a results release. Canonical surface names only (see §12).

---

## 3. Visual direction

**India-research palette:** deep ink + restrained teal + warm paper ground. Subtle paper texture via layered gradients on `body` — not flat white, not neon.

### Avoid (hard)

- Purple-on-white / indigo SaaS gradients  
- Warm cream + terracotta brochure  
- Broadsheet / newspaper clone (hairline-only, zero radius, dense columns as the whole brand)  
- Dark-mode-by-default  
- Glow, emoji chrome, pill spam, multi-layer shadows  
- Competitor product names in UI chrome  

### Atmosphere

```text
bg (#e8ebe6) + soft teal radial + soft warn radial + 4px paper hatch
panels sit slightly raised (#f7f8f5 / #fcfdfb) with 1px line, soft shadow
```

---

## 4. Design tokens

Source of truth: `:root` in `frontend/src/styles.css`. Prefer tokens over raw hex in new CSS.

### Color

| Token | Value | Use |
|---|---|---|
| `--bg` | `#e8ebe6` | App ground |
| `--bg-deep` | `#dfe4dc` | Deeper ground / wash |
| `--ink` | `#0e1a16` | Primary text |
| `--muted` | `#4a5852` | Secondary text |
| `--panel` | `#f7f8f5` | Panel fill |
| `--panel-raised` | `#fcfdfb` | Sticky headers, raised strips |
| `--line` | `#c5cdc6` | Default border |
| `--line-strong` | `#9aaba2` | Stronger rules |
| `--accent` | `#0b6b5f` | Links, focus, CTAs, established tier |
| `--accent-hover` | `#08554c` | Hover on accent |
| `--accent-soft` | `#d4e8e4` | Soft accent wash / row hover |
| `--good` / `--good-soft` | teal family | Met / beat / deep tier / positive Δ |
| `--warn` / `--warn-soft` | `#8a5a12` / `#f3e6d0` | Sample data, caution, experimental |
| `--bad` / `--bad-soft` | `#8b2e2e` / `#f0d8d8` | Miss / negative Δ / destructive |

Semantic mapping for **scores**: `.score.good` · `.score.warn` · `.score.bad` (via `scoreClass()`).

### Typography

| Token | Stack | Role |
|---|---|---|
| `--serif` | Source Serif 4 (+ Capsize fallbacks) | Brand, `h1–h3`, large GCI reveal |
| `--sans` | IBM Plex Sans (+ Capsize fallbacks) | UI, tables, body |
| `--mono` | IBM Plex Mono | Filings hashes, IDs (Workbench), code |

**Never** ship Inter / Roboto / Arial / system-ui as the primary stack.

| Role | Spec |
|---|---|
| Display / page title | Serif · `clamp(28px, 3.5vw, 40px)` · weight 600 · tracking −0.02em |
| Section (`h2`) | Serif · 22px · 600 |
| Subsection (`h3`) | Serif · 17px · 600 |
| Body | Sans · 15px · line ~1.55 |
| Lede | Sans · 15px · max-width 62ch |
| Kicker | Sans · 11px · 600 · uppercase · 0.12em · accent |
| Table header | Sans · 11px · 600 · uppercase · muted |
| Meta / caption | Sans · 12–13px · muted |
| GCI reveal (lg) | Serif · `clamp(36px, 5vw, 48px)` · 600 · tabular |
| Chip / badge | Sans · 10–12px · 600–700 · uppercase where status |

### Spacing

Use the 4 px scale. Prefer tokens over magic numbers in new work.

| Token | px |
|---|---|
| `--space-1` | 4 |
| `--space-2` | 8 |
| `--space-3` | 12 |
| `--space-4` | 16 |
| `--space-5` | 20 |
| `--space-6` | 24 |
| `--space-7` | 32 |
| `--space-8` | 40 |
| `--space-9` | 48 |
| `--space-10` | 64 |

**Rhythm defaults:** panel padding 20–22px · panel stack gap 16px · workbench gap 20px · dossier hero gap 24px.

### Radius & elevation

| Token | Value | Use |
|---|---|---|
| `--radius-sm` | 6px | Compact controls |
| `--radius` | 10px | Buttons, panels, badges |
| `--radius-lg` | 14px | Large shells |
| `--shadow-soft` | `0 1px 0 rgba(14,26,22,0.04)` | Panels |
| `--shadow-float` | soft ink 8% | Sheets / drawers |
| `--ease` | `cubic-bezier(0.22, 1, 0.36, 1)` | All intentional motion |
| `--header-h` | 56px | Sticky offset |

### Z-index

| Token | Value | Layer |
|---|---|---|
| `--z-base` | 1 | Sticky table heads inside panels |
| `--z-sticky` | 20 | Sticky TOC / pickers |
| `--z-header` | 40 | App header |
| `--z-dropdown` | 50 | Menus, command palette |
| `--z-toast` | 60 | Toasts |
| `--z-modal` | 70 | Modals / source viewer |

---

## 5. Layout shells

### App shell

- Skip link → `#main`
- Top bar: brand · market · GCI method (seat) · language · account  
- Primary nav: jobs left → right (GCI Screener · Research · Workspace · Pricing · Learn)  
- Admin bar only for org owner/admin or platform role  
- `<main class="app-main">` · `SiteFooter`

Working routes (command palette enabled): `/tracker`, `/companies/*`, `/research`, `/analyst`, `/rankings`, `/desk`, `/labeling`, `/sights`, `/ninja`, `/holdings`.

### Page anatomy (marketing / learn)

```
.page
  .page-kicker     → entity or product line
  h1               → one job
  .lede.muted      → one supporting sentence
  .panel…          → one purpose each
```

### Workbench anatomy

```
.workbench
  .workbench-main  → primary table / evidence
  .workbench-rail  → sticky alerts / filters (drops below on ≤960px)
```

### Content width

| Surface | Width |
|---|---|
| Screener / Desk / Research | fluid up to shell max (~1320px) |
| Learn / methodology / about | comfortable reading; lede ≤ 62ch |
| Dossier | full workbench; evidence table scrolls |

---

## 6. Components (recipes)

Use existing class names and React components. Do not add a second badge or button family.

### Buttons

| Class | Role |
|---|---|
| `.btn` / `.btn-primary` | Primary action (one per panel) |
| `.btn.ghost` / `.btn-ghost` | Secondary |
| `.btn.small` | Compact table / toolbar |
| Text link / `.inline-link` | Tertiary |

States: hover → accent; `:disabled` muted; `:focus-visible` 2px accent ring.

### Panels

`.panel` + optional `.panel-head` (`h2` + actions). Enter with `panel-enter` (opacity + 6px rise).

### Tables

`.table-scroll` > `.table`  
- Tabular nums; sticky `th` on raised panel  
- `.row-link` for navigable rows; unscored / muted rows `.row-muted` and **sort last**  
- Latest period first on evidence listings (see `frontend-ux` rule)

### Scores & Δ

| Piece | Component / class | Rule |
|---|---|---|
| Level | `ScoreReveal` · `.score-reveal` | Always with tier + as-of nearby |
| Tier | `TierBadge` | provisional · established · deep · unscored chip |
| Quality | `QualityBadge` | Hand-labeled vs sample / listing / scaffold honesty |
| Δ | `ChangeChip` / `ChangeTriple` | **Only** when `series_kind == "citeable_pit"`; else `—` |
| Record | `RecordSentence` | One plain delivery sentence |

### Chips & tabs

`.chip` / `.chip.active` for filters · `.tab-bar` / `.tab-bar-btn.active` for modes · sync Desk/Research via `?tab=`

### Feedback

`Toast` (good / bad / info) · `Skeleton` for loading · never bury status only in muted prose for write actions.

### Evidence & citations

`EvidenceTable` · `CitationCard` · `SourceViewer` / `HighlightedDocument` — citation click opens filing with highlight. Promise + actual both dated and linked on public dossiers.

### Forms

Inputs share radius/line/ink; labels above; errors in `--bad`. Abuse challenge and consent patterns stay as shipped.

### Brand

`BrandLogo` — **do not** change asset paths or marks (`brand-assets` rule). Layout around the logo is OK when requested.

---

## 7. Page anatomies (public)

Full acceptance criteria: skill `citealpha-expert-ux`.

### GCI Screener (`/tracker`)

Columns: ☆ · Company · Sector · **GCI** · **Tier** · Closed results · Last filing · Record chips.  
Δ only when citeable. Default: scored first; toggle “show not-yet-scored”.  
Kicker: Indian listed coverage · Sensex scored · Nifty 50 in progress. No scaffold market dropdown.

### Company dossier (`/companies/:id`, guest)

1. Header — name, ticker, sector · GCI · tier · Data as of · Reviewed · one-sentence record  
2. Delivery record — met / exceeded / missed / pending  
3. Evidence table — both sources  
4. Revision trail  
5. How this score is calculated  
6. Footer — Methodology · Changelog · Cite · Report · Disclaimer  

Workbench-only: extract/review, Ledger PDF, IR mirror, Radar, PIT export, experimental analytics, wordmap, vernacular, notes.

### Public Snapshot (`/rankings`)

Until ≥ 20 `established`: delivery-record table (not Top/Lowest leaderboard). Export + permalink with as-of.

### Landing (`/`)

Brand-first hero · one headline · one support · one CTA group · worked example / proof — not a dashboard of stats in the first viewport.

---

## 8. Information architecture (canonical names)

Display names (URLs unchanged):

| Display | Route |
|---|---|
| GCI Screener | `/tracker` |
| Analyst Workbench | `/desk` |
| Guidance Labeling | `/labeling` |
| Filing Search | `/research` |
| Disclosure Explorer | `/sights` |
| Public Snapshot | `/rankings` |
| CiteAlpha Analyst | `/analyst` |

“Desk” is a **plan** name only. Nav jobs left → right as in `NavMenu.tsx`.

---

## 9. Motion

| Moment | Spec |
|---|---|
| Panel enter | 0.35s `--ease` · opacity + translateY(6px) |
| Score reveal | 0.5s `--ease` · opacity + translateY(8px) |
| Row / chip hover | ≤ 0.15s background / color |

Respect `prefers-reduced-motion`: disable non-essential transforms when set (prefer reducing animation, not removing focus rings).

---

## 10. Accessibility

- Skip link always first focusable  
- Focus visible on buttons, tabs, row-links, inputs (accent ring)  
- Do not rely on color alone for Δ / outcome — keep horizon labels and text  
- Inline links in prose: underline + accent (Lighthouse link-in-text-block)  
- Contrast: ink on paper / accent on soft / good-bad on soft washes  
- Tables: horizontal scroll container; do not shrink type below readable on mobile  
- Live regions for toasts (`role="status"`)

---

## 11. Index integrity in UI

A published GCI is a **citable index level**.

- Show **level + confidence tier + “Data as of”** always  
- Show Δ only for `citeable_pit`; otherwise `—`  
- Never synthetic history, demo tape, peer rank vs fake averages, or price overlays on public surfaces  
- Unscored rows sort last; “Not yet scored” explains *why*  
- Every public number: unit, as-of, tier, source path  

Skill: `citealpha-index-integrity`.

---

## 12. Copy voice (UI strings)

Reader = Head of Research / PM / analyst / IR / journalist. Thirty seconds.

- Metric display names via `metricDisplayName()` — never raw ids  
- ≤ 2 ⓘ per panel; prefer one clear sentence  
- One primary button per panel  
- Banned terms and replacements: rule `public-copy-voice` + `backend/tests/test_public_copy_hygiene.py`  
- SEBI-oriented disclaimer on GCI and vernacular surfaces (`Disclaimer`)

---

## 13. Do / Don’t

| Do | Don’t |
|---|---|
| Extend `styles.css` tokens and existing components | Add a sibling “v2” palette or Button library |
| Put API calls in `lib/api.ts` | Fetch NSE/BSE/EDGAR from the browser |
| Preserve E2E testids (`company-table`, `evidence-table`, `gci-score`, …) | Rename testids casually |
| Add new top-level routes to `nginx.spa-routes.conf` + SEO map | Ship soft-404 SPA shells |
| Leave brand marks alone | Swap favicons / logos without an explicit branding ask |
| Use `/design-system` to verify recipes | Screenshot random SaaS and copy |

---

## 14. Implementation checklist (new UI)

- [ ] Matches paper/ink tokens and Source Serif + IBM Plex  
- [ ] One composition; cards only if interactive  
- [ ] Score chrome: level · tier · as-of · honest quality  
- [ ] No Buy/Hold; disclaimer where scores appear  
- [ ] Canonical surface names; copy hygiene clean  
- [ ] Mobile 390 px: header/record OK; tables scroll  
- [ ] Focus states + skip link path intact  
- [ ] `cd frontend && npm run build` for touched routes  

---

## 15. Change control

| Change | Also update |
|---|---|
| New token or component recipe | This doc · `/design-system` · optionally `docs/kb/21-design-system.md` |
| New public page anatomy | `docs/kb/06-frontend-ux.md` · expert-ux skill if guest-facing |
| New top-level route | `App.tsx` · `nginx.spa-routes.conf` · `seoRoutes.json` |
| Published score presentation | `citealpha-index-integrity` + changelog rules |

Retired product chrome (Sights search/ask/boards/agents/export; Radar digest/webhooks) stays retired — redirect or `410` with `moved_to`.
