# Guidance labeling workflow

Desk for reviewing AI parses and promoting hand-label drafts. One job per URL.

## Stages

| Step | URL | Purpose | Loads |
|---|---|---|---|
| 1 Board | `/labeling` | Stocks × pipeline stages | board only |
| 2 Company | `/labeling/:companyId` | AI extract matrix + drafts for one name | candidates + drafts |
| 3 Hand (optional) | `/labeling/:companyId/hand` | Blank hand-label form when AI missed a line | drafts |

Deep link `/labeling?company=nse_abb` redirects to `/labeling/nse_abb`.

## Breadcrumbs

```
Labeling  ›  ABB  ›  Review
Labeling  ›  ABB  ›  Hand label
```

Each crumb is a link. **Back** returns to the previous stage (board ← company ← hand).

## Wireframes

### 1 — Board `/labeling`

```
┌─────────────────────────────────────────────────────────────┐
│ Labeling                                                    │
│ Pipeline board — pick a name to review                      │
├─────────────────────────────────────────────────────────────┤
│ [All] [Needs label] [Queued] …   [Search]  [Refresh]        │
├──────────┬──────┬──────┬──────┬──────┬──────┬───────────────┤
│ Company  │ Needs│ Queue│ Draft│ Peer │Deepen│ Ranked │ Next │
├──────────┼──────┼──────┼──────┼──────┼──────┼───────┼───────┤
│ ABB      │  ●   │      │      │      │      │       │ Review│
│ HCLTECH  │  ✓   │      │      │      │  ●   │       │ Open  │
└──────────┴──────┴──────┴──────┴──────┴──────┴───────┴───────┘
  Review → /labeling/nse_abb
```

### 2 — Company `/labeling/:companyId`

```
┌─────────────────────────────────────────────────────────────┐
│ ← Board    Labeling › ABB › Review                          │
│ ABB India Limited · listing                                 │
├─────────────────────────────────────────────────────────────┤
│ AI parses                                                   │
│ Period │ Metric │ Guided │ Actual │ Quote │ Source │ Act   │
│ FY26   │ Rev %  │ 2–5    │ —      │ "…"   │ Open   │Approve│
├─────────────────────────────────────────────────────────────┤
│ Drafts                                                      │
│ FY26 · Rev %  [draft]  Guided 2–5   [Source] [Submit]       │
├─────────────────────────────────────────────────────────────┤
│ · Add hand-labeled row  → /labeling/nse_abb/hand            │
│ · Filing review (Desk)  · Dossier                           │
└─────────────────────────────────────────────────────────────┘
```

### 3 — Hand `/labeling/:companyId/hand`

```
┌─────────────────────────────────────────────────────────────┐
│ ← Review   Labeling › ABB › Hand label                      │
│ Blank form for a line the model missed                      │
│ [period] [metric] [band] [actual] [url] [quote] [Save]      │
└─────────────────────────────────────────────────────────────┘
```

## Rate-limit rules (avoid 429)

- Board page does **not** load candidates, drafts, or a 200-company picker.
- Company page does **not** load the full board.
- Labeling fetches use `withRateLimitRetry`.
- Board `limit` default 80 (filter for more).

## Owners

Extend `LabelingPage`, `LabelWorkbench`, `LabelingBoard`, `services/labeling` action hrefs. No second labeling product.
