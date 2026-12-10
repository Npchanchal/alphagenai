"""Priority walk of NSE/BSE listings: ingest → extract → classify.

Order: flagship (Sensex ∪ Nifty 50 ∪ Nifty Bank ∪ seeded deep names) → rest of
Nifty 500 → rest of India Top 1000 → rest of NSE → BSE-only. Cohorts are disjoint slices of the one
listing master, so a scrip in several indexes is walked once. A lookback without
a metric+number promise stamps ``no_quantified_guidance``. Unsearched names stay
``listed_only``.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Sequence

from app.data.india_listings import india_equity_universe
from app.data.universe import NIFTY50_BEYOND_SENSEX, SENSEX_30
from app.services.coverage import (
    LISTED_ONLY,
    NO_QUANTIFIED_GUIDANCE,
    OPEN_PERIOD,
    SCORED,
    coverage_counts,
    load_coverage,
    note_discovery,
    published_status,
    stamp_coverage,
)
from app.services.exchange_filings import (
    GUIDANCE_DOC_TYPES,
    budget_remaining,
    discovery_since,
    ingest_company_urls,
)
from app.services import disclosures
from app.services.extract_pipeline import (
    _accepted_docs,
    ensure_company_record,
    llm_budget_used,
    maybe_promote_extracted,
)


def extract_enabled() -> bool:
    """Store-first catch-up sets ``INTELLENS_INDIA_COVERAGE_EXTRACT=0``; default on."""
    return os.environ.get("INTELLENS_INDIA_COVERAGE_EXTRACT", "1").strip().lower() not in (
        "0",
        "false",
        "no",
    )

COHORTS = ("nifty50", "nifty500", "in1000", "nse_all", "bse_only")

_FLAGSHIP_INDEXES = frozenset({"SENSEX", "NIFTY50", "NIFTYBANK"})


def _cohort_of(row: Dict[str, Any], deep_ids: frozenset) -> str:
    ix = set(row.get("index_ids") or [])
    if row["id"] in deep_ids or ix & _FLAGSHIP_INDEXES:
        return "nifty50"
    if "NIFTY500" in ix:
        return "nifty500"
    if "IN1000" in ix:
        return "in1000"
    if "NSE_ALL" in ix:
        return "nse_all"
    return "bse_only"


def cohort_partition() -> Dict[str, List[str]]:
    """Every listing id in exactly one cohort, in universe order."""
    deep_ids = frozenset(cid for cid, *_ in list(SENSEX_30) + list(NIFTY50_BEYOND_SENSEX))
    out: Dict[str, List[str]] = {name: [] for name in COHORTS}
    for row in india_equity_universe():
        out[_cohort_of(row, deep_ids)].append(row["id"])
    return out


def cohort_ids(cohort: str) -> List[str]:
    """One cohort, ``all``, or a comma list such as ``nifty50,nifty500``."""
    parts = cohort_partition()
    if cohort == "all":
        return [cid for name in COHORTS for cid in parts[name]]
    names = [c.strip() for c in cohort.split(",") if c.strip()]
    unknown = [c for c in names if c not in parts]
    if unknown or not names:
        raise ValueError(f"unknown cohort: {cohort}")
    return [cid for name in names for cid in parts[name]]


def _has_rows(company_id: str) -> bool:
    from app.data.seed import get_data

    return bool((get_data().get("outcomes") or {}).get(company_id))


def _labeled_ids() -> set:
    """Hand-labeled dossiers keep their published rows, so the model is not spent on them."""
    from app.data.seed import get_data

    return {
        str(c["id"])
        for c in (get_data().get("companies") or [])
        if c.get("data_quality") == "hand_labeled"
    }


def _model_budget_left() -> int:
    from app.services.extract_pipeline import llm_daily_cap

    return max(0, llm_daily_cap() - llm_budget_used())


def _companies_with_stored_filings(ids: Sequence[str]) -> List[str]:
    """Names in ``ids`` that already have a readable filing, in that same order.

    A long filing keeps its body in ``text_file`` (or S3) and only a short preview
    on the row, so either the preview or the external body counts.
    """
    from app.data import doc_store

    wanted = set(ids)
    labeled = _labeled_ids()
    found = set()
    for doc in doc_store.list_documents(hydrate=False):
        cid = str(doc.get("company_id") or "")
        if cid not in wanted or cid in found or cid in labeled:
            continue
        if doc.get("review_status") not in (None, "accepted"):
            continue
        if doc.get("source") == "hand_labeled_period_pack":
            continue
        text = str(doc.get("text") or "")
        if "auto corpus pack" in text.lower():
            continue
        chars = len(text.strip())
        try:
            chars = max(chars, int(doc.get("text_chars") or 0))
        except (TypeError, ValueError):
            pass
        if chars >= 40 or doc.get("text_file"):
            found.add(cid)
    return [cid for cid in ids if cid in found]


def _has_exchange_filing(company_id: str) -> bool:
    from app.data import doc_store

    return any(
        d.get("source") == "exchange_filing"
        and d.get("doc_type") in GUIDANCE_DOC_TYPES
        and (d.get("text") or "").strip()
        for d in doc_store.list_documents(company_id=company_id, hydrate=False)
    )


def _has_promise(company_id: str) -> bool:
    from app.data.seed import get_data
    from app.services.guidance_review import _promise_distinct

    rows = (get_data().get("outcomes") or {}).get(company_id) or []
    for row in rows:
        if row.get("actual_value") is None and row.get("guided_value") is not None:
            return True
        if _promise_distinct(row):
            return True
    return False


def classify_company(
    company_id: str,
    *,
    lookback_complete: bool = False,
) -> str:
    status = published_status(company_id)
    if (
        lookback_complete
        and status not in (SCORED, OPEN_PERIOD)
        and not _has_rows(company_id)
        and not _has_promise(company_id)
    ):
        stamp_coverage(
            company_id,
            NO_QUANTIFIED_GUIDANCE,
            reason="lookback_no_metric_number",
            lookback_complete=True,
        )
        return NO_QUANTIFIED_GUIDANCE
    if status != LISTED_ONLY:
        stamp_coverage(company_id, status, lookback_complete=lookback_complete)
    return status


def process_company(
    company_id: str,
    *,
    live: bool = False,
    extract: bool = True,
    classify: bool = True,
    fixture_text: Optional[str] = None,
    discover: Optional[bool] = None,
) -> Dict[str, Any]:
    ingest = ingest_company_urls(
        company_id,
        live=live,
        fixture_text=fixture_text,
        discover=live if discover is None else discover,
    )
    fetched = any(r.get("ok") for r in ingest.get("results") or [])
    has_docs = fetched or bool(_accepted_docs(company_id))
    extracted: Dict[str, Any] = {}
    if extract and has_docs:
        if disclosures.enabled():
            company = ensure_company_record(company_id) or {}
            extracted = disclosures.process_company(
                company_id, market_id="IN", company_name=str(company.get("name") or company_id)
            )
        else:
            # Paused or unconfigured: leave the filings unread. The shell extractor
            # does not match a later actual, so it is not a second writer.
            extracted = {"budget_out": True, "model_unavailable": True}
    if has_docs:
        maybe_promote_extracted(company_id)
    # A lookback is complete only when filings were searched and every chunk was read.
    # Store-first rolls (extract=False) must not stamp lookback_complete.
    read_all = (
        bool(extract)
        and not extracted.get("budget_out")
        and not extracted.get("failed")
    )
    status = (
        classify_company(
            company_id, lookback_complete=_has_exchange_filing(company_id) and read_all
        )
        if classify
        else published_status(company_id)
    )
    return {
        "company_id": company_id,
        "ingest": ingest,
        "extract": extracted,
        "coverage_status": status,
    }


def roll_cohort(
    cohort: str = "nifty50",
    *,
    limit: Optional[int] = None,
    live: bool = False,
    extract: bool = True,
    fixture_text: Optional[str] = None,
    company_ids: Optional[Sequence[str]] = None,
    discover: Optional[bool] = None,
) -> Dict[str, Any]:
    ids = list(company_ids) if company_ids is not None else cohort_ids(cohort)
    if limit is not None and limit > 0:
        ids = ids[:limit]
    results = [
        process_company(
            cid, live=live, extract=extract, fixture_text=fixture_text, discover=discover
        )
        for cid in ids
    ]
    counts = coverage_counts(ids)
    return {
        "ok": True,
        "cohort": cohort,
        "processed": len(ids),
        "live": live,
        "as_of": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "coverage": counts,
        "listed_only": counts.get(LISTED_ONLY, 0),
        "results": results,
    }


def _nse_ids(cohort: str) -> List[str]:
    nse = {
        r["id"]
        for r in india_equity_universe()
        if "NSE_ALL" in (r.get("index_ids") or []) and r.get("ticker")
    }
    return [cid for cid in cohort_ids(cohort) if cid in nse]


def _bse_only_ids(cohort: str) -> List[str]:
    """Main-board names with no NSE listing; discovered via web search / issuer IR only."""
    bse = {
        r["id"]
        for r in india_equity_universe()
        if "NSE_ALL" not in (r.get("index_ids") or [])
    }
    return [cid for cid in cohort_ids(cohort) if cid in bse]


def _walk_ids(cohort: str) -> List[str]:
    """NSE symbols first (announcements API), then BSE-only (web search + issuer IR)."""
    nse = _nse_ids(cohort)
    nse_set = set(nse)
    return nse + [cid for cid in _bse_only_ids(cohort) if cid not in nse_set]


def roll_daily(
    cohort: str = "all",
    *,
    max_companies: Optional[int] = None,
    extract: Optional[bool] = None,
) -> Dict[str, Any]:
    """Read stored filings first, then search the names that still have none.

    A name with a filing already on file is read even when the discovery cap is
    spent. The model cap stops that read. NSE names still to be searched use the
    announcements API. BSE-only names use web search and issuer IR (BSE's
    announcement API is not used). Dual-listed content is stored under its
    source URL host; the same PDF is not fetched twice.
    """
    do_extract = extract_enabled() if extract is None else extract
    seen = load_coverage().get("companies") or {}
    ids = _walk_ids(cohort)
    order = {cid: i for i, cid in enumerate(ids)}
    since = discovery_since()

    def walk_key(cid: str) -> tuple:
        row = seen.get(cid) or {}
        reached = str(row.get("lookback_since") or "9999") <= since
        return (reached, str(row.get("last_discovery") or ""), order[cid])

    ids.sort(key=walk_key)
    stored = _companies_with_stored_filings(ids) if do_extract else []
    stored_set = set(stored)
    labeled = _labeled_ids()
    processed: List[Dict[str, Any]] = []
    stopped = "walked_all"
    _PROGRESS.update(
        running=True, cohort=cohort, started_at=_now(), total=len(ids), done=0,
        current=None, current_started_at=None, recent=[], extract=do_extract,
    )
    from app.services import pipeline_runs

    pipeline_runs.set_progress(
        "india_coverage",
        {
            "running": True,
            "label": "India coverage walk",
            "cohort": cohort,
            "started_at": _PROGRESS["started_at"],
            "total": len(ids),
            "done": 0,
            "extract": do_extract,
        },
        force=True,
    )

    def _record(cid: str, *, live: bool, discover: bool, extract: bool) -> bool:
        """Process one name. False means the model budget stopped the walk."""
        nonlocal stopped
        _PROGRESS.update(current=cid, current_started_at=_now())
        out = process_company(cid, live=live, extract=extract, discover=discover)
        read = out.get("extract") or {}
        # budget_out is the daily cap or a paused model. One failed chunk is retried next run.
        capped = bool(extract) and bool(read.get("budget_out"))
        incomplete = capped or bool(read.get("failed"))
        if discover:
            note_discovery(cid, since=None if incomplete else since)
        row = {
            "company_id": cid,
            "coverage_status": out["coverage_status"],
            "new_filings": sum(
                1 for r in out["ingest"].get("results") or [] if r.get("action") == "upserted"
            ),
        }
        processed.append(row)
        step = {**row, "llm_calls": int(read.get("llm_calls") or 0), "finished_at": _now()}
        _PROGRESS["done"] = len(processed)
        _PROGRESS["recent"] = ([step] + _PROGRESS["recent"])[:10]
        print(json.dumps({"india_coverage_step": {**step, "n": len(processed), "of": len(ids)}}), flush=True)
        pipeline_runs.set_progress(
            "india_coverage",
            {
                "running": True,
                "label": "India coverage walk",
                "cohort": cohort,
                "started_at": _PROGRESS.get("started_at"),
                "total": len(ids),
                "done": len(processed),
                "current": cid,
                "extract": do_extract,
                "recent": _PROGRESS["recent"][:5],
                "new_filings": sum(p["new_filings"] for p in processed),
                "llm_calls": sum(int(p.get("llm_calls") or 0) for p in _PROGRESS["recent"]),
            },
        )
        if capped:
            stopped = "model_budget"
            return False
        return True

    try:
        for cid in stored:
            if max_companies is not None and len(processed) >= max_companies:
                stopped = "max_companies"
                break
            if _model_budget_left() <= 0:
                stopped = "model_budget"
                break
            if not _record(cid, live=False, discover=False, extract=True):
                break
        else:
            for cid in ids:
                if cid in stored_set:
                    continue
                if max_companies is not None and len(processed) >= max_companies:
                    stopped = "max_companies"
                    break
                if budget_remaining("fetch") <= 0 or budget_remaining("discovery") <= 0:
                    stopped = "daily_budget"
                    break
                if do_extract and _model_budget_left() <= 0:
                    stopped = "model_budget"
                    break
                if not _record(cid, live=True, discover=True, extract=do_extract and cid not in labeled):
                    break
    finally:
        _PROGRESS.update(running=False, current=None, current_started_at=None, finished_at=_now(),
                         stopped=stopped)
    ledger_rows = disclosures.log_moves(
        [p["company_id"] for p in processed],
        lead=(
            f"Filing walk read exchange filings since {since} "
            "and matched promises to reported results."
        ),
    )
    counts = coverage_counts([p["company_id"] for p in processed])
    finished = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    report = {
        "ok": True,
        "cohort": cohort,
        "processed": len(processed),
        "new_filings": sum(p["new_filings"] for p in processed),
        "stopped": stopped,
        "extract": do_extract,
        "ledger_rows": ledger_rows,
        "coverage": counts,
        "as_of": finished,
        "results": processed,
    }
    pipeline_runs.record_run(
        "india_coverage",
        {
            "ok": True,
            "started_at": _PROGRESS.get("started_at"),
            "finished_at": finished,
            "cohort": cohort,
            "processed": len(processed),
            "new_filings": report["new_filings"],
            "stopped": stopped,
            "extract": do_extract,
            "ledger_rows": ledger_rows,
            "label": "India coverage walk",
        },
    )
    return report


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


_PROGRESS: Dict[str, Any] = {"running": False, "recent": []}


def coverage_progress() -> Dict[str, Any]:
    """Where today's roll is, and how much of each daily budget is spent."""
    from app.services import exchange_filings as ef
    from app.services import ir_discovery
    from app.services.extract_pipeline import llm_daily_cap
    from app.services.llm_client import llm_rate_per_min

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    cohort = _PROGRESS.get("cohort") or os.environ.get("INTELLENS_INDIA_COVERAGE_COHORT", "all")
    ids = _walk_ids(cohort)
    since = discovery_since()
    seen = load_coverage().get("companies") or {}
    searched_today = sum(1 for cid in ids if (seen.get(cid) or {}).get("last_discovery") == today)
    lookback_reached = sum(
        1
        for cid in ids
        if str((seen.get(cid) or {}).get("lookback_since") or "9999") <= since
    )
    archive_pending = 0
    try:
        from app.services import filing_archive

        archive_pending = int(filing_archive.status().get("pending") or 0)
    except Exception:
        archive_pending = 0

    def spent(cap: int, remaining: int) -> Dict[str, int]:
        return {"used": cap - remaining, "cap": cap}

    return {
        "as_of": _now(),
        "roll": {k: v for k, v in _PROGRESS.items()},
        "cohort": cohort,
        "cohort_size": len(ids),
        "nse_count": len(_nse_ids(cohort)),
        "bse_only_count": len(_bse_only_ids(cohort)),
        "searched_today": searched_today,
        "discovery_since": since,
        "lookback_reached": lookback_reached,
        "lookback_remaining": max(0, len(ids) - lookback_reached),
        "extract_enabled": extract_enabled(),
        "archive_pending": archive_pending,
        "budgets_today": {
            "filing_fetch": spent(ef.daily_fetch_cap(), budget_remaining("fetch")),
            "filing_discovery": spent(ef.daily_discovery_cap(), budget_remaining("discovery")),
            "ai_extraction_calls": {"used": llm_budget_used(), "cap": llm_daily_cap()},
            "web_searches": {"used": int(ef._web_ledger()["used"]), "cap": ef.web_search_daily_cap()},
            "issuer_site_crawls": {"used": int(ir_discovery._ledger()["used"]), "cap": ir_discovery.ir_crawl_daily_cap()},
        },
        "ai_rate_per_min": llm_rate_per_min(),
    }


def run_daily_from_env() -> Optional[Dict[str, Any]]:
    """Daily roll gated by INTELLENS_INDIA_COVERAGE; live fetch needs INTELLENS_FILING_LIVE."""

    def _on(name: str) -> bool:
        return os.environ.get(name, "").strip().lower() in ("1", "true", "yes")

    if not _on("INTELLENS_INDIA_COVERAGE"):
        return None
    cohort = os.environ.get("INTELLENS_INDIA_COVERAGE_COHORT", "all")
    raw_limit = os.environ.get("INTELLENS_INDIA_COVERAGE_LIMIT", "").strip()
    limit = int(raw_limit) if raw_limit else None
    if not _on("INTELLENS_FILING_LIVE"):
        report = roll_cohort(cohort, limit=limit, live=False, extract=extract_enabled())
        return {k: v for k, v in report.items() if k != "results"}
    report = roll_daily(cohort, max_companies=limit, extract=extract_enabled())
    return {k: v for k, v in report.items() if k != "results"}


def universe_coverage(ids: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    if ids is None:
        ids = [r["id"] for r in india_equity_universe()]
    listed = list(ids)
    counts = coverage_counts(listed)
    return {
        "as_of": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": counts,
        "listed_only": counts.get(LISTED_ONLY, 0),
    }
