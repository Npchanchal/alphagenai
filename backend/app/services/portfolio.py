"""Parallel product catalog + Radar / Ledger / Data compositions.

Composes existing repository outcomes, alerts, and promise briefs.
Does not invent financial actuals.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.services import repository
from app.services.research import promise_brief

# Honest availability for /products. status: live | partial | later | desk_module
# available = what a desk can open today; missing = sold job not finished;
# not_offered = retired, relocated, or refused — do not sell as a separate surface.
PRODUCTS: List[Dict[str, Any]] = [
    {
        "id": "score",
        "name": "CiteAlpha Score",
        "job": "GCI 0–100 + peer delivery benchmarks",
        "status": "live",
        "buyer": "Buy-side / sell-side analysts",
        "endpoints": [
            "/api/companies",
            "/api/companies/{id}/gci",
            "/api/public/gci-rankings",
            "/api/peers/{sector}",
        ],
        "ui": ["/", "/tracker", "/companies/:id", "/rankings"],
        "docs": "docs/customer/skus/SCORE.md",
        "available": [
            "Published GCI on Indian companies with dual citations and a confidence tier",
            "GCI Screener, company dossier, Public Snapshot, peer delivery rates",
        ],
        "missing": [
            "Most Sensex and Nifty names still unscored until both quotes are on file",
            "Ranked leaderboard only for Established or Deep tiers",
        ],
        "not_offered": [
            "Published GCI for markets outside India",
            "Buy/Hold/Sell or sentiment scores",
        ],
    },
    {
        "id": "cite",
        "name": "CiteAlpha Cite",
        "job": "Mandatory primary citations + Filing Search",
        "status": "live",
        "buyer": "Research ops / AI copilots",
        "endpoints": [
            "/api/citations",
            "/api/citations/{id}",
            "/api/research/chat",
            "/api/research/search",
        ],
        "ui": ["/research", "/c/:citationId", "/trust"],
        "docs": "docs/customer/skus/CITE.md",
        "available": [
            "Filing Search with cite-only chat, snapshot, and watchlist",
            "Citation IDs and open-source links on scored rows",
        ],
        "missing": [
            "Vernacular earnings digests as a packaged desk product",
        ],
        "not_offered": [
            "Answers without a primary filing citation",
            "A second search product beside Filing Search",
        ],
    },
    {
        "id": "radar",
        "name": "CiteAlpha Radar",
        "job": "Guidance change / miss / drop / withdrawal feed",
        "status": "live",
        "buyer": "PMs, risk, IR-watch desks",
        "endpoints": ["/api/radar/feed", "/api/alerts"],
        "ui": ["/tracker", "/desk", "/analyst"],
        "delivery": "Email, SMS, and browser push on Account for a Desk seat (/api/notifications). Weekly digest and Slack/Teams stay in CiteAlpha Analyst.",
        "docs": "docs/customer/skus/RADAR.md",
        "phase": "P2",
        "endpoints_extended": [
            "/api/radar/diff/{company_id}",
            "/api/radar/calendar",
        ],
        "available": [
            "Change / miss / drop feed and alerts on the Screener and Workbench",
            "Email, SMS, and browser push when a Desk seat follows a company, a watchlist, a market, or one item",
            "Filing-day digests and Slack/Teams destinations in CiteAlpha Analyst",
        ],
        "missing": [
            "A dedicated Radar inbox UI separate from Screener alerts and Analyst",
        ],
        "not_offered": [
            "Standalone Radar digest or webhook APIs (moved to Analyst)",
            "News-only tickers without a guidance citation",
        ],
    },
    {
        "id": "ledger",
        "name": "CiteAlpha Ledger",
        "job": "Promise ledger / accountability dossier",
        "status": "partial",
        "buyer": "Compliance, credit, IR, board packs",
        "endpoints": [
            "/api/ledger/{company_id}",
            "/api/research/brief/{company_id}",
        ],
        "ui": ["/companies/:id", "/desk"],
        "docs": "docs/customer/skus/LEDGER.md",
        "phase": "P3",
        "endpoints_extended": [
            "/api/ledger/{company_id}/pdf",
            "/api/ledger/mirror/{company_id}",
            "?credit_only=true",
        ],
        "available": [
            "Promise brief and ledger API on the company record",
            "PDF pack and credit-metric filter for pilot desks",
        ],
        "missing": [
            "Board / independent-director pack as a one-click product",
            "Narrative Consistency Index as a published companion",
        ],
        "not_offered": [
            "A ledger that invents promises not found in filings",
        ],
    },
    {
        "id": "data",
        "name": "CiteAlpha Data",
        "job": "PIT guidance outcomes, factor export, and a cited evaluation file",
        "status": "live",
        "buyer": "Quant / alt-data / platforms",
        "endpoints": [
            "/api/data/catalog",
            "/api/v1/pit/companies/{company_id}/history",
            "/api/companies/{id}/gci/history",
            "/api/export/em-factor/{company_id}",
        ],
        "ui": ["/developers"],
        "docs": "docs/customer/skus/DATA.md",
        "phase": "P4",
        "endpoints_extended": [
            "/api/data/export/outcomes",
            "/api/data/eval/contract",
            "/api/data/export/eval",
            "/api/cite/usage",
            "/api/cite/tiers",
            "/api/digest/vernacular/{company_id}",
            "/api/data/kpi-dictionary",
        ],
        "available": [
            "Point-in-time GCI history and factor export under /api/v1",
            "Guidance evaluation file with both citations required",
            "Enterprise API / Data list price ₹25–80 lakh / year (illustrative, excl. GST)",
        ],
        "missing": [
            "India sector KPI dictionary depth beyond the first ontology pass",
        ],
        "not_offered": [
            "Synthetic or demo score history in licensed exports",
            "Look-ahead labels on point-in-time rows",
        ],
    },
    {
        "id": "sights",
        "name": "CiteAlpha Sights",
        "job": "India disclosure compare hub; advanced modules when enabled for the desk",
        "status": "partial",
        "buyer": "India equity research desks (alongside Score/Cite)",
        "endpoints": [
            "/api/sights/meta",
            "/api/sights/themes",
            "/api/sights/street/{company_id}",
            "/api/sights/field/{company_id}",
            "/api/sights/grid",
            "/api/sights/deep-dive",
            "/api/sights/fundamentals/{company_id}",
        ],
        "ui": ["/sights"],
        "docs": "docs/customer/skus/SIGHTS.md",
        "phase": "S0–S6",
        "endpoints_extended": [
            "/api/sights/enterprise",
        ],
        "available": [
            "Disclosure Explorer hub linking Screener, Filing Search, and company dossiers",
            "Themes, street, field, grid, and deep dive when advanced Disclosure Explorer is enabled",
        ],
        "missing": [
            "Advanced modules default-on for every desk",
            "Licensed street content and Office add-ins (counsel-gated)",
        ],
        "not_offered": [
            "Sights Search, Ask, and Boards (use Filing Search)",
            "Sights Agents and Cite Export (use CiteAlpha Analyst)",
            "Expert-call brokerage or unlicensed sell-side PDF redistribution",
        ],
    },
    {
        "id": "holdings",
        "name": "CiteAlpha Holdings",
        "job": "Holdings-weighted published GCI, coverage, and residual assets",
        "status": "live",
        "buyer": "MF, PMS, AIF, and pension desks",
        "endpoints": ["/api/holdings/lookthrough", "/api/holdings/latest"],
        "ui": ["/holdings"],
        "docs": "docs/customer/skus/HOLDINGS.md",
        "note": (
            "Reads published company scores. A missing score stays out of the weighted figure. "
            "Open during an admin-approved 30, 45, or 60 day Pilot, and on Desk or Enterprise after that."
        ),
        "available": [
            "Paste a book; weighted GCI on the weight that has a published score",
            "Cash, debt, indirect holdings, and unscored names listed as gaps",
        ],
        "missing": [
            "Automatic scheme feeds from registrars (paste or file upload today)",
        ],
        "not_offered": [
            "A portfolio recommendation or Buy/Hold from the weighted figure",
        ],
    },
    {
        "id": "ninja",
        "name": "Financial Ninja",
        "job": "Desk valuation worksheets with cited notes and delivery counts",
        "status": "desk_module",
        "buyer": "Desk analysts on a Desk or Enterprise seat",
        "endpoints": ["/api/ninja/worksheets", "/api/ninja/indices", "/api/ninja/observations"],
        "ui": ["/ninja"],
        "docs": "docs/kb/13-commercial.md",
        "note": "Included on Desk and Enterprise (and during an admin-approved Pilot window with Holdings). Not a separate price and not a published GCI.",
        "available": [
            "Valuation worksheets, layer notes, and counts of the published delivery record",
        ],
        "missing": [],
        "not_offered": [
            "A second published index or a recommendation from the worksheet figure",
        ],
    },
]

# Portfolio-wide items that must not appear as sellable surfaces.
NOT_OFFERED: List[Dict[str, str]] = [
    {
        "id": "sentiment",
        "name": "Sentiment dashboards",
        "reason": "CiteAlpha scores delivery against guidance, not news tone.",
    },
    {
        "id": "advice",
        "name": "Buy / Hold / Sell tips",
        "reason": "Factual research tooling only; no investment advice.",
    },
    {
        "id": "price_overlays",
        "name": "Price overlays and lead-lag maps",
        "reason": "Experimental, synthetic-input analytics stay off public pages.",
    },
    {
        "id": "oms",
        "name": "Live quotes or OMS",
        "reason": "Out of scope; we do not sell market data or order routing.",
    },
    {
        "id": "sights_search_ask",
        "name": "Sights Search / Ask / Boards",
        "reason": "Retired into Filing Search (/research).",
    },
    {
        "id": "radar_digest_api",
        "name": "Radar digest and webhook APIs",
        "reason": "Retired into CiteAlpha Analyst digests and destinations.",
    },
]

_SEV_RANK = {"high": 0, "medium": 1, "low": 2}

_REVISION_KINDS = frozenset(
    {
        "revised_up",
        "revised_down",
        "withdrawn",
        "restatement",
        "resolved_missed",
    }
)


def list_products() -> Dict[str, Any]:
    return {
        "product": "CiteAlpha Portfolio",
        "entity": "Ocotillo Innovation Private Limited",
        "note": (
            "Parallel SKUs on one India disclosure spine. "
            "Factual research tooling — not investment advice. "
            "Each product lists what is live, what is still missing, and what is not offered."
        ),
        "disclaimer": "Not investment advice. No Buy/Hold/Sell recommendations.",
        "catalog_doc": "docs/PRODUCT_PORTFOLIO.md",
        "roadmap_doc": "docs/PORTFOLIO_ROADMAP.md",
        "products": PRODUCTS,
        "not_offered": NOT_OFFERED,
    }


def radar_feed(
    *,
    company_id: Optional[str] = None,
    limit: int = 50,
    include_revisions: bool = True,
    market: Optional[str] = "IN",
) -> Dict[str, Any]:
    """Unified near-term change feed for CiteAlpha Radar.

    Defaults to India so the Screener Radar rail never mixes in US listings.
    Pass ``market=None`` only for an explicit all-markets desk view.
    """
    limit = max(1, min(int(limit), 200))
    items: List[Dict[str, Any]] = []
    alerts = repository.list_alerts(market=market)

    for a in alerts:
        if company_id and a.company_id != company_id:
            continue
        items.append(
            {
                "source": "alert",
                "company_id": a.company_id,
                "ticker": a.ticker,
                "kind": a.kind,
                "message": a.message,
                "severity": a.severity,
                "period": a.period,
                "metric": a.metric,
                "source_url": a.source_url,
                "audit_flag": a.audit_flag,
                "deduction_pts": a.deduction_pts,
                "as_of": a.period,
            }
        )

    if include_revisions:
        # Prefer companies already on the alert rail; otherwise a bounded universe scan.
        alert_ids = {a.company_id for a in alerts}
        want = (market or "").strip().upper() or None

        def _summary_in_market(c: Any) -> bool:
            if not want:
                return True
            mid = str(getattr(c, "market_id", None) or "IN").upper()
            return mid == want

        if company_id:
            targets = [
                c
                for c in repository.list_company_summaries()
                if c.id == company_id and _summary_in_market(c)
            ]
        else:
            summaries = [c for c in repository.list_company_summaries() if _summary_in_market(c)]
            by_id = {c.id: c for c in summaries}
            targets = [by_id[i] for i in alert_ids if i in by_id]
            if len(targets) < 15:
                for c in summaries:
                    if c.id in alert_ids:
                        continue
                    targets.append(c)
                    if len(targets) >= 15:
                        break

        for c in targets:
            try:
                detail = repository.get_company_gci(c.id)
            except Exception:
                continue
            for ev in detail.revision_timeline or []:
                if ev.get("kind") not in _REVISION_KINDS:
                    continue
                items.append(
                    {
                        "source": "revision",
                        "company_id": c.id,
                        "ticker": c.ticker,
                        "kind": ev["kind"],
                        "message": ev.get("detail") or ev["kind"],
                        "severity": ev.get("severity") or "medium",
                        "period": ev.get("period"),
                        "metric": ev.get("metric"),
                        "source_url": ev.get("source_url"),
                        "audit_flag": None,
                        "deduction_pts": None,
                        "as_of": ev.get("as_of"),
                    }
                )
            for ra in detail.red_alerts or []:
                items.append(
                    {
                        "source": "audit",
                        "company_id": ra.get("company_id") or c.id,
                        "ticker": ra.get("ticker") or c.ticker,
                        "kind": ra.get("kind"),
                        "message": ra.get("message"),
                        "severity": ra.get("severity") or "high",
                        "period": ra.get("period"),
                        "metric": ra.get("metric"),
                        "source_url": ra.get("source_url"),
                        "audit_flag": ra.get("kind"),
                        "deduction_pts": ra.get("deduction_pts"),
                        "as_of": ra.get("period"),
                    }
                )

    # Deduplicate by company + kind + period + metric + message
    seen: set[tuple] = set()
    unique: List[Dict[str, Any]] = []
    for row in items:
        key = (
            row.get("company_id"),
            row.get("kind"),
            row.get("period"),
            row.get("metric"),
            row.get("message"),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(row)

    # High severity first; within severity, newest as_of first
    buckets: Dict[int, List[Dict[str, Any]]] = {}
    for r in unique:
        rank = _SEV_RANK.get(str(r.get("severity") or "low"), 9)
        buckets.setdefault(rank, []).append(r)
    ordered: List[Dict[str, Any]] = []
    for rank in sorted(buckets.keys()):
        bucket = buckets[rank]
        bucket.sort(key=lambda r: str(r.get("as_of") or ""), reverse=True)
        ordered.extend(bucket)

    trimmed = ordered[:limit]
    return {
        "product": "CiteAlpha Radar",
        "company_id": company_id,
        "count": len(trimmed),
        "items": trimmed,
        "note": (
            "Composed from alerts, revision events, and audit flags. "
            "Factual change feed — not a trading signal."
        ),
        "disclaimer": "Not investment advice.",
    }


def company_ledger(company_id: str) -> Dict[str, Any]:
    """Accountability dossier: closed outcomes + open promises + sources."""
    detail = repository.get_company_gci(company_id)
    brief = promise_brief(company_id)

    closed: List[Dict[str, Any]] = []
    for o in detail.outcomes:
        if o.label == "pending":
            continue
        closed.append(
            {
                "period": o.period,
                "metric": o.metric,
                "status": o.label,
                "guided_value": o.guided_value,
                "guided_low": o.guided_low,
                "guided_high": o.guided_high,
                "actual_value": o.actual_value,
                "delta_pct": o.delta_pct,
                "guided_text": o.guided_text,
                "speaker": o.speaker,
                "source_url": o.source_url,
                "source_ref": o.source_ref,
                "quote_span": o.quote_span,
                "citation_id": getattr(o, "citation_id", None),
                "as_of": o.as_of,
                "guidance_source_url": o.guidance_source_url,
                "guidance_quote": o.guidance_quote,
                "guidance_as_of": o.guidance_as_of,
                "thread_id": o.thread_id,
                "dropped": o.dropped,
            }
        )

    by_status: Dict[str, int] = {}
    for row in closed:
        st = str(row["status"] or "unknown")
        by_status[st] = by_status.get(st, 0) + 1

    return {
        "product": "CiteAlpha Ledger",
        "company_id": detail.id,
        "name": detail.name,
        "ticker": detail.ticker,
        "sector": detail.sector,
        "data_quality": detail.data_quality,
        "gci_score": detail.gci_score,
        "summary": {
            "closed_count": len(closed),
            "open_promise_count": brief.get("open_promise_count", 0),
            "by_status": by_status,
        },
        "closed_promises": closed,
        "open_promises": brief.get("promises", []),
        "note": (
            "Audit-oriented promise ledger. GCI score is optional context — "
            "every row links to guidance and subsequent actual when closed."
        ),
        "disclaimer": "Not investment advice. Not a credit rating.",
    }


def data_catalog() -> Dict[str, Any]:
    return {
        "product": "CiteAlpha Data",
        "note": (
            "Point-in-time guidance outcomes and factor export shapes. "
            "Does not invent actuals; quality flags are first-class."
        ),
        "disclaimer": "Not investment advice.",
        "exports": [
            {
                "id": "pit_history",
                "path": "/api/companies/{id}/gci/history",
                "format": "json",
                "description": "Point-in-time GCI series per company",
            },
            {
                "id": "pit_v1",
                "path": "/api/v1/pit/companies/{company_id}/history",
                "format": "json",
                "description": "Versioned PIT history for embed clients",
            },
            {
                "id": "pit_contract",
                "path": "/api/v1/pit/contract",
                "format": "json",
                "description": "Schema / contract description for PIT payloads",
            },
            {
                "id": "em_factor",
                "path": "/api/export/em-factor/{company_id}",
                "format": "json",
                "description": "EM factor export shape for quant research",
            },
            {
                "id": "company_gci",
                "path": "/api/companies/{id}/gci",
                "format": "json",
                "description": "Full dossier including outcomes (guided band, actual, label)",
            },
            {
                "id": "ledger",
                "path": "/api/ledger/{company_id}",
                "format": "json",
                "description": "Promise ledger composition for accountability packs",
            },
            {
                "id": "ledger_pdf",
                "path": "/api/ledger/{company_id}/pdf",
                "format": "pdf",
                "description": "Board / IC promise ledger PDF (API key)",
            },
            {
                "id": "outcomes_bulk",
                "path": "/api/data/export/outcomes",
                "format": "json|csv|parquet",
                "description": "Bulk guidance outcomes export",
            },
            {
                "id": "eval_contract",
                "path": "/api/data/eval/contract",
                "format": "json",
                "description": "Field list for the guidance evaluation file",
            },
            {
                "id": "eval_corpus",
                "path": "/api/data/export/eval",
                "format": "json|csv",
                "description": (
                    "Analyst-reviewed guidance rows with both citations, "
                    "for model and copilot checks. Enterprise file."
                ),
            },
            {
                "id": "kpi_dictionary",
                "path": "/api/data/kpi-dictionary",
                "format": "json",
                "description": "India metric ontology (P5 infrastructure)",
            },
        ],
        "roadmap": [
            "Redistribution rights tiers in MSA",
        ],
        "docs": "docs/customer/skus/DATA.md",
    }
