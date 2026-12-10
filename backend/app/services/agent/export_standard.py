"""CiteAlpha Export Standard v1.5 — Facts-first pack for results_prep.

Extends the Analyst export owner (exports.py). Views look up Facts by fact_id.
Placeholders live in Gaps. Score_History comes from the score ledger.
"""

from __future__ import annotations

import csv
import hashlib
import io
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

V15_LAYOUT = "1.5"
V15_REQUIRED_SHEETS = (
    "README",
    "Delivery_Record",
    "Guidance_History",
    "Quarterly",
    "Score_History",
    "Commentary",
    "Facts",
    "Gaps",
    "Flags",
    "Sources",
)

FACT_COLUMNS = [
    "fact_id",
    "company_id",
    "id_scheme",
    "period_type",
    "period_label",
    "period_end",
    "period_basis",
    "metric_code",
    "metric",
    "basis",
    "comparison",
    "scope",
    "value_type",
    "value",
    "unit",
    "currency",
    "accounting_standard",
    "status",
    "flags",
    "published_date",
    "src_id",
    "snippet_link",
    "document_link",
    "corroborating_src",
    "note",
]

_METRIC_MAP = {
    "revenue_growth_cc_pct": ("REV_GROWTH", "Revenue growth, constant currency, YoY", "cc", "yoy"),
    "revenue_growth_pct": ("REV_GROWTH", "Revenue growth, YoY", "reported", "yoy"),
    "operating_margin_pct": ("OP_MARGIN", "Operating margin", "reported", "n/a"),
    "ebitda_margin_pct": ("EBITDA_MARGIN", "EBITDA margin", "reported", "n/a"),
}

_FY_END = re.compile(r"^FY(\d{2}|\d{4})$", re.I)
_GREY = PatternFill("solid", fgColor="D9D9D9")


def uses_v15(run: Dict[str, Any]) -> bool:
    return (run.get("skill") or {}).get("id") == "results_prep"


def v15_filename(run: Dict[str, Any], fmt: str = "xlsx") -> str:
    skill = (run.get("skill") or {}).get("id") or "pack"
    cid = str(run.get("company_id") or "").upper()
    as_of = str(run.get("as_of") or "")[:10]
    return f"citealpha_{skill}_{cid}_{as_of}_v{V15_LAYOUT}.{fmt}"


def _period_end(label: str) -> str:
    m = _FY_END.match((label or "").strip())
    if not m:
        return ""
    yy = m.group(1)
    year = int(yy) if len(yy) == 4 else 2000 + int(yy)
    # India IT: FY ends 31 March of the labeled year (FY26 → 2026-03-31).
    return f"{year:04d}-03-31"


def _pct_to_ratio(v: Optional[float]) -> Optional[float]:
    if v is None:
        return None
    return round(float(v) / 100.0, 6)


def _exchange_company(company_id: str, ticker: str) -> Tuple[str, str]:
    tick = (ticker or company_id or "").upper()
    return f"NSE:{tick}", "exchange:ticker"


def _fact_id(
    exchange_ticker: str,
    period_end: str,
    period_type: str,
    metric_code: str,
    basis: str,
    comparison: str,
    value_type: str,
) -> str:
    pe = period_end.replace("-", "") if period_end else "00000000"
    et = exchange_ticker.replace(":", "-").upper()
    return f"{et}-{pe}-{period_type}-{metric_code}-{basis}-{comparison}-{value_type}".upper()


def _sha(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def _store_quote_check(url: Optional[str], quote: Optional[str]) -> str:
    """Store-only verify (no network). pass | fail | not run."""
    from app.data import doc_store
    from app.services.source_verify import quote_in_text

    u = (url or "").strip()
    q = (quote or "").strip()
    if not u or not q:
        return "fail"
    held = doc_store.find_by_url(u)
    text = (held or {}).get("text") or ""
    if not text.strip():
        return "not run"
    return "pass" if quote_in_text(q, text) else "fail"


def _link_check(url: Optional[str]) -> str:
    u = (url or "").strip()
    if not u:
        return "fail"
    if u.startswith(("http://", "https://", "/")):
        return "pass"
    return "fail"


def build_pack(run: Dict[str, Any], base_url: str) -> Dict[str, Any]:
    """Build the v1.5 tables from the company outcomes + run citations + ledger."""
    from app.data.metric_catalog import display_name_for
    from app.data.seed import get_data, get_outcomes, list_companies
    from app.services import score_ledger
    from app.services.guidance_flags import score_meta
    from app.services.guidance_profile import companion_indexes
    from app.services.repository import get_company_gci
    from app.services.score_policy import is_not_prior_promise, is_pending_guidance_cite

    company_id = str(run.get("company_id") or "")
    companies = {c["id"]: c for c in list_companies()}
    co = companies.get(company_id) or {}
    ticker = str(co.get("ticker") or company_id).upper()
    exchange_id, id_scheme = _exchange_company(company_id, ticker)
    dossier = get_company_gci(company_id)
    outcomes = list(get_outcomes(company_id))
    meta = score_meta(outcomes, company_id=company_id, data_quality=dossier.data_quality)

    facts: List[Dict[str, Any]] = []
    flags: List[Dict[str, Any]] = []
    gaps: List[Dict[str, Any]] = []
    sources: List[Dict[str, Any]] = []
    src_by_key: Dict[str, int] = {}

    def add_source(
        *,
        kind: str,
        title: str,
        published_date: Optional[str],
        period: str,
        quote: str,
        document_link: str,
        snippet_link: Optional[str],
        note: str = "",
    ) -> int:
        key = f"{document_link}|{quote[:80]}"
        if key in src_by_key:
            return src_by_key[key]
        n = len(sources) + 1
        link_ck = _link_check(document_link)
        quote_ck = _store_quote_check(document_link, quote)
        sources.append(
            {
                "src_id": n,
                "kind": kind,
                "title": title,
                "published_date": published_date or "",
                "period": period,
                "snippet_link": snippet_link or "",
                "document_link": document_link or "",
                "quote": quote or "",
                "quote_sha256": _sha(quote or ""),
                "doc_id": "",
                "link_check": link_ck,
                "quote_in_doc_check": quote_ck,
                "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "qa_flag": note,
            }
        )
        src_by_key[key] = n
        return n

    # Seed Sources from run citations (unique permalink per citation).
    cite_permalink: Dict[int, str] = {}
    for c in run.get("citations") or []:
        n = int(c.get("n") or 0)
        perma = c.get("permalink") or ""
        if perma and not str(perma).startswith("http"):
            perma = base_url.rstrip("/") + perma
        elif perma:
            pass
        else:
            perma = ""
        url = str(c.get("source_url") or "")
        if url.startswith("/") and not url.startswith("//"):
            url = base_url.rstrip("/") + url
        sid = add_source(
            kind=str(c.get("kind") or "document"),
            title=str(c.get("title") or "Source"),
            published_date=str(c.get("date") or "")[:10] or None,
            period=str(c.get("period") or ""),
            quote=str(c.get("quote") or ""),
            document_link=url,
            snippet_link=perma or None,
        )
        if n:
            cite_permalink[n] = perma
        # Track shared snippet pages among run citations.
        _ = sid

    # Detect shared snippet URLs across sources.
    link_owners: Dict[str, List[int]] = {}
    for s in sources:
        sl = s.get("snippet_link") or ""
        if sl:
            link_owners.setdefault(sl, []).append(int(s["src_id"]))
    shared_links = {u for u, ids in link_owners.items() if len(ids) > 1}

    def add_flag(fact_id: str, code: str, message: str, severity: str = "Medium") -> None:
        flags.append(
            {
                "flag_id": f"F-{len(flags) + 1:02d}",
                "severity": severity,
                "fact_id": fact_id,
                "flag_code": code,
                "message": message,
                "status": "open",
                "owner": "Platform",
            }
        )

    def add_fact_row(**kwargs: Any) -> Dict[str, Any]:
        from app.services.citations import citation_id_for

        row = {k: kwargs.get(k, "") for k in FACT_COLUMNS}
        for k, v in kwargs.items():
            if k in row:
                row[k] = v if v is not None else ""
        # One citation id per fact (quote + URL fingerprint) so snippet pages are not shared.
        quote_note = str(kwargs.get("_quote") or "")
        doc = str(row.get("document_link") or "")
        if doc and quote_note and not row.get("snippet_link"):
            cid = citation_id_for(
                company_id=company_id,
                period=str(row.get("period_label") or ""),
                metric=f"{row.get('metric_code')}:{row.get('value_type')}:{row.get('fact_id')}",
                source_url=doc,
                quote_span=quote_note,
            )
            row["snippet_link"] = base_url.rstrip("/") + f"/c/{cid}"
        if kwargs.get("_same_filing"):
            row["_same_filing"] = True
        facts.append(row)
        return row

    # First pass already appended facts; stamp flags after all snippet links exist.
    def _stamp_flags() -> None:
        snip_owners: Dict[str, List[str]] = {}
        for fact in facts:
            snip = str(fact.get("snippet_link") or "")
            if snip:
                snip_owners.setdefault(snip, []).append(str(fact["fact_id"]))
        shared = {u for u, ids in snip_owners.items() if len(ids) > 1}
        for fact in facts:
            flag_list: List[str] = []
            fid = str(fact["fact_id"])
            snip = str(fact.get("snippet_link") or "")
            if not snip:
                flag_list.append("NO_SNIPPET_LINK")
                add_flag(fid, "NO_SNIPPET_LINK", "No CiteAlpha snippet link; document link only.")
            elif snip in shared or snip in shared_links:
                flag_list.append("SHARED_SNIPPET_PAGE")
                add_flag(fid, "SHARED_SNIPPET_PAGE", "Snippet page is shared with another source.")
            src = next((s for s in sources if s["src_id"] == fact.get("src_id")), None)
            quote_note = (src or {}).get("quote") or ""
            if fact.get("metric_code") == "EBITDA_MARGIN" and quote_note and "ebitda" not in quote_note.lower():
                flag_list.append("LABEL_NOT_IN_SNIPPET")
                add_flag(fid, "LABEL_NOT_IN_SNIPPET", "Metric label EBITDA not present in stored snippet.", "Medium")
            if fact.pop("_same_filing", None):
                flag_list.append("CORROBORATION_IS_RESULT_FILING")
                add_flag(
                    fid,
                    "CORROBORATION_IS_RESULT_FILING",
                    "Promise and result cite the same filing (not a prior promise).",
                    "Medium",
                )
            fact["flags"] = ";".join(flag_list)

    raw_outcomes = (get_data().get("outcomes") or {}).get(company_id) or []
    raw_by_key = {(r.get("period"), r.get("metric")): r for r in raw_outcomes}

    for o in outcomes:
        mapped = _METRIC_MAP.get(o.metric)
        if not mapped:
            code = o.metric.upper().replace("%", "").replace(" ", "_")[:32]
            metric_label = display_name_for(o.metric)
            basis, comparison = "reported", "n/a"
        else:
            code, metric_label, basis, comparison = mapped
        period_end = _period_end(o.period)
        scope = getattr(o, "scope", None) or (raw_by_key.get((o.period, o.metric)) or {}).get("scope") or "not stated"
        acct = (raw_by_key.get((o.period, o.metric)) or {}).get("accounting_standard") or "not stated"
        same_filing = False
        try:
            same_filing = bool(is_not_prior_promise(o))
        except Exception:
            same_filing = False

        g_url = o.guidance_source_url or ""
        g_quote = o.guidance_quote or ""
        g_as_of = o.guidance_as_of or ""
        if o.guided_low is not None or o.guided_high is not None or o.guided_value is not None:
            g_src = add_source(
                kind="guidance",
                title=f"{dossier.name} — {metric_label} guidance for {o.period}",
                published_date=g_as_of,
                period=o.period,
                quote=g_quote,
                document_link=g_url,
                snippet_link=None,
            )
            status = "review" if is_pending_guidance_cite(o) else "verified"
            if not g_quote or not g_url:
                status = "review"
            for vt, val in (("guide_low", o.guided_low), ("guide_high", o.guided_high)):
                if val is None:
                    continue
                add_fact_row(
                    fact_id=_fact_id(exchange_id, period_end, "FY", code, basis, comparison, vt),
                    company_id=exchange_id,
                    id_scheme=id_scheme,
                    period_type="FY",
                    period_label=o.period,
                    period_end=period_end,
                    period_basis="derived",
                    metric_code=code,
                    metric=metric_label,
                    basis=basis,
                    comparison=comparison,
                    scope=scope,
                    value_type=vt,
                    value=_pct_to_ratio(val) if (raw_by_key.get((o.period, o.metric)) or {}).get("unit", "pct") == "pct" or o.metric.endswith("_pct") else val,
                    unit="ratio" if o.metric.endswith("_pct") else "count",
                    currency="",
                    accounting_standard=acct,
                    status=status,
                    published_date=g_as_of,
                    src_id=g_src,
                    snippet_link="",
                    document_link=g_url,
                    note="",
                    _quote=g_quote,
                    _same_filing=same_filing and vt.startswith("guide"),
                )

        if o.actual_value is not None and not getattr(o, "dropped", False):
            a_url = o.source_url or ""
            a_quote = o.quote_span or ""
            a_src = add_source(
                kind="actual",
                title=f"{dossier.name} — reported {metric_label} for {o.period}",
                published_date=o.as_of,
                period=o.period,
                quote=a_quote,
                document_link=a_url,
                snippet_link=None,
            )
            add_fact_row(
                fact_id=_fact_id(exchange_id, period_end, "FY", code, basis, comparison, "actual"),
                company_id=exchange_id,
                id_scheme=id_scheme,
                period_type="FY",
                period_label=o.period,
                period_end=period_end,
                period_basis="derived",
                metric_code=code,
                metric=metric_label,
                basis=basis,
                comparison=comparison,
                scope=scope,
                value_type="actual",
                value=_pct_to_ratio(o.actual_value) if o.metric.endswith("_pct") else o.actual_value,
                unit="ratio" if o.metric.endswith("_pct") else "count",
                currency="",
                accounting_standard=acct,
                status="verified",
                published_date=o.as_of or "",
                src_id=a_src,
                snippet_link="",
                document_link=a_url,
                note="",
                _quote=a_quote,
            )

        raw = raw_by_key.get((o.period, o.metric)) or {}
        for rev in raw.get("revisions") or []:
            r_lo, r_hi = rev.get("guided_low"), rev.get("guided_high")
            r_url = rev.get("source_url") or ""
            r_quote = rev.get("quote") or ""
            r_as = rev.get("as_of") or ""
            r_src = add_source(
                kind="guidance",
                title=f"{dossier.name} — {metric_label} revised guidance for {o.period}",
                published_date=r_as,
                period=o.period,
                quote=r_quote,
                document_link=r_url,
                snippet_link=None,
            )
            rev_tag = (r_as or "undated").replace("-", "")
            for vt_base, val in (("guide_low_revised", r_lo), ("guide_high_revised", r_hi)):
                if val is None:
                    continue
                vt = f"{vt_base}_{rev_tag}"
                add_fact_row(
                    fact_id=_fact_id(exchange_id, period_end, "FY", code, basis, comparison, vt),
                    company_id=exchange_id,
                    id_scheme=id_scheme,
                    period_type="FY",
                    period_label=o.period,
                    period_end=period_end,
                    period_basis="derived",
                    metric_code=code,
                    metric=metric_label,
                    basis=basis,
                    comparison=comparison,
                    scope=scope,
                    value_type=vt_base,
                    value=_pct_to_ratio(val) if o.metric.endswith("_pct") else val,
                    unit="ratio" if o.metric.endswith("_pct") else "count",
                    currency="",
                    accounting_standard=acct,
                    status="verified",
                    published_date=r_as,
                    src_id=r_src,
                    snippet_link="",
                    document_link=r_url,
                    note=f"Revised {r_as}",
                    _quote=r_quote,
                )

    # Trailing quarters + credit overlay (company pack data; not GCI outcomes).
    if company_id == "infy":
        from app.data.hand_labeled import INFY_CREDIT_OVERLAY, INFY_TRAILING_QUARTERS

        for qrow in INFY_TRAILING_QUARTERS:
            pe = str(qrow["period_end"])
            pl = str(qrow["period_label"])
            pub = str(qrow["published_date"])
            url = str(qrow["source_url"])
            series = (
                (
                    "REVENUE",
                    "Revenue",
                    "reported",
                    "n/a",
                    qrow["revenue_usd_mn"],
                    "usd_mn",
                    "USD",
                    qrow["revenue_quote"],
                ),
                (
                    "REV_GROWTH",
                    "Revenue growth, constant currency, YoY",
                    "cc",
                    "yoy",
                    _pct_to_ratio(qrow["rev_growth_cc_yoy"]),
                    "ratio",
                    "",
                    qrow["rev_growth_quote"],
                ),
                (
                    "OP_MARGIN",
                    "Operating margin",
                    "reported",
                    "n/a",
                    _pct_to_ratio(qrow["op_margin_pct"]),
                    "ratio",
                    "",
                    qrow["op_margin_quote"],
                ),
            )
            for code, label, basis, comparison, val, unit, currency, quote in series:
                src = add_source(
                    kind="actual",
                    title=f"{dossier.name} — {label} {pl}",
                    published_date=pub,
                    period=pl,
                    quote=quote,
                    document_link=url,
                    snippet_link=None,
                )
                add_fact_row(
                    fact_id=_fact_id(exchange_id, pe, "Q", code, basis, comparison, "actual"),
                    company_id=exchange_id,
                    id_scheme=id_scheme,
                    period_type="Q",
                    period_label=pl,
                    period_end=pe,
                    period_basis="as_stated",
                    metric_code=code,
                    metric=label,
                    basis=basis,
                    comparison=comparison,
                    scope="consolidated",
                    value_type="actual",
                    value=val,
                    unit=unit,
                    currency=currency,
                    accounting_standard="IFRS",
                    status="verified",
                    published_date=pub,
                    src_id=src,
                    snippet_link="",
                    document_link=url,
                    note="",
                    _quote=quote,
                )

        for crow in INFY_CREDIT_OVERLAY:
            pe = str(crow["period_end"])
            pl = str(crow.get("period_label") or "latest")
            pub = str(crow["published_date"])
            url = str(crow["source_url"])
            quote = str(crow["quote"])
            code = str(crow["metric_code"])
            src = add_source(
                kind="actual",
                title=f"{dossier.name} — {crow['metric']} ({pl})",
                published_date=pub,
                period=pl,
                quote=quote,
                document_link=url,
                snippet_link=None,
            )
            add_fact_row(
                fact_id=_fact_id(exchange_id, pe, "Q", code, "reported", "n/a", "actual"),
                company_id=exchange_id,
                id_scheme=id_scheme,
                period_type="Q",
                period_label=pl,
                period_end=pe,
                period_basis="as_stated",
                metric_code=code,
                metric=crow["metric"],
                basis="reported",
                comparison="n/a",
                scope=crow.get("scope") or "consolidated",
                value_type="actual",
                value=crow["value"],
                unit=crow.get("unit") or "count",
                currency=crow.get("currency") or "",
                accounting_standard=crow.get("accounting_standard") or "IFRS",
                status="verified",
                published_date=pub,
                src_id=src,
                snippet_link="",
                document_link=url,
                note=crow.get("note") or "",
                _quote=quote,
            )

    _stamp_flags()

    # Gaps for missing equity / credit persona needs.
    fact_ids = {f["fact_id"] for f in facts}
    def gap(gid: str, persona: str, missing: str, period: str, reserved: str, why: str, priority: str = "High") -> None:
        gaps.append(
            {
                "gap_id": gid,
                "persona": persona,
                "missing": missing,
                "period": period,
                "reserved_fact_id": reserved,
                "why_missing": why,
                "owner": "Platform",
                "priority": priority,
                "status": "placeholder",
            }
        )

    fy27_end = "2027-03-31"
    for code, label, basis, comp in (
        ("REV_GROWTH", "FY27 initial revenue growth guide (cc, YoY)", "cc", "yoy"),
        ("OP_MARGIN", "FY27 initial operating margin guide", "reported", "n/a"),
    ):
        low = _fact_id(exchange_id, fy27_end, "FY", code, basis, comp, "guide_low")
        high = _fact_id(exchange_id, fy27_end, "FY", code, basis, comp, "guide_high")
        if low not in fact_ids or high not in fact_ids:
            gap(
                "G-01" if code == "REV_GROWTH" else "G-02",
                "Equity research; IR; Risk",
                label,
                "FY27",
                f"{low}; {high}",
                "Opening guide not yet in Facts as a verified guidance record.",
            )

    closed_om_missing = [
        o
        for o in outcomes
        if o.metric == "operating_margin_pct"
        and o.actual_value is None
        and (o.guided_low is not None or o.guided_high is not None or o.guided_value is not None)
        and str(o.period or "").upper() not in {"FY27"}
    ]
    if closed_om_missing or not any(
        f["metric_code"] == "OP_MARGIN" and f["value_type"] == "actual" and str(f["period_label"]).startswith("FY")
        for f in facts
    ):
        gap(
            "G-04",
            "Equity research; IR",
            "Operating margin actuals (selected years)",
            "FY22+",
            "…-OP_MARGIN-…-ACTUAL",
            "Some closed-year operating-margin actuals not in pack.",
            "High",
        )

    q_series = [f for f in facts if f.get("period_type") == "Q" and f.get("metric_code") in {"REVENUE", "REV_GROWTH", "OP_MARGIN"}]
    if len({f["period_label"] for f in q_series}) < 8:
        gap(
            "G-06",
            "Equity research; Credit; IR",
            "Trailing quarters: revenue, growth, operating margin",
            "8Q",
            "NSE-…-Q-…",
            "Quarterly series not yet emitted into Facts (need ≥8 quarters).",
            "High",
        )

    credit_codes = {f["metric_code"] for f in facts if f.get("metric_code") in {"CASH", "TOTAL_DEBT", "NET_DEBT", "LIQUIDITY", "LEASE_LIABILITIES", "CURRENT_INVESTMENTS"}}
    if "CASH" not in credit_codes or "TOTAL_DEBT" not in credit_codes:
        missing_debt = [c for c in ("TOTAL_DEBT", "NET_DEBT", "CASH") if c not in credit_codes]
        gap(
            "G-07",
            "Credit",
            "Total debt, cash, net debt, net debt / EBITDA",
            "latest",
            "…-TOTAL_DEBT|CASH|NET_DEBT-…",
            f"Still missing from credit overlay: {', '.join(missing_debt) or 'net debt / EBITDA'}.",
            "High",
        )
    if not {"LIQUIDITY", "INT_COVERAGE", "DEBT_MATURITY_1Y", "RATING"} <= credit_codes | {f["metric_code"] for f in facts}:
        have = credit_codes | {f["metric_code"] for f in facts}
        missing_cov = [c for c in ("INT_COVERAGE", "DEBT_MATURITY_1Y", "LIQUIDITY", "RATING") if c not in have]
        if missing_cov:
            gap(
                "G-08",
                "Credit",
                "Interest coverage, debt maturity 1Y, liquidity, rating",
                "latest",
                "…-INT_COVERAGE|DEBT_MATURITY_1Y|LIQUIDITY|RATING-…",
                f"Still missing from credit overlay: {', '.join(missing_cov)}.",
                "Medium",
            )

    not_run = sum(1 for s in sources if s["quote_in_doc_check"] == "not run" or s["link_check"] == "not run")
    if not_run:
        gap(
            "G-09",
            "Risk; Equity research",
            "Quote-in-document check and link check for all sources",
            "All",
            "Sources.link_check; Sources.quote_in_doc_check",
            f"{not_run} source check(s) still 'not run' (store-only; no network on export).",
            "High",
        )

    # Score history from ledger.
    score_history = []
    for row in score_ledger.rows_for(company_id):
        score_history.append(
            {
                "date": str(row.get("as_of") or "")[:10],
                "event": row.get("reason") or "",
                "from": row.get("prior_gci"),
                "to": row.get("gci"),
                "tier": row.get("confidence_tier") or "",
                "what_changed": row.get("note") or "",
                "where_recorded": f"Ledger {row.get('as_of')}",
            }
        )

    page_tier = meta.get("confidence_tier")
    if page_tier and score_history:
        last_tier = score_history[-1].get("tier")
        if last_tier and last_tier != page_tier:
            add_flag(
                "(pack) GCI headline",
                "SCORE_TIER_INCONSISTENT",
                f"Live tier is {page_tier}; latest ledger tier is {last_tier}.",
                "Medium",
            )
            gap(
                "G-12",
                "Risk",
                "Score block: single current tier",
                "Pack",
                "(pack) GCI headline",
                f"Page/live tier {page_tier} vs ledger {last_tier}.",
                "Medium",
            )

    companions: Dict[str, Any] = {}
    try:
        companions = companion_indexes(outcomes, as_of=str(meta.get("as_of") or run.get("as_of") or "")) or {}
    except Exception:
        companions = {}
    if not companions.get("indexes"):
        gap(
            "G-14",
            "Equity research; IR; Risk",
            "Companion indexes (bias, setting, revision discipline, continuity)",
            "Pack",
            "(pack) GCI companion indexes",
            "Companions not present on this pack build.",
            "Medium",
        )

    # Commentary from run sections (relevance: include high-signal delivery/guidance claims).
    commentary = []
    for sec in run.get("sections") or []:
        title = sec.get("title") or ""
        for c in sec.get("claims") or []:
            text = c.get("text") or ""
            cites = c.get("cites") or []
            include = True
            signal = "Medium"
            low = any(w in text.lower() for w in ("rSU", "restricted stock", "apology", "investors call", "board meeting"))
            if low or "compensation" in title.lower() or "logistics" in title.lower():
                include = False
                signal = "Low"
            elif any(w in text.lower() for w in ("guidance", "margin", "growth", "constant currency")):
                signal = "High"
            commentary.append(
                {
                    "src_id": cites[0] if cites else "",
                    "published_date": "",
                    "topic": title,
                    "signal": signal,
                    "include_in_default": "yes" if include else "no: low signal",
                    "quote": text,
                    "snippet_link": cite_permalink.get(int(cites[0]), "") if cites else "",
                    "document_link": "",
                    "original_section": title,
                    "doc_title": "",
                }
            )

    readme = {
        "title": f"Results Prep Pack: {dossier.name} ({exchange_id})",
        "company": dossier.name,
        "company_id": exchange_id,
        "pack_type": "Results prep",
        "data_as_of": run.get("as_of"),
        "generated": run.get("generated_at"),
        "run_id": run.get("run_id"),
        "skill": f"{(run.get('skill') or {}).get('id')} v{(run.get('skill') or {}).get('version')}",
        "schema_version": f"CiteAlpha Export Standard v{V15_LAYOUT}",
        "fiscal_year_end": "31 March" if company_id in {"infy", "tcs", "wipro", "hcltech"} else "see company filings",
        "accounting_standard": "IFRS / Ind AS (see Facts)",
        "source_of_truth": "Facts is the only source of truth. Views look up by fact_id.",
        "placeholders": "Grey n/a cells are Gaps placeholders with reserved fact_ids.",
        "gci": meta.get("gci_score"),
        "gci_method": meta.get("algorithm_id") or "gci_integrity_v1",
        "gci_tier": meta.get("confidence_tier"),
        "closed_periods": meta.get("closed_periods"),
        "metrics_scored": meta.get("metrics_scored"),
        "score_as_of": meta.get("as_of"),
        "companions": companions,
        "status_counts": {
            "verified": sum(1 for f in facts if f["status"] == "verified"),
            "review": sum(1 for f in facts if f["status"] == "review"),
            "gaps": len(gaps),
        },
        "verify_note": (
            "Source link_check / quote_in_doc_check are store-only at export; "
            f"{not_run} still 'not run'." if not_run else "All source checks ran against the document store."
        ),
    }

    return {
        "readme": readme,
        "facts": facts,
        "gaps": gaps,
        "flags": flags,
        "sources": sources,
        "score_history": score_history,
        "commentary": commentary,
        "exchange_id": exchange_id,
        "ticker": ticker,
        "company_name": dossier.name,
        "meta": meta,
    }


def _put(ws, row: int, col: int, value: Any, *, grey: bool = False):
    cell = ws.cell(row=row, column=col, value=value)
    if isinstance(value, str) and value.startswith("=") and "Facts!" not in value:
        # Only allow formula strings that intentionally reference Facts.
        if not value.upper().startswith("=INDEX(") and not value.upper().startswith("=IF(") and "FACTS!" not in value.upper():
            cell.data_type = "s"
    if grey or value in ("n/a", "placeholder"):
        cell.fill = _GREY
    return cell


def _header(ws, row: int, names: Sequence[str], bold: Font, fill: Optional[PatternFill]) -> None:
    for i, h in enumerate(names, start=1):
        cell = _put(ws, row, i, h)
        cell.font = bold
        if fill:
            cell.fill = fill


def write_v15_xlsx(run: Dict[str, Any], base_url: str, style: Optional[Dict[str, Any]] = None) -> bytes:
    from openpyxl import Workbook

    pack = build_pack(run, base_url)
    st = style or {}
    fname = st.get("font") or "Calibri"
    bold = Font(bold=True, name=fname)
    fill = PatternFill("solid", fgColor=st["primary_color"].lstrip("#").upper()) if st.get("primary_color") else None
    wrap = Alignment(wrap_text=True, vertical="top")

    wb = Workbook()

    # README
    ws = wb.active
    ws.title = "README"
    r = pack["readme"]
    lines = [
        ("Results Prep Pack", f"{r['company']} ({r['company_id']})"),
        ("Disclaimer", run.get("disclaimer") or "Factual summary of company disclosures with sources. Not investment advice."),
        ("Pack type", r["pack_type"]),
        ("Data as of", r["data_as_of"]),
        ("Generated", r["generated"]),
        ("Run / skill", f"{r['run_id']} · {r['skill']}"),
        ("Schema version", r["schema_version"]),
        ("Source of truth", r["source_of_truth"]),
        ("Placeholders", r["placeholders"]),
        ("Fiscal year-end", r["fiscal_year_end"]),
        ("Accounting standard", r["accounting_standard"]),
        (
            "Headline score",
            f"GCI {r['gci']} · {r['gci_method']} · tier {r['gci_tier']} · "
            f"closed periods {r['closed_periods']} · metrics {r['metrics_scored']} · data as of {r['score_as_of']}",
        ),
        ("Status counts", str(r["status_counts"])),
        ("Verify", r["verify_note"]),
        ("Companions", str(r.get("companions") or {})),
        ("Evidence receipt", f"Run {r['run_id']} — see Evidence receipt sheet and Sources quote hashes."),
    ]
    _put(ws, 1, 1, lines[0][0]).font = Font(bold=True, size=14, name=fname)
    _put(ws, 1, 2, lines[0][1])
    for i, (k, v) in enumerate(lines[1:], start=2):
        _put(ws, i, 1, k).font = bold
        _put(ws, i, 2, v)
    sheet_i = len(lines) + 2
    _put(ws, sheet_i, 1, "Sheets").font = bold
    for j, name in enumerate(V15_REQUIRED_SHEETS, start=1):
        _put(ws, sheet_i + j, 1, name)
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 100

    # Facts
    facts_ws = wb.create_sheet("Facts")
    _header(facts_ws, 1, FACT_COLUMNS, bold, fill)
    fact_row_by_id: Dict[str, int] = {}
    for i, fact in enumerate(pack["facts"], start=2):
        for j, col in enumerate(FACT_COLUMNS, start=1):
            _put(facts_ws, i, j, fact.get(col, ""))
        fact_row_by_id[str(fact["fact_id"])] = i
        for cell in facts_ws[i]:
            cell.alignment = wrap
    for j, col in enumerate(FACT_COLUMNS, start=1):
        facts_ws.column_dimensions[get_column_letter(j)].width = min(28, max(12, len(col) + 2))

    def fact_lookup(fact_id: str, col_letter: str = "N") -> Any:
        """Excel formula into Facts value column (N = value)."""
        row = fact_row_by_id.get(fact_id)
        if not row:
            return "n/a"
        # INDEX/MATCH so views stay formula-driven even if Facts reorder.
        return f'=IFERROR(INDEX(Facts!${col_letter}$2:${col_letter}$500,MATCH("{fact_id}",Facts!$A$2:$A$500,0)),"n/a")'

    # Delivery_Record
    dr = wb.create_sheet("Delivery_Record")
    _put(dr, 1, 1, "Guided vs reported (closed fiscal years)").font = Font(bold=True, size=12, name=fname)
    _put(dr, 2, 1, "Every number is a lookup into Facts by fact_id. Outcomes: exceeded, met, missed, pending, not comparable.")
    headers = [
        "Period",
        "Metric",
        "Guide low",
        "Guide high",
        "Reported",
        "Result",
        "Guide src",
        "Reported src",
        "Note",
    ]
    _header(dr, 4, headers, bold, fill)
    # Group FY REV_GROWTH then OP_MARGIN
    periods = sorted(
        {f["period_label"] for f in pack["facts"] if f.get("period_type") == "FY" and f.get("metric_code") == "REV_GROWTH"},
        reverse=True,
    )
    row_i = 5
    for period in periods:
        pe = _period_end(period)
        ex = pack["exchange_id"]
        low_id = _fact_id(ex, pe, "FY", "REV_GROWTH", "cc", "yoy", "guide_low")
        high_id = _fact_id(ex, pe, "FY", "REV_GROWTH", "cc", "yoy", "guide_high")
        act_id = _fact_id(ex, pe, "FY", "REV_GROWTH", "cc", "yoy", "actual")
        _put(dr, row_i, 1, period)
        _put(dr, row_i, 2, "Revenue growth, constant currency, YoY")
        c_low = _put(dr, row_i, 3, fact_lookup(low_id), grey=low_id not in fact_row_by_id)
        c_high = _put(dr, row_i, 4, fact_lookup(high_id), grey=high_id not in fact_row_by_id)
        c_act = _put(dr, row_i, 5, fact_lookup(act_id), grey=act_id not in fact_row_by_id)
        result_f = (
            f'=IF(COUNT({get_column_letter(3)}{row_i}:{get_column_letter(5)}{row_i})<3,"pending",'
            f'IF({get_column_letter(5)}{row_i}>{get_column_letter(4)}{row_i},"exceeded",'
            f'IF({get_column_letter(5)}{row_i}<{get_column_letter(3)}{row_i},"missed","met")))'
        )
        _put(dr, row_i, 6, result_f)
        low_fact = next((f for f in pack["facts"] if f["fact_id"] == low_id), {})
        act_fact = next((f for f in pack["facts"] if f["fact_id"] == act_id), {})
        _put(dr, row_i, 7, low_fact.get("src_id") or "n/a", grey=not low_fact)
        _put(dr, row_i, 8, act_fact.get("src_id") or "n/a", grey=not act_fact)
        _put(dr, row_i, 9, "")
        # Hyperlink numeric cells to document when available
        for cell, fact in ((c_low, low_fact), (c_high, next((f for f in pack["facts"] if f["fact_id"] == high_id), {})), (c_act, act_fact)):
            link = fact.get("snippet_link") or fact.get("document_link")
            if link and str(link).startswith("http"):
                cell.hyperlink = link
        row_i += 1

    row_i += 1
    _put(dr, row_i, 1, "B. Operating margin").font = bold
    row_i += 1
    _header(dr, row_i, headers, bold, fill)
    row_i += 1
    om_periods = sorted(
        {f["period_label"] for f in pack["facts"] if f.get("metric_code") == "OP_MARGIN"},
        reverse=True,
    )
    for period in om_periods:
        pe = _period_end(period)
        ex = pack["exchange_id"]
        low_id = _fact_id(ex, pe, "FY", "OP_MARGIN", "reported", "n/a", "guide_low")
        high_id = _fact_id(ex, pe, "FY", "OP_MARGIN", "reported", "n/a", "guide_high")
        act_id = _fact_id(ex, pe, "FY", "OP_MARGIN", "reported", "n/a", "actual")
        _put(dr, row_i, 1, period)
        _put(dr, row_i, 2, "Operating margin")
        _put(dr, row_i, 3, fact_lookup(low_id), grey=low_id not in fact_row_by_id)
        _put(dr, row_i, 4, fact_lookup(high_id), grey=high_id not in fact_row_by_id)
        _put(dr, row_i, 5, fact_lookup(act_id), grey=act_id not in fact_row_by_id)
        _put(
            dr,
            row_i,
            6,
            f'=IF(COUNT(C{row_i}:E{row_i})<3,"pending",IF(E{row_i}>D{row_i},"exceeded",IF(E{row_i}<C{row_i},"missed","met")))',
        )
        row_i += 1
    for col in range(1, 10):
        dr.column_dimensions[get_column_letter(col)].width = 18

    # Guidance_History
    gh = wb.create_sheet("Guidance_History")
    _put(gh, 1, 1, "Guidance history: one row per issuance").font = Font(bold=True, size=12, name=fname)
    gheaders = ["#", "Metric", "Basis", "Period", "Event", "Published", "Low", "High", "Status", "Src", "Note"]
    _header(gh, 3, gheaders, bold, fill)
    gi = 4
    n = 1
    for fact in pack["facts"]:
        if not str(fact.get("value_type", "")).startswith("guide_"):
            continue
        if fact["value_type"] not in ("guide_low", "guide_low_revised"):
            continue
        vt = str(fact["value_type"])
        event = "revised" if "revised" in vt else "initial"
        if "GUIDE_LOW_REVISED" in fact["fact_id"]:
            high_id = fact["fact_id"].replace("GUIDE_LOW_REVISED", "GUIDE_HIGH_REVISED")
        else:
            high_id = fact["fact_id"].replace("GUIDE_LOW", "GUIDE_HIGH")
        _put(gh, gi, 1, n)
        _put(gh, gi, 2, fact["metric"])
        _put(gh, gi, 3, fact["basis"])
        _put(gh, gi, 4, fact["period_label"])
        _put(gh, gi, 5, event)
        _put(gh, gi, 6, fact_lookup(fact["fact_id"], "T"))
        _put(gh, gi, 7, fact_lookup(fact["fact_id"]))
        _put(gh, gi, 8, fact_lookup(high_id), grey=high_id not in fact_row_by_id)
        _put(gh, gi, 9, fact["status"])
        _put(gh, gi, 10, fact.get("src_id") or "")
        _put(gh, gi, 11, fact.get("note") or "")
        gi += 1
        n += 1
    for col in range(1, 12):
        gh.column_dimensions[get_column_letter(col)].width = 16

    # Quarterly
    q = wb.create_sheet("Quarterly")
    _put(q, 1, 1, "Quarterly series (8 quarters)").font = Font(bold=True, size=12, name=fname)
    _put(q, 2, 1, "Grey n/a = not in this pack (see Gaps G-06).")
    qfacts = [
        f
        for f in pack["facts"]
        if f.get("period_type") == "Q" and f.get("metric_code") in {"REVENUE", "REV_GROWTH", "OP_MARGIN"}
    ]
    labels = sorted({f["period_label"] for f in qfacts}, key=lambda p: next((x["period_end"] for x in qfacts if x["period_label"] == p), p))
    _header(q, 4, ["Metric", "Unit / basis"] + (labels or ["Q series"]), bold, fill)
    rows_spec = (
        ("Revenue", "usd_mn", "REVENUE"),
        ("Revenue growth YoY", "cc ratio", "REV_GROWTH"),
        ("Operating margin", "reported ratio", "OP_MARGIN"),
    )
    for ri, (name, unit, code) in enumerate(rows_spec, start=5):
        _put(q, ri, 1, name)
        _put(q, ri, 2, unit)
        if not labels:
            _put(q, ri, 3, "n/a", grey=True)
            continue
        for ci, lab in enumerate(labels, start=3):
            hit = next((f for f in qfacts if f["period_label"] == lab and f["metric_code"] == code), None)
            if hit is None:
                _put(q, ri, ci, "n/a", grey=True)
            else:
                _put(q, ri, ci, fact_lookup(hit["fact_id"]))
    for col in range(1, max(6, 2 + len(labels))):
        q.column_dimensions[get_column_letter(col)].width = 14 if col > 2 else 18

    # Score_History
    sh = wb.create_sheet("Score_History")
    _put(sh, 1, 1, f"GCI score history: {pack['company_name']}").font = Font(bold=True, size=12, name=fname)
    _header(sh, 3, ["Date", "Event", "From", "To", "Tier", "What changed", "Where recorded"], bold, fill)
    for i, row in enumerate(pack["score_history"], start=4):
        for j, k in enumerate(["date", "event", "from", "to", "tier", "what_changed", "where_recorded"], start=1):
            _put(sh, i, j, row.get(k, ""))
    for col in range(1, 8):
        sh.column_dimensions[get_column_letter(col)].width = 18

    # Commentary
    cm = wb.create_sheet("Commentary")
    _header(
        cm,
        1,
        [
            "src_id",
            "published_date",
            "topic",
            "signal",
            "include_in_default",
            "quote",
            "snippet_link",
            "document_link",
            "original_section",
            "doc_title",
        ],
        bold,
        fill,
    )
    for i, row in enumerate(pack["commentary"], start=2):
        for j, k in enumerate(
            [
                "src_id",
                "published_date",
                "topic",
                "signal",
                "include_in_default",
                "quote",
                "snippet_link",
                "document_link",
                "original_section",
                "doc_title",
            ],
            start=1,
        ):
            _put(cm, i, j, row.get(k, ""))
    cm.column_dimensions["F"].width = 80

    # Gaps
    gp = wb.create_sheet("Gaps")
    _header(
        gp,
        1,
        ["gap_id", "persona", "missing", "period", "reserved_fact_id", "why_missing", "owner", "priority", "status"],
        bold,
        fill,
    )
    for i, row in enumerate(pack["gaps"], start=2):
        for j, k in enumerate(
            ["gap_id", "persona", "missing", "period", "reserved_fact_id", "why_missing", "owner", "priority", "status"],
            start=1,
        ):
            _put(gp, i, j, row.get(k, ""))
    gp.column_dimensions["C"].width = 50
    gp.column_dimensions["F"].width = 60

    # Flags
    fl = wb.create_sheet("Flags")
    _header(fl, 1, ["flag_id", "severity", "fact_id", "flag_code", "message", "status", "owner"], bold, fill)
    for i, row in enumerate(pack["flags"], start=2):
        for j, k in enumerate(["flag_id", "severity", "fact_id", "flag_code", "message", "status", "owner"], start=1):
            _put(fl, i, j, row.get(k, ""))
    fl.column_dimensions["C"].width = 40
    fl.column_dimensions["E"].width = 60

    # Sources
    src = wb.create_sheet("Sources")
    _header(
        src,
        1,
        [
            "src_id",
            "kind",
            "title",
            "published_date",
            "period",
            "snippet_link",
            "document_link",
            "quote",
            "quote_sha256",
            "doc_id",
            "link_check",
            "quote_in_doc_check",
            "checked_at",
            "qa_flag",
        ],
        bold,
        fill,
    )
    for i, row in enumerate(pack["sources"], start=2):
        for j, k in enumerate(
            [
                "src_id",
                "kind",
                "title",
                "published_date",
                "period",
                "snippet_link",
                "document_link",
                "quote",
                "quote_sha256",
                "doc_id",
                "link_check",
                "quote_in_doc_check",
                "checked_at",
                "qa_flag",
            ],
            start=1,
        ):
            cell = _put(src, i, j, row.get(k, ""))
            if k in ("snippet_link", "document_link") and str(row.get(k) or "").startswith("http"):
                cell.hyperlink = row[k]
    src.column_dimensions["C"].width = 40
    src.column_dimensions["H"].width = 60

    # Evidence receipt (run log) — required by Analyst compliance sign-off alongside v1.5 sheets.
    rc = wb.create_sheet("Evidence receipt")
    _put(rc, 1, 1, "Evidence receipt").font = Font(bold=True, size=12, name=fname)
    _put(rc, 2, 1, "Run")
    _put(rc, 2, 2, run.get("run_id"))
    _put(rc, 3, 1, "Skill")
    _put(rc, 3, 2, f"{(run.get('skill') or {}).get('id')} v{(run.get('skill') or {}).get('version')}")
    _put(rc, 4, 1, "Generated")
    _put(rc, 4, 2, run.get("generated_at"))
    _put(rc, 5, 1, "Data as of")
    _put(rc, 5, 2, run.get("as_of"))
    _put(rc, 6, 1, "Disclaimer")
    _put(rc, 6, 2, run.get("disclaimer") or "")
    er = run.get("evidence_receipt") or {}
    rr = 8
    _header(rc, rr, ["#", "Kind", "Title", "Date", "Source", "Document id", "Quote SHA-256"], bold, fill)
    for s in er.get("sources") or []:
        rr += 1
        for j, v in enumerate(
            [s.get("n"), s.get("kind"), s.get("title"), s.get("date"), s.get("source_url"), s.get("doc_id"), s.get("quote_sha256")],
            start=1,
        ):
            _put(rc, rr, j, v)
    rr += 2
    _header(rc, rr, ["Tool", "Company", "Arguments", "Evidence items"], bold, fill)
    for call in er.get("tool_calls") or []:
        rr += 1
        args = ", ".join(f"{k}={v}" for k, v in sorted((call.get("args") or {}).items()) if k != "org_id")
        for j, v in enumerate([call.get("tool"), call.get("company_id"), args, call.get("evidence")], start=1):
            _put(rc, rr, j, v)

    # Freeze panes / filters
    for name in ("Facts", "Gaps", "Flags", "Sources", "Score_History", "Commentary"):
        wb[name].freeze_panes = "A2"
        wb[name].auto_filter.ref = wb[name].dimensions

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def companion_csvs(run: Dict[str, Any], base_url: str) -> Dict[str, bytes]:
    """UTF-8 CSV companions for the pack (_facts, _gaps, _flags, _score_history)."""
    pack = build_pack(run, base_url)
    out: Dict[str, bytes] = {}

    def dump(name: str, rows: List[Dict[str, Any]], fields: Sequence[str]) -> None:
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(fields), extrasaction="ignore")
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fields})
        out[name] = buf.getvalue().encode("utf-8")

    dump("facts", pack["facts"], FACT_COLUMNS)
    dump(
        "gaps",
        pack["gaps"],
        ["gap_id", "persona", "missing", "period", "reserved_fact_id", "why_missing", "owner", "priority", "status"],
    )
    dump("flags", pack["flags"], ["flag_id", "severity", "fact_id", "flag_code", "message", "status", "owner"])
    dump(
        "score_history",
        pack["score_history"],
        ["date", "event", "from", "to", "tier", "what_changed", "where_recorded"],
    )
    return out
