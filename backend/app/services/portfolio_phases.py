"""Portfolio phases P2–P5 — Radar habit, Ledger depth, Cite/Data licensing, stretch lines.

Composes existing stores only; does not invent financial actuals.
"""

from __future__ import annotations

import csv
import io
import json
import os
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

from app.services import repository
from app.services.pdf_minimal import text_to_pdf
from app.services.research import promise_brief

# Credit-adjacent guidance metrics (capex, margin floors, leverage proxies)
CREDIT_ADJACENT_METRICS = frozenset(
    {
        "capex_guidance",
        "capex",
        "fcf_guidance",
        "fcf",
        "operating_margin_pct",
        "ebitda_margin_pct",
        "net_margin_pct",
        "wc_days",
        "loan_growth_pct",
        "nim_pct",
        "free_cash_flow",
        "capital_expenditure",
    }
)

_CREDIT_TOKENS = ("capex", "margin", "fcf", "leverage", "debt", "loan")


def is_credit_metric(metric: str) -> bool:
    """True when a guidance metric belongs on the credit watch."""
    name = str(metric or "").lower()
    if name in CREDIT_ADJACENT_METRICS:
        return True
    return any(tok in name for tok in _CREDIT_TOKENS)

CITE_TIERS: List[Dict[str, Any]] = [
    {
        "id": "desk",
        "name": "Desk interactive",
        "rpm": 120,
        "daily_citations": None,
        "note": "Included in Desk seats — soft RPM via middleware",
    },
    {
        "id": "cite_api",
        "name": "Cite API embed",
        "rpm": 600,
        "daily_citations": 5000,
        "note": "Higher limits for copilot / platform embed (P4)",
    },
    {
        "id": "enterprise",
        "name": "Enterprise redistribution",
        "rpm": 2000,
        "daily_citations": None,
        "note": "Contracted; MSA defines redistribution rights",
    },
]


def _mid(low: Optional[float], high: Optional[float], mid: Optional[float]) -> Optional[float]:
    if low is not None and high is not None:
        return (float(low) + float(high)) / 2.0
    if mid is not None:
        return float(mid)
    return None


# --- P2 Radar ---


def guidance_diff_brief(company_id: str) -> Dict[str, Any]:
    """QoQ guided band / text delta per metric thread."""
    detail = repository.get_company_gci(company_id)
    events = detail.revision_timeline or []
    diffs: List[Dict[str, Any]] = []

    by_thread: Dict[str, List[Dict[str, Any]]] = {}
    for ev in events:
        tid = ev.get("thread_id") or f"{ev.get('metric')}|{ev.get('period')}"
        by_thread.setdefault(str(tid), []).append(ev)

    for tid, rows in by_thread.items():
        ordered = sorted(rows, key=lambda r: (str(r.get("as_of") or ""), str(r.get("period") or "")))
        prev = None
        for cur in ordered:
            if prev is None:
                prev = cur
                continue
            prev_mid = _mid(prev.get("guided_low"), prev.get("guided_high"), prev.get("guided_value"))
            cur_mid = _mid(cur.get("guided_low"), cur.get("guided_high"), cur.get("guided_value"))
            band_delta = None
            if prev_mid is not None and cur_mid is not None:
                band_delta = round(cur_mid - prev_mid, 2)
            text_changed = (prev.get("detail") or "") != (cur.get("detail") or "")
            kind = cur.get("kind") or "changed"
            if kind in ("revised_up", "revised_down") or band_delta not in (None, 0) or text_changed:
                diffs.append(
                    {
                        "thread_id": tid if tid and "|" not in tid[:3] else None,
                        "metric": cur.get("metric"),
                        "prior_period": prev.get("period"),
                        "current_period": cur.get("period"),
                        "prior_band_mid": prev_mid,
                        "current_band_mid": cur_mid,
                        "band_delta": band_delta,
                        "kind": kind,
                        "detail": cur.get("detail"),
                        "source_url": cur.get("source_url"),
                        "severity": cur.get("severity") or "medium",
                    }
                )
            prev = cur

    diffs.sort(key=lambda d: str(d.get("current_period") or ""), reverse=True)
    return {
        "product": "CiteAlpha Radar",
        "feature": "guidance_diff_brief",
        "company_id": detail.id,
        "ticker": detail.ticker,
        "name": detail.name,
        "count": len(diffs),
        "diffs": diffs,
        "note": "Quarter-over-quarter guided band and language changes — factual, not a forecast.",
        "disclaimer": "Not investment advice.",
    }


def radar_calendar(limit: int = 30) -> Dict[str, Any]:
    """Upcoming result windows linked to open promises."""
    limit = max(1, min(int(limit), 100))
    windows: List[Dict[str, Any]] = []

    for c in repository.list_company_summaries()[: limit * 2]:
        try:
            brief = promise_brief(c.id)
        except Exception:
            continue
        open_n = int(brief.get("open_promise_count") or 0)
        if open_n <= 0:
            continue
        promises = brief.get("promises") or []
        periods = sorted({str(p.get("period") or "") for p in promises if p.get("period")})
        windows.append(
            {
                "company_id": c.id,
                "ticker": c.ticker,
                "name": c.name,
                "open_promise_count": open_n,
                "periods": periods,
                "ledger_url": f"/companies/{c.id}#evidence",
                "brief_url": f"/api/research/brief/{c.id}",
                "promises_preview": promises[:3],
            }
        )
        if len(windows) >= limit:
            break

    return {
        "product": "CiteAlpha Radar",
        "feature": "result_calendar",
        "count": len(windows),
        "windows": windows,
        "note": "Companies with open (pending) guidance — linked to Ledger / promise brief.",
        "disclaimer": "Not investment advice. Calendar windows are period labels, not exchange dates.",
    }


# --- P3 Ledger ---


def company_ledger_filtered(
    company_id: str,
    *,
    credit_only: bool = False,
    mirror: bool = False,
) -> Dict[str, Any]:
    """Ledger with optional credit filter and IR Mirror copy."""
    from app.services.portfolio import company_ledger

    base = company_ledger(company_id)
    if credit_only:
        base["closed_promises"] = [
            r for r in base.get("closed_promises", []) if is_credit_metric(str(r.get("metric") or ""))
        ]
        base["open_promises"] = [
            r for r in base.get("open_promises", []) if is_credit_metric(str(r.get("metric") or ""))
        ]
        closed = base["closed_promises"]
        by_status: Dict[str, int] = {}
        for row in closed:
            st = str(row.get("status") or "unknown")
            by_status[st] = by_status.get(st, 0) + 1
        from app.services import commitment_store
        from app.services.commitments import credit_watch_rows, credit_watch_sentence

        credit_rows = credit_watch_rows(commitment_store.list_commitments(company_id))
        summary = dict(base.get("summary") or {})
        summary["closed_count"] = len(closed)
        summary["open_promise_count"] = len(base["open_promises"])
        summary["by_status"] = by_status
        summary["credit_commitment_count"] = len(credit_rows)
        summary["credit_sentence"] = credit_watch_sentence(credit_rows)
        base["summary"] = summary
        base["credit_commitments"] = credit_rows
        base["filter"] = "credit_adjacent"
    if mirror:
        base["product"] = "CiteAlpha Ledger — IR Mirror"
        base["mode"] = "ir_mirror"
        base["mirror_note"] = (
            "Corporate IR view: how an external accountability ledger reads for your "
            "disclosure history. Factual delivery record — not a rating or recommendation."
        )
        base["peer_context"] = _ir_mirror_peer_context(company_id)
    return base


def _ir_mirror_peer_context(company_id: str) -> Dict[str, Any]:
    detail = repository.get_company_gci(company_id)
    sector_rows = [
        c
        for c in repository.list_company_summaries()
        if (c.sector or "").lower() == (detail.sector or "").lower()
    ]
    scores = [c.gci_score for c in sector_rows if c.gci_score is not None]
    avg = round(sum(scores) / len(scores), 1) if scores else None
    rank = detail.peer_rank_in_sector
    return {
        "sector": detail.sector,
        "sector_avg_gci": avg,
        "peer_rank_in_sector": rank,
        "sector_peers_count": len(sector_rows),
    }


def ledger_pdf_bytes(company_id: str, *, credit_only: bool = False) -> bytes:
    """Board / IC pack PDF from promise ledger."""
    led = company_ledger_filtered(company_id, credit_only=credit_only)
    lines = [
        f"CiteAlpha Promise Ledger — {led.get('ticker')} ({led.get('name')})",
        f"Data quality: {led.get('data_quality')} · GCI context: {led.get('gci_score')}",
        led.get("note") or "",
        "",
        "=== Closed promises ===",
    ]
    for row in led.get("closed_promises", [])[:40]:
        lines.append(
            f"{row.get('period')} | {row.get('metric')} | {row.get('status')} | "
            f"guided {row.get('guided_low')}–{row.get('guided_high')} | actual {row.get('actual_value')} | "
            f"src {row.get('source_url') or row.get('source_ref') or '—'}"
        )
    lines.extend(["", "=== Open promises ==="])
    for row in led.get("open_promises", [])[:20]:
        lines.append(
            f"{row.get('period')} | {row.get('metric')} | pending | "
            f"guided {row.get('guided_value')} | {row.get('guided_text', '')[:80]}"
        )
    if credit_only:
        lines.extend(["", "=== Capex and leverage commitments ===", led.get("summary", {}).get("credit_sentence") or ""])
        for row in led.get("credit_commitments") or []:
            quote = " ".join(str(row.get("quote") or "").split())
            if len(quote) > 180:
                quote = quote[:177] + "..."
            lines.append(
                f"{row.get('due_period')} | {row.get('type_label')} | {row.get('state_label')} | "
                f"{row.get('subject')} | {quote} | {row.get('source_url') or '—'}"
            )
    lines.extend(["", led.get("disclaimer") or "Not investment advice."])
    return text_to_pdf(lines, title=f"Promise Ledger · {led.get('ticker')}")


# --- P4 Cite / Data ---


_cite_usage: Dict[str, int] = {}


def record_cite_usage(api_key: str, *, n: int = 1) -> None:
    _cite_usage[api_key or "anonymous"] = _cite_usage.get(api_key or "anonymous", 0) + n


def cite_usage_snapshot(api_key: Optional[str] = None) -> Dict[str, Any]:
    key = api_key or "anonymous"
    used = _cite_usage.get(key, 0)
    tier = "desk"
    if used > 5000:
        tier = "enterprise"
    elif used > 500:
        tier = "cite_api"
    tier_def = next((t for t in CITE_TIERS if t["id"] == tier), CITE_TIERS[0])
    return {
        "product": "CiteAlpha Cite",
        "api_key_hint": key[:8] + "…" if len(key) > 8 else key,
        "tier": tier,
        "tier_detail": tier_def,
        "citations_served_session": used,
        "tiers": CITE_TIERS,
        "note": "In-process session metering stub — production uses contract + Redis.",
    }


def bulk_outcomes_export(
    *,
    format: str = "json",
    market: Optional[str] = None,
    limit: int = 500,
    in_scope: Optional[Callable[[str], bool]] = None,
) -> Any:
    """PIT outcomes bulk export — JSON or CSV. ``in_scope`` keeps the desk's markets only."""
    fmt = (format or "json").lower()
    limit = max(1, min(int(limit), 5000))
    rows: List[Dict[str, Any]] = []

    for c in repository.list_company_summaries():
        if in_scope is not None and not in_scope(c.id):
            continue
        try:
            detail = repository.get_company_gci(c.id)
        except Exception:
            continue
        for o in detail.outcomes:
            if o.label == "pending":
                continue
            rows.append(
                {
                    "company_id": c.id,
                    "ticker": c.ticker,
                    "sector": c.sector,
                    "data_quality": detail.data_quality,
                    "period": o.period,
                    "metric": o.metric,
                    "label": o.label,
                    "guided_low": o.guided_low,
                    "guided_high": o.guided_high,
                    "guided_value": o.guided_value,
                    "actual_value": o.actual_value,
                    "delta_pct": o.delta_pct,
                    "source_url": o.source_url,
                    "as_of": o.as_of,
                }
            )
            if len(rows) >= limit:
                break
        if len(rows) >= limit:
            break

    meta = {
        "product": "CiteAlpha Data",
        "export": "outcomes_bulk",
        "format": fmt,
        "row_count": len(rows),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "disclaimer": "Not investment advice. Quality flags are first-class.",
    }

    if fmt == "json":
        return {**meta, "rows": rows}

    if fmt == "csv":
        buf = io.StringIO()
        if rows:
            writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        else:
            buf.write("company_id,ticker\n")
        return {"meta": meta, "csv": buf.getvalue()}

    if fmt in ("parquet", "pq"):
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq

            table = pa.Table.from_pylist(rows) if rows else pa.table({})
            out = io.BytesIO()
            pq.write_table(table, out)
            return {"meta": meta, "parquet_bytes": out.getvalue()}
        except ImportError:
            return {
                **meta,
                "format": "csv",
                "csv": bulk_outcomes_export(format="csv", limit=limit)["csv"],
                "parquet_fallback": "pyarrow not installed",
            }

    return {**meta, "error": "format must be json, csv, or parquet"}


_EVAL_SKIP_LABELS = frozenset({"pending", "unmapped"})

EVAL_FIELDS: List[Dict[str, str]] = [
    {"field": "question", "meaning": "The check: guided band, then the later reported figure", "when_null": "Never null"},
    {"field": "metric", "meaning": "Catalog metric id", "when_null": "Never null"},
    {"field": "metric_name", "meaning": "Metric name", "when_null": "Never null"},
    {"field": "period", "meaning": "Fiscal period of the promise", "when_null": "Never null"},
    {"field": "guided_low", "meaning": "Low end of the guided band", "when_null": "A point guide has no band"},
    {"field": "guided_high", "meaning": "High end of the guided band", "when_null": "A point guide has no band"},
    {"field": "actual_value", "meaning": "Reported figure", "when_null": "Guidance was dropped before a figure was reported"},
    {"field": "label", "meaning": "Outcome: met, exceeded, missed, or dropped", "when_null": "Never null"},
    {"field": "guidance_quote", "meaning": "Promise, verbatim from the filing", "when_null": "Never null. A row without it is left out"},
    {"field": "guidance_source_url", "meaning": "Filing that set the guidance", "when_null": "Never null"},
    {"field": "guidance_as_of", "meaning": "Date of the promise", "when_null": "Never null"},
    {"field": "actual_quote", "meaning": "Later filing, verbatim", "when_null": "Never null"},
    {"field": "actual_source_url", "meaning": "Filing that reported the actual", "when_null": "Never null"},
    {"field": "actual_as_of", "meaning": "Date of the result", "when_null": "Never null"},
    {"field": "reviewed_by", "meaning": "Analyst who accepted the row", "when_null": "Reviewer id was not stored"},
    {"field": "reviewed_at", "meaning": "Day the row was accepted", "when_null": "Review date was not stored"},
]


def eval_corpus_contract() -> Dict[str, Any]:
    """Public description of the evaluation file. No row text."""
    return {
        "product": "CiteAlpha Data",
        "feature": "eval_corpus",
        "title": "Guidance evaluation file",
        "inclusion": (
            "Analyst-reviewed companies only. A row is included when both citations "
            "are stored: the guidance quote with its date and link, and the later "
            "filing quote with its date and link. Pending rows are left out."
        ),
        "source": "The same stored outcomes as the point-in-time file. No second extract.",
        "path": "/api/data/export/eval",
        "formats": ["json", "csv"],
        "license": "Enterprise data file",
        "fields": EVAL_FIELDS,
        "disclaimer": "Not investment advice. Each row is a cited delivery record.",
    }


def eval_row_from_outcome(company: Dict[str, Any], outcome: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """One evaluation row, or None when the stored outcome is not citeable enough."""
    if company.get("data_quality") != "hand_labeled":
        return None
    label = str(outcome.get("label") or "")
    if not label or label in _EVAL_SKIP_LABELS:
        return None
    guidance_url = str(outcome.get("guidance_source_url") or "").strip()
    guidance_quote = str(outcome.get("guidance_quote") or "").strip()
    guidance_as_of = str(outcome.get("guidance_as_of") or "").strip()
    actual_url = str(outcome.get("source_url") or "").strip()
    actual_quote = str(outcome.get("quote_span") or "").strip()
    actual_as_of = str(outcome.get("as_of") or "").strip()
    if not all((guidance_url, guidance_quote, guidance_as_of, actual_url, actual_quote, actual_as_of)):
        return None
    if outcome.get("actual_value") is None and label != "dropped":
        return None
    metric = str(outcome.get("metric") or "").strip()
    period = str(outcome.get("period") or "").strip()
    if not metric or not period:
        return None
    from app.data.metric_catalog import display_name_for

    company_id = str(company.get("company_id") or "")
    name = str(company.get("name") or company.get("ticker") or company_id)
    metric_name = display_name_for(metric)
    return {
        "row_id": f"{company_id}|{period}|{metric}|{guidance_as_of}",
        "task": "guidance_vs_actual",
        "question": (
            f"What did {name} guide for {metric_name} in {period}, "
            "and what did the later filing report?"
        ),
        "company_id": company_id,
        "ticker": company.get("ticker") or "",
        "name": name,
        "period": period,
        "metric": metric,
        "metric_name": metric_name,
        "guided_low": outcome.get("guided_low"),
        "guided_high": outcome.get("guided_high"),
        "actual_value": outcome.get("actual_value"),
        "label": label,
        "guidance_quote": guidance_quote,
        "guidance_source_url": guidance_url,
        "guidance_as_of": guidance_as_of,
        "actual_quote": actual_quote,
        "actual_source_url": actual_url,
        "actual_as_of": actual_as_of,
        "data_quality": "hand_labeled",
        "reviewed_by": outcome.get("reviewed_by") or None,
        "reviewed_at": outcome.get("reviewed_at") or None,
    }


def eval_corpus_export(
    *,
    format: str = "json",
    limit: int = 500,
    in_scope: Optional[Callable[[str], bool]] = None,
) -> Dict[str, Any]:
    """Evaluation file over stored hand-labeled outcomes. Does not fetch or score."""
    fmt = (format or "json").lower()
    limit = max(1, min(int(limit), 5000))
    rows: List[Dict[str, Any]] = []
    for c in repository.list_company_summaries():
        if in_scope is not None and not in_scope(c.id):
            continue
        try:
            detail = repository.get_company_gci(c.id)
        except Exception:
            continue
        company = {
            "company_id": c.id,
            "ticker": c.ticker,
            "name": detail.name,
            "data_quality": detail.data_quality,
        }
        for o in detail.outcomes:
            row = eval_row_from_outcome(
                company,
                {
                    "period": o.period,
                    "metric": o.metric,
                    "label": o.label,
                    "guided_low": o.guided_low,
                    "guided_high": o.guided_high,
                    "actual_value": o.actual_value,
                    "guidance_source_url": o.guidance_source_url,
                    "guidance_quote": o.guidance_quote,
                    "guidance_as_of": o.guidance_as_of,
                    "source_url": o.source_url,
                    "quote_span": o.quote_span,
                    "as_of": o.as_of,
                    "reviewed_by": o.reviewed_by,
                    "reviewed_at": o.reviewed_at,
                },
            )
            if row is None:
                continue
            rows.append(row)
            if len(rows) >= limit:
                break
        if len(rows) >= limit:
            break

    meta = {
        "product": "CiteAlpha Data",
        "export": "eval_corpus",
        "format": fmt,
        "row_count": len(rows),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "inclusion": eval_corpus_contract()["inclusion"],
        "disclaimer": "Not investment advice. Each row is a cited delivery record.",
    }
    if fmt == "json":
        return {**meta, "rows": rows}
    if fmt == "csv":
        buf = io.StringIO()
        fields = [
            "row_id",
            "task",
            "question",
            "company_id",
            "ticker",
            "name",
            "period",
            "metric",
            "metric_name",
            "guided_low",
            "guided_high",
            "actual_value",
            "label",
            "guidance_quote",
            "guidance_source_url",
            "guidance_as_of",
            "actual_quote",
            "actual_source_url",
            "actual_as_of",
            "data_quality",
            "reviewed_by",
            "reviewed_at",
        ]
        writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
        return {"meta": meta, "csv": buf.getvalue()}
    return {**meta, "error": "format must be json or csv"}


def vernacular_digest(company_id: str, lang: str = "hi") -> Dict[str, Any]:
    """Factual earnings digest with source links — hi + en."""
    detail = repository.get_company_gci(company_id)
    led = company_ledger_filtered(company_id)
    open_n = len(led.get("open_promises") or [])
    closed = led.get("closed_promises") or []
    missed = sum(1 for r in closed if r.get("status") == "missed")
    met = sum(1 for r in closed if r.get("status") in ("met", "exceeded"))

    en = (
        f"{detail.name} ({detail.ticker}): GCI {detail.gci_score}. "
        f"Closed guidance rows: {len(closed)} ({met} met/exceeded, {missed} missed). "
        f"Open promises: {open_n}. Based on primary disclosure — not a forecast."
    )
    hi = (
        f"{detail.name} ({detail.ticker}): GCI {detail.gci_score}. "
        f"बंद मार्गदर्शन: {len(closed)} ({met} पूरे, {missed} चूके). "
        f"खुले वादे: {open_n}. प्राथमिक स्रोत पर आधारित — पूर्वानुमान नहीं।"
    )
    text = hi if lang == "hi" else en
    sources = [
        {"period": r.get("period"), "metric": r.get("metric"), "url": r.get("source_url")}
        for r in closed[:5]
        if r.get("source_url")
    ]
    return {
        "product": "CiteAlpha Cite",
        "feature": "vernacular_digest",
        "company_id": company_id,
        "lang": lang,
        "text": text,
        "text_en": en,
        "text_hi": hi,
        "sources": sources,
        "status": "factual_template",
        "disclaimer": "Not investment advice.",
    }


# --- P5 Stretch ---


def narrative_consistency_index(company_id: str) -> Dict[str, Any]:
    """Cross-doc consistency flags — on-wedge stub using audit flags."""
    detail = repository.get_company_gci(company_id)
    flags = list(detail.audit_flags or [])
    conflicts: List[Dict[str, Any]] = []
    for ev in detail.revision_timeline or []:
        if ev.get("kind") in ("restatement", "definition_shift", "withdrawn"):
            conflicts.append(
                {
                    "kind": ev.get("kind"),
                    "period": ev.get("period"),
                    "metric": ev.get("metric"),
                    "detail": ev.get("detail"),
                    "source_url": ev.get("source_url"),
                }
            )
    score = 100
    score -= 15 * sum(1 for f in flags if f == "guidance_withdrawal")
    score -= 15 * sum(1 for f in flags if f == "restatement")
    score -= 10 * sum(1 for f in flags if f == "definition_shift")
    score = max(0, min(100, score))
    return {
        "product": "CiteAlpha Score",
        "feature": "narrative_consistency_index",
        "company_id": company_id,
        "ticker": detail.ticker,
        "nci_score": score,
        "audit_flags": flags,
        "conflicts": conflicts[:20],
        "status": "beta",
        "gate": "Requires hand_labeled cross-doc store for production claims",
        "disclaimer": "Not investment advice. Not a forensic accounting score.",
    }


def kpi_dictionary(sector: Optional[str] = None) -> Dict[str, Any]:
    """India sector metric ontology from catalog."""
    from app.data.metric_catalog import list_metrics

    metrics = list_metrics(sector)
    families: Dict[str, List[str]] = {}
    for m in metrics:
        fam = m.get("family") or "other"
        families.setdefault(fam, []).append(m["id"])
    return {
        "product": "CiteAlpha Data",
        "feature": "kpi_dictionary",
        "sector_filter": sector,
        "metric_count": len(metrics),
        "families": families,
        "metrics": metrics,
        "note": "Normalization layer for India disclosure variants — infrastructure SKU.",
    }


def extraction_workbench_status() -> Dict[str, Any]:
    """Ops workbench stub — pending extract + review queue depth."""
    from app.services.throughput import desk_throughput

    tp = desk_throughput()
    backlog = tp.get("backlog") or {}
    pending = backlog.get("pending_extract_batches") or 0
    return {
        "product": "Extraction Workbench",
        "status": "internal_preview",
        "throughput": tp,
        "pending_extract_batches": pending,
        "gate": "Sell when labeling ops stable 90 days",
        "note": "SaaS packaging for captive research factories — not GA.",
    }


def trust_badge_channel(ticker: str) -> Dict[str, Any]:
    """Broker GCI badge channel metadata (wraps badge endpoint)."""
    row = repository.resolve_ticker_summary(ticker)
    if row is None:
        return {"status": "not_found", "ticker": ticker}
    return {
        "product": "GCI badge",
        "channel": "white_label",
        "ticker": row["ticker"],
        "company_id": row["id"],
        "gci_score": row["gci_score"],
        "embed_path": f"/api/badge/{row['ticker']}",
        "svg_path": f"/api/badge/{row['ticker']}/svg",
        "gate": "SEBI-reviewed badge copy + partner MSA before retail embed",
        "disclaimer": "Not investment advice. Factual guidance-delivery metric.",
    }
