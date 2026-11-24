# CiteAlpha Data — One Pager

**Bundle:** CiteAlpha Data · **Legal:** Ocotillo Innovation Private Limited

## What it is

**Point-in-time guidance outcome dataset** for quants and platforms: guided band, actual, outcome label, confidence, sources — plus GCI / EM factor export shapes. GCI is one derived column; the product is the **labeled history**.

The **guidance evaluation file** is the same stored rows, limited to analyst-reviewed companies where both citations are present (the promise and the later filing). It is the file a model lab or research copilot checks against. Enterprise plan. `GET /api/data/eval/contract` describes the fields; `GET /api/data/export/eval` returns the file.

## Who it’s for

| Buyer | Job |
|---|---|
| Quant / EM desks | Backtest delivery factors without scraping IR sites |
| Data platforms | Redistribute or embed under license |
| Model labs and research copilots | Check answers against cited guidance and the later actual |
| Risk models | PIT series without look-ahead |

## What’s included (P1)

- `GET /api/data/catalog` — discoverable export contracts
- Existing PIT history + factor export endpoints
- `GET /api/data/eval/contract` and `GET /api/data/export/eval` — cited evaluation file (Enterprise)
- Honest quality flags on rows / companies

## Roadmap (P4+)

- Scheduled CSV / Parquet drops
- Redistribution rights tiers in MSA
- KPI dictionary / metric normalizer (stretch)

## Non-goals

- Live tick / quote data
- Invented or forward-filled actuals
- Unlabeled “AI extracted” sold as audited truth

## Commercial sketch

| Plan | Notes |
|---|---|
| Enterprise API | ₹25–80L / year illustrative (see PRICING) |
| Data license | History depth + redistribution rights drive ACV |
| One-Stop | Includes Data shapes for single-vendor buyers |

## Contact

`sales@citealpha.com` · [API_QUICKSTART.md](../API_QUICKSTART.md) · `/products`

---

Not investment advice. © Ocotillo Innovation Private Limited.
