"""In-product hand-label drafts — never invent actuals; two-person promote."""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from fastapi import HTTPException

from app.data.metric_catalog import require_metric
from app.data.seed import get_data, save_data

STATUSES = ("draft", "submitted", "accepted", "rejected")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _use_sql() -> bool:
    from app.db.auth_db import use_db_auth

    return use_db_auth()


def _store() -> List[Dict[str, Any]]:
    return get_data().setdefault("label_drafts", [])


def _all_rows() -> List[Dict[str, Any]]:
    if not _use_sql():
        return list(_store())
    from app.db.auth_db import _exec, apply_schema, connect

    apply_schema()
    rows: List[Dict[str, Any]] = []
    with connect() as conn:
        cur = _exec(conn, "SELECT payload FROM intellens_label_drafts")
        for r in cur.fetchall():
            d = dict(r)
            payload = d.get("payload") or "{}"
            if isinstance(payload, str):
                payload = json.loads(payload)
            if isinstance(payload, dict):
                rows.append(payload)
    return rows


def _persist(row: Dict[str, Any]) -> None:
    row["updated_at"] = row.get("updated_at") or _now()
    if not _use_sql():
        store = _store()
        idx = next((i for i, r in enumerate(store) if r.get("id") == row.get("id")), None)
        if idx is None:
            store.append(row)
        else:
            store[idx] = row
        save_data()
        return
    from app.db.auth_db import _exec, apply_schema, connect

    apply_schema()
    with connect() as conn:
        _exec(
            conn,
            """
            INSERT INTO intellens_label_drafts (id, org_id, company_id, status, payload, updated_at)
            VALUES (%s,%s,%s,%s,%s,%s)
            ON CONFLICT(id) DO UPDATE SET
              org_id=excluded.org_id, company_id=excluded.company_id,
              status=excluded.status, payload=excluded.payload, updated_at=excluded.updated_at
            """,
            (
                row["id"],
                row.get("org_id"),
                row.get("company_id"),
                row.get("status"),
                json.dumps(row),
                row.get("updated_at"),
            ),
        )


def clear_sql_store() -> None:
    if not _use_sql():
        return
    from app.db.auth_db import _exec, apply_schema, connect

    apply_schema()
    try:
        with connect() as conn:
            _exec(conn, "DELETE FROM intellens_label_drafts")
    except Exception:
        pass


def _light_company_rows() -> List[Dict[str, Any]]:
    """Labeling catalog from seed + score_meta only — never list_company_summaries.

    The full summary path walks PIT bundles per name and times out under load.
    Beachhead is India; other markets stay out of the board unless they already
    have a draft or open queue item (caller merges those).
    """
    from app.data.seed import get_outcomes, list_companies
    from app.services.guidance_flags import score_meta
    from app.services.score_policy import is_scoreable

    rows: List[Dict[str, Any]] = []
    for c in list_companies():
        if str(c.get("market_id") or "IN").upper() != "IN":
            continue
        cid = str(c["id"])
        quality = c.get("data_quality") or "demo_structured"
        if is_scoreable(quality):
            meta = score_meta(
                get_outcomes(cid),
                scoreable=True,
                company_id=cid,
                data_quality=quality,
            )
        else:
            meta = {
                "gci_score": None,
                "confidence_tier": None,
                "closed_periods": 0,
                "metrics_scored": 0,
                "as_of": None,
            }
        rows.append(
            {
                "company_id": cid,
                "ticker": c.get("ticker") or cid,
                "name": c.get("name") or cid,
                "data_quality": quality,
                "gci_score": meta.get("gci_score"),
                "confidence_tier": meta.get("confidence_tier"),
                "closed_periods": int(meta.get("closed_periods") or 0),
                "metrics_scored": int(meta.get("metrics_scored") or 0),
                "as_of": meta.get("as_of"),
                "market_id": str(c.get("market_id") or "IN").upper(),
            }
        )
    return rows


def queue_companies(limit: int = 40) -> List[Dict[str, Any]]:
    """Names that still need hand labels (demo_structured / thin HL). India only."""
    rows = []
    for c in _light_company_rows():
        q = (c.get("data_quality") or "").lower()
        if q in ("demo_structured", "listing_provisional", "market_scaffold"):
            rows.append(
                {
                    "company_id": c["company_id"],
                    "ticker": c["ticker"],
                    "name": c["name"],
                    "data_quality": c["data_quality"],
                    "gci_score": c.get("gci_score"),
                }
            )
        if len(rows) >= limit:
            break
    return rows


def list_drafts(
    *,
    org_id: Optional[str] = None,
    company_id: Optional[str] = None,
    status: Optional[str] = None,
) -> List[Dict[str, Any]]:
    rows = list(_all_rows())
    if org_id:
        rows = [r for r in rows if r.get("org_id") == org_id]
    if company_id:
        rows = [r for r in rows if r.get("company_id") == company_id]
    if status:
        rows = [r for r in rows if r.get("status") == status]
    return sorted(rows, key=lambda r: r.get("updated_at") or r.get("created_at") or "", reverse=True)


def audit_recent(*, org_id: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
    """Who labeled / reviewed — ids only, no emails or quotes."""
    rows = list_drafts(org_id=org_id)
    out = []
    for r in rows[: max(0, int(limit))]:
        out.append(
            {
                "id": r.get("id"),
                "company_id": r.get("company_id"),
                "period": r.get("period"),
                "metric": r.get("metric"),
                "status": r.get("status"),
                "submitter_id": r.get("submitter_id"),
                "reviewer_id": r.get("reviewer_id"),
                "updated_at": r.get("updated_at") or r.get("created_at"),
            }
        )
    return out


def audit_summary(*, org_id: Optional[str] = None) -> Dict[str, Any]:
    from app.data import audit_log

    rows = list_drafts(org_id=org_id)
    accepted_drafts = [r for r in rows if r.get("status") == "accepted"]
    submitted = [r for r in rows if r.get("status") == "submitted"]
    accepts = audit_log.list_by_action("label_accept")
    recent = [
        {
            "id": (r.get("detail") or {}).get("draft_id") or r.get("ts"),
            "company_id": (r.get("detail") or {}).get("company_id"),
            "period": (r.get("detail") or {}).get("period"),
            "metric": (r.get("detail") or {}).get("metric"),
            "status": "accepted",
            "submitter_id": (r.get("detail") or {}).get("submitter_id"),
            "reviewer_id": (r.get("detail") or {}).get("reviewer_id"),
            "updated_at": r.get("ts"),
        }
        for r in accepts[-12:]
    ]
    if not recent:
        recent = audit_recent(org_id=org_id, limit=12)
    return {
        "two_person_review": False,
        "drafts": len([r for r in rows if r.get("status") == "draft"]),
        "submitted": len(submitted),
        "accepted": max(len(accepts), len(accepted_drafts)),
        "note": (
            "A closed row counts when a fetch of the guidance filing and the results filing "
            "both contain the recorded quotes. The company page shows the date of that check. "
            "A quote that is not on the filing keeps the row out of the score."
        ),
        "recent": recent,
    }


def _validate_row(body: Dict[str, Any], *, require_cite: bool) -> Dict[str, Any]:
    company_id = str(body.get("company_id") or "").strip()
    if not company_id:
        raise HTTPException(status_code=400, detail="company_id required")
    try:
        metric = require_metric(str(body.get("metric") or "revenue_growth_pct"), allow_custom=False)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    quote = (body.get("quote_span") or "").strip()
    url = (body.get("source_url") or "").strip()
    if require_cite and (not quote or not url):
        raise HTTPException(
            status_code=400,
            detail="source_url and quote_span are required — never invent actuals or quotes",
        )
    low = body.get("guided_low")
    high = body.get("guided_high")
    gv = body.get("guided_value")
    if gv is None and low is not None and high is not None:
        try:
            gv = (float(low) + float(high)) / 2.0
        except (TypeError, ValueError):
            gv = None
    actual = body.get("actual_value")
    if actual is not None:
        try:
            actual = float(actual)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="actual_value must be numeric or empty")
    return {
        "company_id": company_id,
        "ticker": (body.get("ticker") or "").strip() or None,
        "period": str(body.get("period") or "").strip() or "FY",
        "metric": metric,
        "guided_low": None if low in (None, "") else float(low),
        "guided_high": None if high in (None, "") else float(high),
        "guided_value": None if gv in (None, "") else float(gv),
        "actual_value": actual,
        "dropped": bool(body.get("dropped")),
        "guided_text": (body.get("guided_text") or "").strip(),
        "quote_span": quote or None,
        "source_url": url or None,
        "source_ref": (body.get("source_ref") or "").strip() or None,
        "source_type": (body.get("source_type") or "ir_html").strip(),
        "as_of": (body.get("as_of") or "").strip() or None,
        "speaker": (body.get("speaker") or "").strip() or None,
        "thread_id": (body.get("thread_id") or "").strip() or None,
        "confidence": float(body.get("confidence") or 0.85),
        "notes": (body.get("notes") or "").strip() or None,
        "guidance_source_url": (body.get("guidance_source_url") or "").strip() or None,
        "guidance_source_ref": (body.get("guidance_source_ref") or "").strip() or None,
        "guidance_quote": (body.get("guidance_quote") or "").strip() or None,
        "guidance_as_of": (body.get("guidance_as_of") or "").strip() or None,
    }


def create_draft(*, body: Dict[str, Any], actor: Dict[str, Any]) -> Dict[str, Any]:
    fields = _validate_row(body, require_cite=False)
    row = {
        "id": f"ld_{uuid4().hex[:12]}",
        "status": "draft",
        "org_id": actor.get("org_id") or actor.get("org") or "demo",
        "submitter_id": actor.get("user_id") or actor.get("key") or "api",
        "reviewer_id": None,
        "created_at": _now(),
        "updated_at": _now(),
        **fields,
    }
    _persist(row)
    return row


def get_draft(draft_id: str) -> Dict[str, Any]:
    for r in _all_rows():
        if r.get("id") == draft_id:
            return r
    raise HTTPException(status_code=404, detail="Draft not found")


def submit_draft(draft_id: str, *, actor: Dict[str, Any]) -> Dict[str, Any]:
    row = get_draft(draft_id)
    _validate_row(row, require_cite=True)
    row["status"] = "submitted"
    row["submitter_id"] = actor.get("user_id") or row.get("submitter_id")
    row["updated_at"] = _now()
    _persist(row)
    return row


def reject_draft(draft_id: str, *, actor: Dict[str, Any], comment: Optional[str] = None) -> Dict[str, Any]:
    row = get_draft(draft_id)
    if row.get("status") not in ("submitted", "draft"):
        raise HTTPException(status_code=400, detail="Draft is not pending review")
    row["status"] = "rejected"
    row["reviewer_id"] = actor.get("user_id") or actor.get("key")
    row["review_comment"] = comment
    row["updated_at"] = _now()
    _persist(row)
    return row


def accept_draft(draft_id: str, *, actor: Dict[str, Any]) -> Dict[str, Any]:
    """Two-person rule: submitter ≠ accepter unless admin/owner."""
    from app.data.audit_log import record_label_accept
    from app.services.citation_corpus import ensure_company_citation_corpus
    from app.services import repository

    row = get_draft(draft_id)
    if row.get("status") != "submitted":
        raise HTTPException(status_code=400, detail="Submit the draft before accept")
    fields = _validate_row(row, require_cite=True)
    actor_id = str(actor.get("user_id") or actor.get("key") or "")
    submitter = str(row.get("submitter_id") or "")
    role = str(actor.get("role") or "")
    if actor_id and submitter and actor_id == submitter and role not in ("admin", "owner"):
        raise HTTPException(
            status_code=403,
            detail="Two-person rule: a different reviewer must accept this label",
        )
    reviewed_at = (_now() or "")[:10]
    outcome = {
        "period": fields["period"],
        "metric": fields["metric"],
        "guided_low": fields["guided_low"],
        "guided_high": fields["guided_high"],
        "guided_value": fields["guided_value"],
        "actual_value": fields["actual_value"],
        "dropped": fields["dropped"],
        "guided_text": fields["guided_text"],
        "quote_span": fields["quote_span"],
        "source_url": fields["source_url"],
        "source_ref": fields["source_ref"],
        "as_of": fields["as_of"],
        "speaker": fields["speaker"],
        "thread_id": fields["thread_id"] or f"{fields['company_id']}-{fields['metric']}",
        "confidence": fields["confidence"],
        "review_status": "accept",
        "guidance_source_url": fields.get("guidance_source_url"),
        "guidance_source_ref": fields.get("guidance_source_ref"),
        "guidance_quote": fields.get("guidance_quote"),
        "guidance_as_of": fields.get("guidance_as_of"),
        "reviewed_by": actor_id or "analyst",
        "reviewed_at": reviewed_at,
    }
    repository.merge_matched(fields["company_id"], [outcome])
    promoted = _maybe_promote_quality(fields["company_id"])
    record_label_accept(
        company_id=fields["company_id"],
        period=fields["period"],
        metric=fields["metric"],
        submitter_id=submitter or None,
        reviewer_id=actor_id or None,
        draft_id=f"{draft_id}:promote" if promoted else draft_id,
        org=str(row.get("org_id") or actor.get("org_id") or "demo"),
        actor=actor_id or "system",
        role=role or "analyst",
    )
    try:
        ensure_company_citation_corpus(fields["company_id"])
    except Exception:
        pass
    try:
        from app.services.score_sla import record_review_publish

        record_review_publish(
            company_id=fields["company_id"],
            period=fields["period"],
            metric=fields["metric"],
            filing_date=fields.get("as_of"),
            reviewed_at=reviewed_at,
        )
    except Exception:
        pass
    row["status"] = "accepted"
    row["reviewer_id"] = actor.get("user_id") or actor.get("key")
    row["updated_at"] = _now()
    _persist(row)
    return row


def _human_reviewed(row: Dict[str, Any]) -> bool:
    who = str(row.get("reviewed_by") or "").strip()
    return bool(who) and not who.startswith("job:")


def _maybe_promote_quality(company_id: str) -> bool:
    """Promote to hand_labeled only when a person has accepted a citeable row.

    ``job:disclosure_reconcile`` may leave a company ``extracted_verified``.
    That stamp alone does not promote. An extracted company promotes only when
    a person has dual-cited a row (promise and actual, each with a date).
    """
    from app.services.score_policy import is_dual_cited

    data = get_data()
    company = next((c for c in data.get("companies") or [] if c.get("id") == company_id), None)
    if not company:
        return False
    q = (company.get("data_quality") or "").lower()
    if q == "hand_labeled":
        return False
    if q not in ("demo_structured", "listing_provisional", "extracted_verified"):
        return False
    rows = data.get("outcomes", {}).get(company_id) or []
    if q == "extracted_verified":
        ok = any(is_dual_cited(o) and _human_reviewed(o) for o in rows)
    else:
        ok = any(
            (o.get("source_url") or "").strip() and (o.get("quote_span") or "").strip()
            for o in rows
        )
    if not ok:
        return False
    company["data_quality"] = "hand_labeled"
    save_data()
    return True


def import_csv(text: str, *, actor: Dict[str, Any]) -> Dict[str, Any]:
    reader = csv.DictReader(io.StringIO(text))
    created = []
    errors = []
    for i, raw in enumerate(reader, start=2):
        try:
            created.append(create_draft(body=raw, actor=actor))
        except HTTPException as e:
            errors.append({"line": i, "detail": e.detail})
    return {"ok": True, "created": len(created), "drafts": created, "errors": errors}


# Pipeline stages for the Labeling board (runbook steps 3–7).
STAGES = (
    "needs_label",
    "in_draft",
    "peer_review",
    "deepen",
    "ranked",
    "queued",
    "scaffold",
)

STAGE_LABEL = {
    "needs_label": "Needs label",
    "in_draft": "In draft",
    "peer_review": "Peer review",
    "deepen": "Deepen (not ranked)",
    "ranked": "Ranked",
    "queued": "Queued",
    "scaffold": "Out of scope",
}


def _stage_for(
    *,
    quality: str,
    tier: Optional[str],
    drafts_draft: int,
    drafts_submitted: int,
    queue_open: bool,
) -> str:
    from app.services.score_policy import RANKABLE_TIERS

    q = (quality or "").lower()
    if q == "market_scaffold":
        return "scaffold"
    if drafts_submitted > 0:
        return "peer_review"
    if drafts_draft > 0:
        return "in_draft"
    if q == "hand_labeled":
        if tier in RANKABLE_TIERS:
            return "ranked"
        return "deepen"
    if q == "extracted_verified":
        return "deepen"
    if queue_open:
        return "queued"
    return "needs_label"


def _actions_for(stage: str, company_id: str) -> List[Dict[str, str]]:
    """Role-tagged next steps. UI shows only actions the seat can use."""
    dossier = f"/companies/{company_id}"
    label = f"/labeling/{company_id}"
    review = f"/desk?tab=review&company={company_id}"
    changelog = f"/changelog?company={company_id}"
    common_view = [
        {"id": "dossier", "label": "Open dossier", "href": dossier, "role": "any"},
    ]
    if stage == "scaffold":
        return common_view
    if stage == "needs_label":
        return [
            {"id": "label", "label": "Start labeling", "href": label, "role": "labeler"},
            {"id": "queue", "label": "Queue priority", "href": label, "role": "labeler"},
            *common_view,
        ]
    if stage == "queued":
        return [
            {"id": "label", "label": "Label now", "href": label, "role": "labeler"},
            *common_view,
        ]
    if stage == "in_draft":
        return [
            {"id": "continue", "label": "Finish draft", "href": label, "role": "labeler"},
            {"id": "submit", "label": "Submit for review", "href": label, "role": "labeler"},
            *common_view,
        ]
    if stage == "peer_review":
        return [
            {"id": "accept", "label": "Review & accept", "href": label, "role": "reviewer"},
            {"id": "extract", "label": "Check filings", "href": review, "role": "reviewer"},
            *common_view,
        ]
    if stage == "deepen":
        return [
            {"id": "deepen", "label": "Add periods / metrics", "href": label, "role": "labeler"},
            {"id": "tier", "label": "Check tier", "href": dossier, "role": "any"},
            {"id": "rankings", "label": "Public Snapshot", "href": "/rankings", "role": "steward"},
            *common_view,
        ]
    # ranked
    return [
        {"id": "rankings", "label": "Public Snapshot", "href": "/rankings", "role": "steward"},
        {"id": "changelog", "label": "Changelog", "href": changelog, "role": "steward"},
        {"id": "deepen", "label": "Add more evidence", "href": label, "role": "labeler"},
        *common_view,
    ]


def board(
    *,
    org_id: Optional[str] = None,
    limit: int = 120,
    stage: Optional[str] = None,
) -> Dict[str, Any]:
    """Stock × pipeline stage matrix for the Labeling page."""
    from app.data.seed import list_companies
    from app.services import labeling_queue as lq
    from app.services.score_policy import is_rankable

    drafts = list_drafts(org_id=org_id)
    by_company_drafts: Dict[str, Dict[str, int]] = {}
    for d in drafts:
        cid = str(d.get("company_id") or "")
        if not cid:
            continue
        bucket = by_company_drafts.setdefault(cid, {"draft": 0, "submitted": 0, "accepted": 0, "rejected": 0})
        st = str(d.get("status") or "draft")
        if st in bucket:
            bucket[st] += 1

    open_queue: Dict[str, Dict[str, Any]] = {}
    for item in lq.list_queue(org_id=org_id):
        if item.get("status") not in ("queued", "in_progress"):
            continue
        cid = str(item.get("company_id") or "")
        if cid and cid not in open_queue:
            open_queue[cid] = item

    by_id = {r["company_id"]: r for r in _light_company_rows()}
    # Keep draft/queue names even when they are outside the India seed cut.
    needed = set(by_company_drafts) | set(open_queue)
    missing = needed - set(by_id)
    if missing:
        seed_by = {c["id"]: c for c in list_companies()}
        for cid in missing:
            c = seed_by.get(cid)
            if not c:
                by_id[cid] = {
                    "company_id": cid,
                    "ticker": cid,
                    "name": cid,
                    "data_quality": "listing_provisional",
                    "gci_score": None,
                    "confidence_tier": None,
                    "closed_periods": 0,
                    "metrics_scored": 0,
                    "as_of": None,
                }
                continue
            by_id[cid] = {
                "company_id": cid,
                "ticker": c.get("ticker") or cid,
                "name": c.get("name") or cid,
                "data_quality": c.get("data_quality") or "listing_provisional",
                "gci_score": None,
                "confidence_tier": None,
                "closed_periods": 0,
                "metrics_scored": 0,
                "as_of": None,
            }

    all_rows: List[Dict[str, Any]] = []

    for c in by_id.values():
        cid = c["company_id"]
        dcounts = by_company_drafts.get(cid) or {"draft": 0, "submitted": 0, "accepted": 0, "rejected": 0}
        q_item = open_queue.get(cid)
        st = _stage_for(
            quality=str(c.get("data_quality") or ""),
            tier=c.get("confidence_tier"),
            drafts_draft=int(dcounts.get("draft") or 0),
            drafts_submitted=int(dcounts.get("submitted") or 0),
            queue_open=bool(q_item),
        )
        # Skip empty scaffolds; keep every name that is in the labeling pipeline.
        if st == "scaffold" and not dcounts.get("draft") and not dcounts.get("submitted") and not q_item:
            continue
        all_rows.append(
            {
                "company_id": cid,
                "ticker": c.get("ticker"),
                "name": c.get("name"),
                "data_quality": c.get("data_quality"),
                "gci_score": c.get("gci_score"),
                "confidence_tier": c.get("confidence_tier"),
                "closed_periods": int(c.get("closed_periods") or 0),
                "metrics_scored": int(c.get("metrics_scored") or 0),
                "as_of": c.get("as_of"),
                "stage": st,
                "stage_label": STAGE_LABEL.get(st, st),
                "rankable": is_rankable(c.get("confidence_tier")),
                "drafts": dcounts,
                "queue_status": (q_item or {}).get("status"),
                "queue_priority": (q_item or {}).get("priority"),
                "actions": _actions_for(st, cid),
            }
        )

    if stage:
        all_rows = [r for r in all_rows if r["stage"] == stage]

    # Prefer names with sector-primary coverage gaps (pending cite / unscored expected metrics).
    try:
        from app.data.metric_catalog import metric_relevance_for_company
        from app.data.seed import get_outcomes
        from app.services.guidance_flags import score_meta

        for r in all_rows:
            cid = r["company_id"]
            try:
                outcomes = get_outcomes(cid)
                meta = score_meta(outcomes, company_id=cid, data_quality=r.get("data_quality"))
                rel = metric_relevance_for_company(
                    cid,
                    by_metric=meta.get("by_metric"),
                    context_metrics=meta.get("context_metrics"),
                    periods_by_metric=meta.get("periods_by_metric"),
                    outcomes=outcomes,
                )
                r["metric_gap_count"] = int(rel.get("metric_gap_count") or 0)
                r["sector_primary"] = bool(r["metric_gap_count"] > 0)
                r["primary_metric"] = rel.get("primary_metric")
            except Exception:
                r["metric_gap_count"] = 0
                r["sector_primary"] = False
                r["primary_metric"] = None
    except Exception:
        for r in all_rows:
            r.setdefault("metric_gap_count", 0)
            r.setdefault("sector_primary", False)

    stage_order = {s: i for i, s in enumerate(STAGES)}
    all_rows.sort(
        key=lambda r: (
            stage_order.get(r["stage"], 99),
            0 if r.get("queue_priority") == "high" else 1,
            0 if r.get("sector_primary") else 1,
            (r.get("ticker") or "").upper(),
        )
    )
    rows = all_rows[: max(1, int(limit))]
    counts = {s: 0 for s in STAGES}
    for r in all_rows:
        counts[r["stage"]] = counts.get(r["stage"], 0) + 1

    return {
        "count": len(rows),
        "total": len(all_rows),
        "counts_by_stage": counts,
        "stages": [{"id": s, "label": STAGE_LABEL[s]} for s in STAGES],
        "rows": rows,
        "note": (
            "Labeler drafts and submits; a different reviewer accepts. "
            "Desk Review is for extract/filing accept, not the hand-label merge. "
            "Ranked names need an established or deep confidence tier."
        ),
    }


def _as_float(v: Any) -> Optional[float]:
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _outcome_field(o: Any, key: str) -> Any:
    if isinstance(o, dict):
        return o.get(key)
    return getattr(o, key, None)


def _covered_period_metrics(company_id: str, *, org_id: Optional[str] = None) -> set[tuple[str, str]]:
    """period+metric pairs already in an open/accepted draft or a hand_labeled outcome."""
    covered: set[tuple[str, str]] = set()
    for d in list_drafts(org_id=org_id, company_id=company_id):
        if d.get("status") == "rejected":
            continue
        period = str(d.get("period") or "").strip()
        metric = str(d.get("metric") or "").strip()
        if period and metric:
            covered.add((period, metric))
    from app.data.seed import get_data, get_outcomes

    company = next((c for c in get_data().get("companies") or [] if c.get("id") == company_id), None)
    hand = (company or {}).get("data_quality", "").lower() == "hand_labeled"
    for o in get_outcomes(company_id):
        period = str(_outcome_field(o, "period") or "").strip()
        metric = str(_outcome_field(o, "metric") or "").strip()
        if not period or not metric:
            continue
        reviewed = _outcome_field(o, "reviewed_by")
        if hand or reviewed:
            covered.add((period, metric))
    return covered


def _candidate_id(doc_id: str, chunk_key: str, metric: str, period: str) -> str:
    return f"{doc_id}:{chunk_key}:{metric}:{period}"


def list_ai_candidates(
    company_id: str,
    *,
    org_id: Optional[str] = None,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    """Flatten disclosures.load_extracts into review rows. No model or network call."""
    from app.services.disclosures import load_extracts

    cid = (company_id or "").strip()
    if not cid:
        raise HTTPException(status_code=400, detail="company_id required")
    blob = load_extracts(cid)
    covered = _covered_period_metrics(cid, org_id=org_id)

    # Index results by period+metric (latest wins) for actual fill.
    results_by: Dict[tuple[str, str], Dict[str, Any]] = {}
    for doc_id, entry in (blob.get("docs") or {}).items():
        url = str((entry or {}).get("url") or "")
        title = str((entry or {}).get("title") or "")
        date = str((entry or {}).get("date") or "")
        for chunk_key, found in ((entry or {}).get("chunks") or {}).items():
            for item in found.get("results") or []:
                if not isinstance(item, dict):
                    continue
                metric = str(item.get("metric") or "").strip()
                period = str(item.get("period") or "").strip()
                if not metric or not period:
                    continue
                results_by[(period, metric)] = {
                    "value": _as_float(item.get("value")),
                    "quote": str(item.get("quote") or "").strip(),
                    "url": url,
                    "title": title,
                    "date": date,
                    "doc_id": doc_id,
                    "chunk_key": chunk_key,
                }

    rows: List[Dict[str, Any]] = []
    seen: set[str] = set()
    for doc_id, entry in (blob.get("docs") or {}).items():
        url = str((entry or {}).get("url") or "")
        title = str((entry or {}).get("title") or "")
        date = str((entry or {}).get("date") or "")
        for chunk_key, found in ((entry or {}).get("chunks") or {}).items():
            for item in found.get("guidance") or []:
                if not isinstance(item, dict):
                    continue
                metric = str(item.get("metric") or "").strip()
                period = str(item.get("period") or "").strip()
                if not metric or not period:
                    continue
                if (period, metric) in covered:
                    continue
                cid_key = _candidate_id(str(doc_id), str(chunk_key), metric, period)
                if cid_key in seen:
                    continue
                seen.add(cid_key)
                low = _as_float(item.get("low"))
                high = _as_float(item.get("high"))
                quote = str(item.get("quote") or "").strip()
                matched = results_by.get((period, metric)) or {}
                gv = None
                if low is not None and high is not None:
                    gv = (low + high) / 2.0
                elif low is not None:
                    gv = low
                elif high is not None:
                    gv = high
                rows.append(
                    {
                        "candidate_id": cid_key,
                        "company_id": cid,
                        "doc_id": str(doc_id),
                        "chunk_key": str(chunk_key),
                        "period": period,
                        "metric": metric,
                        "guided_low": low,
                        "guided_high": high,
                        "guided_value": gv,
                        "actual_value": matched.get("value"),
                        "guided_text": quote,
                        "quote_span": quote[:200] if quote else None,
                        "guidance_source_url": url or None,
                        "guidance_source_ref": title or None,
                        "guidance_quote": quote or None,
                        "guidance_as_of": date or None,
                        "source_url": matched.get("url") or url or None,
                        "source_ref": matched.get("title") or title or None,
                        "as_of": matched.get("date") or date or None,
                    }
                )
                if len(rows) >= max(1, int(limit)):
                    return rows
    return rows


def get_ai_candidate(
    company_id: str, candidate_id: str, *, org_id: Optional[str] = None
) -> Dict[str, Any]:
    for row in list_ai_candidates(company_id, org_id=org_id, limit=500):
        if row.get("candidate_id") == candidate_id:
            return row
    raise HTTPException(status_code=404, detail="Candidate not found")


def promote_candidate(
    *,
    company_id: str,
    candidate_id: str,
    actor: Dict[str, Any],
    edits: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Create a label draft from an AI disclosure candidate (hand-label path)."""
    org_id = actor.get("org_id") or actor.get("org")
    row = get_ai_candidate(company_id, candidate_id, org_id=org_id)
    body = {
        "company_id": company_id,
        "period": row.get("period"),
        "metric": row.get("metric"),
        "guided_low": row.get("guided_low"),
        "guided_high": row.get("guided_high"),
        "guided_value": row.get("guided_value"),
        "actual_value": row.get("actual_value"),
        "guided_text": row.get("guided_text") or "",
        "quote_span": row.get("quote_span"),
        "source_url": row.get("source_url") or row.get("guidance_source_url"),
        "source_ref": row.get("source_ref") or row.get("guidance_source_ref"),
        "as_of": row.get("as_of"),
        "guidance_source_url": row.get("guidance_source_url"),
        "guidance_source_ref": row.get("guidance_source_ref"),
        "guidance_quote": row.get("guidance_quote"),
        "guidance_as_of": row.get("guidance_as_of"),
        "notes": f"promoted:{candidate_id}",
    }
    for k, v in (edits or {}).items():
        if k in body or k in (
            "guided_low",
            "guided_high",
            "guided_value",
            "actual_value",
            "period",
            "metric",
            "guided_text",
            "quote_span",
            "source_url",
            "source_ref",
        ):
            body[k] = v
    draft = create_draft(body=body, actor=actor)
    return {"ok": True, "draft": draft, "candidate_id": candidate_id}
