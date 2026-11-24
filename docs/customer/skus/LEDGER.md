# CiteAlpha Ledger — One Pager

**Bundle:** CiteAlpha Ledger · **Legal:** Ocotillo Innovation Private Limited

## What it is

**Promise Ledger / Accountability Dossier** — for each company: what was promised, by whom, when, status (open / met / exceeded / missed / dropped), and source links. Score is optional; many buyers want the **audit trail**, not a 0–100.

Extends to **IR Mirror** (corporate), **board briefs**, and a **credit watch**.

## Credit watch

On the company dossier (desk seat), Credit watch keeps guidance rows whose metric is capex, margin, cash flow, or leverage, and lists accepted capex and leverage commitments from the Commitment Record. Each commitment shows its quote, the filing it came from, and the later filing when a reviewer has closed it. The summary is a count. It does not produce a score or a credit opinion.

Workflow: a reviewer accepts the commitment in the existing queue → a credit analyst opens the dossier and turns on Credit watch → the PDF download uses the same filter (`?credit_only=true`).

## Who it’s for

| Buyer | Job |
|---|---|
| Compliance / research governance | Evidence pack for notes and IC |
| Credit analysts | Track stated floors / capex / margin commitments vs delivery |
| IR / CFO (IR Mirror) | See how an accountability ledger would read externally |
| Independent directors | Quarterly open / missed / dropped pack |

## What’s included (P1)

- `GET /api/ledger/{company_id}` — closed outcomes + open promises + sources
- Pre-earnings promise brief composition (existing spine)
- Data-quality honesty on every company

## Roadmap (P3+)

- Board / IC PDF export
- Corporate IR Mirror tenant + copy
- Credit metric filter tags

## Non-goals

- Credit ratings or covenant legal opinions
- Investment recommendations
- Replacing auditor workpapers

## Commercial sketch

| Plan | Notes |
|---|---|
| Included in Desk | Interactive ledger on dossier |
| Ledger PDF pack | Board / IC add-on (P3) |
| IR Mirror | Separate corporate MSA (P3) |

## Contact

`sales@citealpha.com` · `/products`

---

Not investment advice. © Ocotillo Innovation Private Limited.
