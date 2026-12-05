"""Design-partner quality feedback — does not mutate GCI scores."""

from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from fastapi import HTTPException

from app.data.seed import get_data, save_data

log = logging.getLogger("intellens.feedback")

KINDS = frozenset(
    {
        "wrong_band",
        "wrong_period",
        "wrong_label",
        "missing_source",
        "nps",
        "convert_intent",
        "method_comment",
    }
)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _store() -> List[Dict[str, Any]]:
    return get_data().setdefault("partner_feedback", [])


def create(
    *,
    company_id: str,
    kind: str,
    comment: str = "",
    period: Optional[str] = None,
    metric: Optional[str] = None,
    nps: Optional[int] = None,
    actor: Optional[Dict[str, Any]] = None,
    method_code: Optional[str] = None,
    lab_code: Optional[str] = None,
    algorithm_id: Optional[str] = None,
    email: Optional[str] = None,
    name: Optional[str] = None,
    firm: Optional[str] = None,
) -> Dict[str, Any]:
    k = (kind or "").strip().lower()
    if k not in KINDS:
        raise HTTPException(status_code=400, detail=f"kind must be one of {sorted(KINDS)}")
    if not (company_id or "").strip() and k not in ("nps", "convert_intent", "method_comment"):
        raise HTTPException(status_code=400, detail="company_id required")
    actor = actor or {}
    row = {
        "id": f"fb_{uuid4().hex[:12]}",
        "company_id": (company_id or "").strip() or None,
        "period": period,
        "metric": metric,
        "kind": k,
        "comment": (comment or "").strip()[:2000],
        "nps": nps,
        "status": "open",
        "org_id": actor.get("org_id") or actor.get("org"),
        "user_id": actor.get("user_id"),
        "method_code": (method_code or "").strip() or None,
        "lab_code": (lab_code or "").strip() or None,
        "algorithm_id": (algorithm_id or "").strip() or None,
        "email": (email or "").strip() or None,
        "name": (name or "").strip() or None,
        "firm": (firm or "").strip() or None,
        "created_at": _now(),
    }
    _store().append(row)
    save_data()
    _touch_pilot_checklist(str(actor.get("org_id") or ""), k)
    if k in ("wrong_band", "wrong_period", "wrong_label", "missing_source") and row.get("company_id"):
        try:
            from app.services import labeling_queue as lq

            qitem = lq.enqueue(
                company_id=str(row["company_id"]),
                org_id=str(row.get("org_id") or "demo"),
                priority="high",
                note=(
                    f"Partner feedback {k}"
                    + (f" {row.get('period') or ''} {row.get('metric') or ''}".rstrip())
                    + (f": {row['comment'][:180]}" if row.get("comment") else "")
                ).strip(),
                requested_by=str(actor.get("user_id") or actor.get("key") or "feedback"),
            )
            row["queue_item_id"] = qitem.get("id")
            save_data()
        except Exception:
            pass
    return row


def create_method_comment(
    *,
    name: str,
    email: str,
    comment: str,
    firm: str = "",
    method_code: Optional[str] = None,
    lab_code: Optional[str] = None,
) -> Dict[str, Any]:
    """Public guest comment on a catalogue or Method Lab method — never moves a GCI."""
    from app.services import gci_scoring as g

    nm = (name or "").strip()
    em = (email or "").strip()
    body = (comment or "").strip()
    if not nm:
        raise HTTPException(status_code=422, detail="name required")
    if not em or not _EMAIL_RE.match(em):
        raise HTTPException(status_code=422, detail="valid email required")
    if not body:
        raise HTTPException(status_code=422, detail="comment required")

    m_code = (method_code or "").strip().lower() or None
    l_code = (lab_code or "").strip().lower() or None
    if bool(m_code) == bool(l_code):
        raise HTTPException(
            status_code=422,
            detail="Provide exactly one of method_code (catalogue) or lab_code (Method Lab)",
        )

    algorithm_id: Optional[str] = None
    if m_code:
        held = next((m for m in g.GCI_METHODS if m["code"] == m_code), None)
        if held is None:
            raise HTTPException(status_code=422, detail=f"unknown method_code {m_code!r}")
        algorithm_id = str(held["algorithm_id"])
    else:
        held_lab = next((m for m in g.LAB_METHODS if m["code"] == l_code), None)
        if held_lab is None:
            raise HTTPException(status_code=422, detail=f"unknown lab_code {l_code!r}")
        gci_m = held_lab.get("gci_method")
        if gci_m:
            cat = next((m for m in g.GCI_METHODS if m["code"] == gci_m), None)
            if cat:
                algorithm_id = str(cat["algorithm_id"])

    row = create(
        company_id="",
        kind="method_comment",
        comment=body,
        method_code=m_code,
        lab_code=l_code,
        algorithm_id=algorithm_id,
        email=em,
        name=nm,
        firm=(firm or "").strip()[:200],
        actor={},
    )
    _notify_method_comment(row)
    return row


def _notify_method_comment(row: Dict[str, Any]) -> None:
    """Mail sales inboxes; send failure does not unstore the row."""
    from app.services.pilot_request import pilot_notify_addresses
    from app.services import mailer

    addresses = pilot_notify_addresses()
    if not addresses:
        return
    target = row.get("method_code") or row.get("lab_code") or "—"
    kind = "catalogue" if row.get("method_code") else "lab"
    subject = f"CiteAlpha method comment — {target}"
    body = "\n".join(
        [
            f"Name: {row.get('name') or ''}",
            f"Email: {row.get('email') or ''}",
            f"Firm: {row.get('firm') or '—'}",
            f"Kind: {kind}",
            f"Method: {target}",
            f"Algorithm: {row.get('algorithm_id') or '—'}",
            "",
            str(row.get("comment") or ""),
            "",
            f"Feedback {row.get('id')} · {row.get('created_at')}",
        ]
    )
    reply_to = str(row.get("email") or "")
    results: List[Dict[str, Any]] = []
    for addr in addresses:
        try:
            sent = mailer.send_mail(to=addr, subject=subject, body=body, reply_to=reply_to)
        except Exception as exc:  # noqa: BLE001
            log.exception("method_comment_notify_failed")
            sent = {"status": "error", "to": addr, "detail": str(exc)}
        results.append({"to": sent.get("to") or addr, "status": sent.get("status") or "error"})
    row["notify"] = results
    save_data()


def list_feedback(
    *,
    org_id: Optional[str] = None,
    status: Optional[str] = None,
) -> List[Dict[str, Any]]:
    rows = list(_store())
    if org_id:
        rows = [r for r in rows if r.get("org_id") == org_id]
    if status:
        rows = [r for r in rows if r.get("status") == status]
    return sorted(rows, key=lambda r: r.get("created_at") or "", reverse=True)


def set_status(item_id: str, status: str) -> Dict[str, Any]:
    if status not in ("open", "ack", "closed"):
        raise HTTPException(status_code=400, detail="status must be open|ack|closed")
    for row in _store():
        if row.get("id") == item_id:
            row["status"] = status
            row["updated_at"] = _now()
            save_data()
            return row
    raise HTTPException(status_code=404, detail="Feedback not found")


def counts_for_org(org_id: str) -> Dict[str, int]:
    rows = [r for r in _store() if r.get("org_id") == org_id]
    return {
        "total": len(rows),
        "open": sum(1 for r in rows if r.get("status") == "open"),
        "quality": sum(
            1
            for r in rows
            if r.get("kind") in ("wrong_band", "wrong_period", "wrong_label", "missing_source")
        ),
        "nps": sum(1 for r in rows if r.get("kind") == "nps"),
        "convert_intent": sum(1 for r in rows if r.get("kind") == "convert_intent"),
        "method_comment": sum(1 for r in rows if r.get("kind") == "method_comment"),
    }


def _touch_pilot_checklist(org_id: str, kind: str) -> None:
    if not org_id:
        return
    data = get_data()
    row = (data.get("pilot_checklists") or {}).get(org_id)
    if not row:
        return
    items = row.setdefault("items", {})
    if kind in ("wrong_band", "wrong_period", "wrong_label", "missing_source"):
        items["quality_feedback"] = True
    if kind == "convert_intent":
        items["convert_intent"] = True
        row["convert_intent"] = "yes"
    save_data()
