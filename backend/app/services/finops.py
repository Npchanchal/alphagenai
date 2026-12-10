"""CiteAlpha FinOps — org-scoped cash, connectors, approvals, GST, lender packs.

Sister product to GCI. Does not write a published GCI. AI/connectors may draft;
humans approve every money-moving write. Sample books are labeled sample_books.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import HTTPException

_LOCK = threading.Lock()
_PACKAGED = Path(__file__).resolve().parents[1] / "data" / "finops"

CONNECTORS = ("tally", "zoho")
APPROVAL_KINDS = frozenset({"payment", "posting", "gst_pack", "lender_share"})
PAYOUT_STATUSES = frozenset({"draft", "pending_approval", "approved", "sent", "failed", "cancelled"})
SAMPLE_LABEL = "sample_books"


def _root() -> Path:
    env = os.environ.get("INTELLENS_DATA_DIR", "").strip()
    return Path(env) / "finops" if env else _PACKAGED


def _org_path(org_id: str) -> Path:
    digest = hashlib.sha256(org_id.encode("utf-8")).hexdigest()[:16]
    return _root() / f"{digest}.json"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def _empty(org_id: str) -> Dict[str, Any]:
    return {
        "org_id": org_id,
        "updated_at": _now(),
        "kill_switch": False,
        "data_quality": "empty",
        "connectors": {
            "tally": {"status": "disconnected", "last_sync_at": None, "company_name": None, "mode": "agent_upload"},
            "zoho": {"status": "disconnected", "last_sync_at": None, "company_name": None, "mode": "oauth_upload"},
        },
        "banks": [],
        "bank_lines": [],
        "receivables": [],
        "payables": [],
        "approvals": [],
        "payouts": [],
        "gst": {"mismatches": [], "filing_packs": [], "periods": []},
        "lender": {"consents": [], "packs": [], "access_log": []},
        "audit": [],
    }


def _sample_workspace(org_id: str) -> Dict[str, Any]:
    """Deterministic sample books for walkthroughs — never implied as live ERP data."""
    ws = _empty(org_id)
    ws["data_quality"] = SAMPLE_LABEL
    ws["connectors"]["tally"] = {
        "status": "connected",
        "last_sync_at": _now(),
        "company_name": "Sample Traders Pvt Ltd",
        "mode": "agent_upload",
    }
    ws["banks"] = [
        {"id": "bank_hdfc", "name": "HDFC Current", "balance": 18_45_000.0, "as_of": "2026-12-08", "currency": "INR"},
        {"id": "bank_icici", "name": "ICICI Sweep", "balance": 4_20_500.0, "as_of": "2026-12-08", "currency": "INR"},
    ]
    ws["receivables"] = [
        {"id": "ar_1", "party": "North Distributors", "amount": 3_50_000.0, "due": "2026-12-15", "aging_bucket": "0-30", "currency": "INR"},
        {"id": "ar_2", "party": "Coastal Retail", "amount": 1_25_000.0, "due": "2026-11-20", "aging_bucket": "31-60", "currency": "INR"},
        {"id": "ar_3", "party": "Metro Stores", "amount": 2_10_000.0, "due": "2026-10-05", "aging_bucket": "61-90", "currency": "INR"},
    ]
    ws["payables"] = [
        {"id": "ap_1", "party": "PackRight Packaging", "amount": 95_000.0, "due": "2026-12-12", "msme": True, "currency": "INR"},
        {"id": "ap_2", "party": "PowerGrid Utilities", "amount": 48_000.0, "due": "2026-12-20", "msme": False, "currency": "INR"},
    ]
    ws["bank_lines"] = [
        {
            "id": "bl_1",
            "bank_id": "bank_hdfc",
            "date": "2026-12-07",
            "amount": 3_50_000.0,
            "narration": "NEFT NORTH DISTRIBUTORS",
            "match_status": "suggested",
            "matched_to": "ar_1",
        },
        {
            "id": "bl_2",
            "bank_id": "bank_hdfc",
            "date": "2026-12-06",
            "amount": -48_000.0,
            "narration": "UPI POWERGRID",
            "match_status": "unmatched",
            "matched_to": None,
        },
    ]
    ws["gst"] = {
        "periods": [{"period": "2026-11", "gstr1_status": "draft", "gstr3b_status": "open"}],
        "mismatches": [
            {
                "id": "gst_m1",
                "period": "2026-11",
                "party": "PackRight Packaging",
                "purchase_amount": 95_000.0,
                "gstr2b_amount": 90_000.0,
                "reason": "Invoice amount above 2B line",
                "status": "open",
            }
        ],
        "filing_packs": [],
    }
    ws["audit"].append(
        {
            "id": _id("aud"),
            "at": _now(),
            "actor": "system",
            "action": "seed_sample_books",
            "detail": "Loaded sample_books workspace for walkthrough",
        }
    )
    return ws


def _load(org_id: str) -> Dict[str, Any]:
    path = _org_path(org_id)
    if not path.exists():
        return _empty(org_id)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return _empty(org_id)
    if not isinstance(data, dict):
        return _empty(org_id)
    data.setdefault("org_id", org_id)
    return data


def _save(org_id: str, data: Dict[str, Any]) -> None:
    path = _org_path(org_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    data["org_id"] = org_id
    data["updated_at"] = _now()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def _audit(ws: Dict[str, Any], actor: str, action: str, detail: str = "") -> None:
    log = ws.setdefault("audit", [])
    log.append({"id": _id("aud"), "at": _now(), "actor": actor or "unknown", "action": action, "detail": detail})
    ws["audit"] = log[-200:]


def _require_not_killed(ws: Dict[str, Any]) -> None:
    if ws.get("kill_switch"):
        raise HTTPException(
            status_code=423,
            detail="FinOps kill switch is on. Outbound payments, postings, GST packs and lender shares are frozen.",
        )


def workspace(org_id: str, *, seed_sample: bool = False) -> Dict[str, Any]:
    """Return the org workspace. Optionally seed sample books once when empty."""
    with _LOCK:
        ws = _load(org_id)
        if seed_sample and ws.get("data_quality") == "empty" and not ws.get("banks"):
            ws = _sample_workspace(org_id)
            _save(org_id, ws)
        return json.loads(json.dumps(ws))


def reset_workspace(org_id: str) -> Dict[str, Any]:
    with _LOCK:
        path = _org_path(org_id)
        if path.exists():
            path.unlink()
        return _empty(org_id)


def set_kill_switch(org_id: str, *, enabled: bool, actor: str) -> Dict[str, Any]:
    with _LOCK:
        ws = _load(org_id)
        ws["kill_switch"] = bool(enabled)
        _audit(ws, actor, "kill_switch", "on" if enabled else "off")
        _save(org_id, ws)
        return {"kill_switch": ws["kill_switch"], "updated_at": ws["updated_at"]}


def connect_erp(
    org_id: str,
    *,
    connector: str,
    company_name: str,
    actor: str,
    snapshot: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Register Tally/Zoho and optionally ingest a ledger snapshot from the connector agent."""
    key = (connector or "").strip().lower()
    if key not in CONNECTORS:
        raise HTTPException(status_code=400, detail=f"connector must be one of {sorted(CONNECTORS)}")
    name = (company_name or "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="company_name is required")

    with _LOCK:
        ws = _load(org_id)
        _require_not_killed(ws)
        row = ws["connectors"].setdefault(key, {})
        row.update(
            {
                "status": "connected",
                "last_sync_at": _now(),
                "company_name": name[:120],
                "mode": "agent_upload" if key == "tally" else "oauth_upload",
            }
        )
        if snapshot:
            _apply_snapshot(ws, snapshot)
            if ws.get("data_quality") == "empty":
                ws["data_quality"] = "connector_sync"
            elif ws.get("data_quality") == SAMPLE_LABEL:
                ws["data_quality"] = "connector_sync"
        _audit(ws, actor, f"connect_{key}", name)
        _save(org_id, ws)
        return {"connector": key, **row, "data_quality": ws["data_quality"]}


def _apply_snapshot(ws: Dict[str, Any], snapshot: Dict[str, Any]) -> None:
    banks = snapshot.get("banks")
    if isinstance(banks, list) and banks:
        ws["banks"] = [_norm_bank(b, i) for i, b in enumerate(banks) if isinstance(b, dict)][:20]
    ar = snapshot.get("receivables")
    if isinstance(ar, list) and ar:
        ws["receivables"] = [_norm_invoice(r, "ar", i) for i, r in enumerate(ar) if isinstance(r, dict)][:200]
    ap = snapshot.get("payables")
    if isinstance(ap, list) and ap:
        ws["payables"] = [_norm_invoice(p, "ap", i) for i, p in enumerate(ap) if isinstance(p, dict)][:200]


def _norm_bank(row: Dict[str, Any], i: int) -> Dict[str, Any]:
    return {
        "id": str(row.get("id") or f"bank_{i}"),
        "name": str(row.get("name") or f"Bank {i + 1}")[:80],
        "balance": float(row.get("balance") or 0),
        "as_of": str(row.get("as_of") or _now()[:10]),
        "currency": str(row.get("currency") or "INR")[:8],
    }


def _norm_invoice(row: Dict[str, Any], prefix: str, i: int) -> Dict[str, Any]:
    out = {
        "id": str(row.get("id") or f"{prefix}_{i}"),
        "party": str(row.get("party") or "Unknown")[:120],
        "amount": float(row.get("amount") or 0),
        "due": str(row.get("due") or "")[:10],
        "currency": str(row.get("currency") or "INR")[:8],
    }
    if prefix == "ar":
        out["aging_bucket"] = str(row.get("aging_bucket") or "0-30")
    else:
        out["msme"] = bool(row.get("msme"))
    return out


def ingest_bank_statement(
    org_id: str,
    *,
    bank_id: str,
    lines: List[Dict[str, Any]],
    actor: str,
) -> Dict[str, Any]:
    if not bank_id.strip():
        raise HTTPException(status_code=400, detail="bank_id is required")
    if not lines:
        raise HTTPException(status_code=400, detail="Add at least one bank line")
    if len(lines) > 500:
        raise HTTPException(status_code=400, detail="At most 500 bank lines per upload")

    with _LOCK:
        ws = _load(org_id)
        _require_not_killed(ws)
        bank_ids = {b["id"] for b in ws.get("banks") or []}
        if bank_id not in bank_ids and ws.get("banks"):
            raise HTTPException(status_code=400, detail="Unknown bank_id — connect ERP or add the bank first")
        if not ws.get("banks"):
            ws["banks"] = [
                {"id": bank_id, "name": bank_id, "balance": 0.0, "as_of": _now()[:10], "currency": "INR"}
            ]
        existing = {str(x.get("id")) for x in ws.get("bank_lines") or []}
        added = 0
        for raw in lines:
            if not isinstance(raw, dict):
                continue
            lid = str(raw.get("id") or _id("bl"))
            if lid in existing:
                continue
            amount = float(raw.get("amount") or 0)
            ws.setdefault("bank_lines", []).append(
                {
                    "id": lid,
                    "bank_id": bank_id,
                    "date": str(raw.get("date") or _now()[:10])[:10],
                    "amount": amount,
                    "narration": str(raw.get("narration") or "")[:200],
                    "match_status": "unmatched",
                    "matched_to": None,
                }
            )
            existing.add(lid)
            added += 1
        _suggest_matches_locked(ws)
        if ws.get("data_quality") == "empty":
            ws["data_quality"] = "bank_upload"
        _audit(ws, actor, "bank_statement", f"{added} lines on {bank_id}")
        _save(org_id, ws)
        return {"added": added, "bank_lines": len(ws["bank_lines"]), "data_quality": ws["data_quality"]}


def _suggest_matches_locked(ws: Dict[str, Any]) -> int:
    """Suggest AR/AP matches by absolute amount. Does not auto-accept."""
    open_ar = {r["id"]: r for r in ws.get("receivables") or []}
    open_ap = {p["id"]: p for p in ws.get("payables") or []}
    suggested = 0
    for line in ws.get("bank_lines") or []:
        if line.get("match_status") not in (None, "unmatched"):
            continue
        amt = float(line.get("amount") or 0)
        if amt > 0:
            for rid, inv in open_ar.items():
                if abs(float(inv["amount"]) - amt) < 0.01:
                    line["match_status"] = "suggested"
                    line["matched_to"] = rid
                    suggested += 1
                    break
        elif amt < 0:
            for pid, inv in open_ap.items():
                if abs(float(inv["amount"]) + amt) < 0.01:
                    line["match_status"] = "suggested"
                    line["matched_to"] = pid
                    suggested += 1
                    break
    return suggested


def accept_match(org_id: str, *, line_id: str, actor: str) -> Dict[str, Any]:
    with _LOCK:
        ws = _load(org_id)
        for line in ws.get("bank_lines") or []:
            if line.get("id") == line_id:
                if line.get("match_status") != "suggested" or not line.get("matched_to"):
                    raise HTTPException(status_code=400, detail="Line has no suggested match")
                line["match_status"] = "matched"
                _audit(ws, actor, "accept_match", line_id)
                _save(org_id, ws)
                return line
        raise HTTPException(status_code=404, detail="Unknown bank line")


def cash_centre(org_id: str) -> Dict[str, Any]:
    ws = workspace(org_id, seed_sample=True)
    banks = ws.get("banks") or []
    cash = sum(float(b.get("balance") or 0) for b in banks)
    ar = sum(float(r.get("amount") or 0) for r in ws.get("receivables") or [])
    ap = sum(float(p.get("amount") or 0) for p in ws.get("payables") or [])
    aging: Dict[str, float] = {}
    for r in ws.get("receivables") or []:
        bucket = str(r.get("aging_bucket") or "0-30")
        aging[bucket] = aging.get(bucket, 0.0) + float(r.get("amount") or 0)
    unmatched = sum(1 for L in ws.get("bank_lines") or [] if L.get("match_status") in ("unmatched", "suggested"))
    pending = sum(1 for a in ws.get("approvals") or [] if a.get("status") == "pending")
    msme_due = [
        p for p in ws.get("payables") or [] if p.get("msme") and str(p.get("due") or "") <= _now()[:10]
    ]
    # Simple runway: cash / (AP next 30d approx as AP total / 3) — labeled estimate
    monthly_out = max(ap / 3.0, 1.0)
    runway_days = int(cash / monthly_out * 30) if monthly_out else None
    connectors = ws.get("connectors") or {}
    last_sync = max(
        (c.get("last_sync_at") or "" for c in connectors.values() if isinstance(c, dict)),
        default=None,
    ) or None
    return {
        "org_id": org_id,
        "data_quality": ws.get("data_quality"),
        "kill_switch": bool(ws.get("kill_switch")),
        "as_of": max((b.get("as_of") or "" for b in banks), default=_now()[:10]) or _now()[:10],
        "last_sync_at": last_sync,
        "currency": "INR",
        "cash_balance": round(cash, 2),
        "receivables_total": round(ar, 2),
        "payables_total": round(ap, 2),
        "net_working_capital_proxy": round(cash + ar - ap, 2),
        "runway_days_estimate": runway_days,
        "aging": aging,
        "banks": banks,
        "unmatched_bank_lines": unmatched,
        "pending_approvals": pending,
        "msme_overdue_count": len(msme_due),
        "connectors": connectors,
        "alerts": _alerts(ws, cash, unmatched, pending, len(msme_due)),
    }


def _alerts(ws: Dict[str, Any], cash: float, unmatched: int, pending: int, msme: int) -> List[str]:
    out: List[str] = []
    if ws.get("kill_switch"):
        out.append("Kill switch is on — outbound writes are frozen.")
    if ws.get("data_quality") == SAMPLE_LABEL:
        out.append("Showing sample books for walkthrough — not your live ERP.")
    if cash < 5_00_000:
        out.append("Cash balance is under ₹5 lakh — review runway.")
    if unmatched:
        out.append(f"{unmatched} bank line(s) need a match decision.")
    if pending:
        out.append(f"{pending} approval(s) waiting.")
    if msme:
        out.append(f"{msme} MSME payable(s) at or past due — 45-day clock.")
    gst_open = sum(1 for m in (ws.get("gst") or {}).get("mismatches") or [] if m.get("status") == "open")
    if gst_open:
        out.append(f"{gst_open} GST / ITC mismatch(es) open.")
    return out


def create_payout(
    org_id: str,
    *,
    beneficiary: str,
    amount: float,
    actor: str,
    note: str = "",
    require_checker: bool = True,
) -> Dict[str, Any]:
    if amount <= 0:
        raise HTTPException(status_code=400, detail="amount must be positive")
    who = (beneficiary or "").strip()
    if not who:
        raise HTTPException(status_code=400, detail="beneficiary is required")

    with _LOCK:
        ws = _load(org_id)
        _require_not_killed(ws)
        payout_id = _id("pay")
        approval_id = _id("apr")
        approval = {
            "id": approval_id,
            "kind": "payment",
            "status": "pending",
            "amount": float(amount),
            "currency": "INR",
            "summary": f"Pay {who} ₹{amount:,.2f}",
            "ref_id": payout_id,
            "maker": actor,
            "checker": None,
            "require_checker": bool(require_checker),
            "created_at": _now(),
            "decided_at": None,
        }
        payout = {
            "id": payout_id,
            "beneficiary": who[:120],
            "amount": float(amount),
            "currency": "INR",
            "status": "pending_approval",
            "approval_id": approval_id,
            "note": (note or "")[:240],
            "created_at": _now(),
            "sent_at": None,
        }
        ws.setdefault("approvals", []).append(approval)
        ws.setdefault("payouts", []).append(payout)
        _audit(ws, actor, "payout_draft", payout_id)
        _save(org_id, ws)
        return {"payout": payout, "approval": approval}


def decide_approval(
    org_id: str,
    *,
    approval_id: str,
    decision: str,
    actor: str,
) -> Dict[str, Any]:
    decision = (decision or "").strip().lower()
    if decision not in ("approve", "reject"):
        raise HTTPException(status_code=400, detail="decision must be approve or reject")

    with _LOCK:
        ws = _load(org_id)
        if decision == "approve":
            _require_not_killed(ws)
        approval = next((a for a in ws.get("approvals") or [] if a.get("id") == approval_id), None)
        if not approval:
            raise HTTPException(status_code=404, detail="Unknown approval")
        if approval.get("status") != "pending":
            raise HTTPException(status_code=400, detail="Approval already decided")
        if approval.get("require_checker") and approval.get("maker") == actor:
            raise HTTPException(status_code=403, detail="Maker-checker: a different seat must approve")

        approval["status"] = "approved" if decision == "approve" else "rejected"
        approval["checker"] = actor
        approval["decided_at"] = _now()

        ref = approval.get("ref_id")
        kind = approval.get("kind")
        if kind == "payment":
            for p in ws.get("payouts") or []:
                if p.get("id") == ref:
                    if decision == "approve":
                        p["status"] = "sent"
                        p["sent_at"] = _now()
                    else:
                        p["status"] = "cancelled"
                    break
        elif kind == "gst_pack":
            for pack in (ws.get("gst") or {}).get("filing_packs") or []:
                if pack.get("id") == ref:
                    pack["status"] = "approved" if decision == "approve" else "rejected"
                    pack["decided_at"] = _now()
                    break
        elif kind == "lender_share":
            for pack in (ws.get("lender") or {}).get("packs") or []:
                if pack.get("id") == ref:
                    pack["status"] = "shared" if decision == "approve" else "rejected"
                    pack["decided_at"] = _now()
                    break

        _audit(ws, actor, f"approval_{decision}", approval_id)
        _save(org_id, ws)
        return approval


def list_approvals(org_id: str, *, status: Optional[str] = None) -> Dict[str, Any]:
    ws = workspace(org_id)
    rows = ws.get("approvals") or []
    if status:
        rows = [a for a in rows if a.get("status") == status]
    return {"approvals": list(reversed(rows)), "kill_switch": bool(ws.get("kill_switch"))}


def list_payouts(org_id: str) -> Dict[str, Any]:
    ws = workspace(org_id)
    return {"payouts": list(reversed(ws.get("payouts") or [])), "kill_switch": bool(ws.get("kill_switch"))}


def gst_overview(org_id: str) -> Dict[str, Any]:
    ws = workspace(org_id, seed_sample=True)
    gst = ws.get("gst") or {}
    return {
        "data_quality": ws.get("data_quality"),
        "periods": gst.get("periods") or [],
        "mismatches": gst.get("mismatches") or [],
        "filing_packs": gst.get("filing_packs") or [],
        "kill_switch": bool(ws.get("kill_switch")),
    }


def resolve_gst_mismatch(org_id: str, *, mismatch_id: str, actor: str, note: str = "") -> Dict[str, Any]:
    with _LOCK:
        ws = _load(org_id)
        for m in (ws.get("gst") or {}).setdefault("mismatches", []):
            if m.get("id") == mismatch_id:
                m["status"] = "resolved"
                m["resolved_at"] = _now()
                m["note"] = (note or "")[:240]
                _audit(ws, actor, "gst_resolve", mismatch_id)
                _save(org_id, ws)
                return m
        raise HTTPException(status_code=404, detail="Unknown mismatch")


def create_gst_filing_pack(org_id: str, *, period: str, actor: str) -> Dict[str, Any]:
    period = (period or "").strip()
    if not period:
        raise HTTPException(status_code=400, detail="period is required (YYYY-MM)")
    with _LOCK:
        ws = _load(org_id)
        _require_not_killed(ws)
        open_m = [m for m in (ws.get("gst") or {}).get("mismatches") or [] if m.get("status") == "open" and m.get("period") == period]
        pack_id = _id("gpack")
        approval_id = _id("apr")
        pack = {
            "id": pack_id,
            "period": period,
            "status": "pending_approval",
            "open_mismatches": len(open_m),
            "approval_id": approval_id,
            "created_at": _now(),
            "decided_at": None,
            "note": "Human must file on the GST portal after approval — FinOps does not auto-file.",
        }
        approval = {
            "id": approval_id,
            "kind": "gst_pack",
            "status": "pending",
            "amount": None,
            "currency": "INR",
            "summary": f"GST filing pack {period}",
            "ref_id": pack_id,
            "maker": actor,
            "checker": None,
            "require_checker": True,
            "created_at": _now(),
            "decided_at": None,
        }
        ws.setdefault("gst", {}).setdefault("filing_packs", []).append(pack)
        ws.setdefault("approvals", []).append(approval)
        _audit(ws, actor, "gst_pack", pack_id)
        _save(org_id, ws)
        return {"pack": pack, "approval": approval}


def grant_lender_consent(
    org_id: str,
    *,
    lender_name: str,
    scope: List[str],
    actor: str,
    days: int = 30,
) -> Dict[str, Any]:
    name = (lender_name or "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="lender_name is required")
    allowed = {"cash", "gst", "aging", "banks"}
    clean_scope = [s for s in scope if s in allowed] or ["cash", "aging"]
    days = max(1, min(int(days or 30), 90))

    with _LOCK:
        ws = _load(org_id)
        consent_id = _id("con")
        token = secrets.token_urlsafe(24)
        consent = {
            "id": consent_id,
            "lender_name": name[:120],
            "scope": clean_scope,
            "token": token,
            "status": "active",
            "created_at": _now(),
            "expires_at": _expiry(days),
            "created_by": actor,
        }
        ws.setdefault("lender", {}).setdefault("consents", []).append(consent)
        _audit(ws, actor, "lender_consent", consent_id)
        _save(org_id, ws)
        return {
            "consent": {k: v for k, v in consent.items() if k != "token"},
            "portal_path": f"/api/finops/lender/pack/{token}",
            "token": token,
        }


def _expiry(days: int) -> str:
    from datetime import timedelta

    return (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")


def request_lender_pack(org_id: str, *, consent_id: str, actor: str) -> Dict[str, Any]:
    with _LOCK:
        ws = _load(org_id)
        _require_not_killed(ws)
        consent = next((c for c in (ws.get("lender") or {}).get("consents") or [] if c.get("id") == consent_id), None)
        if not consent or consent.get("status") != "active":
            raise HTTPException(status_code=404, detail="Unknown or inactive consent")
        pack_id = _id("lpack")
        approval_id = _id("apr")
        pack = {
            "id": pack_id,
            "consent_id": consent_id,
            "lender_name": consent.get("lender_name"),
            "scope": consent.get("scope"),
            "status": "pending_approval",
            "approval_id": approval_id,
            "token": consent.get("token"),
            "created_at": _now(),
            "decided_at": None,
        }
        approval = {
            "id": approval_id,
            "kind": "lender_share",
            "status": "pending",
            "amount": None,
            "currency": "INR",
            "summary": f"Share FinOps pack with {consent.get('lender_name')}",
            "ref_id": pack_id,
            "maker": actor,
            "checker": None,
            "require_checker": True,
            "created_at": _now(),
            "decided_at": None,
        }
        ws.setdefault("lender", {}).setdefault("packs", []).append(pack)
        ws.setdefault("approvals", []).append(approval)
        _audit(ws, actor, "lender_pack_request", pack_id)
        _save(org_id, ws)
        return {"pack": {k: v for k, v in pack.items() if k != "token"}, "approval": approval}


def lender_pack_by_token(token: str) -> Dict[str, Any]:
    """Read-only lender portal. Logs access. No write."""
    if not token or len(token) < 16:
        raise HTTPException(status_code=404, detail="Unknown pack")
    root = _root()
    if not root.exists():
        raise HTTPException(status_code=404, detail="Unknown pack")

    with _LOCK:
        for path in root.glob("*.json"):
            try:
                ws = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            consents = (ws.get("lender") or {}).get("consents") or []
            consent = next((c for c in consents if c.get("token") == token and c.get("status") == "active"), None)
            if not consent:
                continue
            if str(consent.get("expires_at") or "") < _now():
                raise HTTPException(status_code=410, detail="Consent expired")
            packs = (ws.get("lender") or {}).get("packs") or []
            shared = next(
                (p for p in packs if p.get("token") == token and p.get("status") == "shared"),
                None,
            )
            if not shared:
                raise HTTPException(status_code=403, detail="Pack not yet approved for sharing")
            scope = set(consent.get("scope") or [])
            payload: Dict[str, Any] = {
                "lender_name": consent.get("lender_name"),
                "scope": sorted(scope),
                "as_of": _now()[:10],
                "data_quality": ws.get("data_quality"),
                "org_label": "Consented FinOps pack",
                "disclaimer": "Read-only. CiteAlpha FinOps does not underwrite credit or recommend facilities.",
            }
            if "cash" in scope or "banks" in scope:
                payload["cash_balance"] = sum(float(b.get("balance") or 0) for b in ws.get("banks") or [])
                payload["banks"] = ws.get("banks") or []
            if "aging" in scope:
                payload["receivables"] = ws.get("receivables") or []
                payload["payables"] = ws.get("payables") or []
            if "gst" in scope:
                payload["gst_periods"] = (ws.get("gst") or {}).get("periods") or []
                payload["gst_mismatches_open"] = sum(
                    1 for m in (ws.get("gst") or {}).get("mismatches") or [] if m.get("status") == "open"
                )
            (ws.setdefault("lender", {}).setdefault("access_log", [])).append(
                {"at": _now(), "consent_id": consent.get("id"), "pack_id": shared.get("id")}
            )
            ws["lender"]["access_log"] = ws["lender"]["access_log"][-100:]
            _save(str(ws.get("org_id") or ""), ws)
            return payload
    raise HTTPException(status_code=404, detail="Unknown pack")


def lender_admin(org_id: str) -> Dict[str, Any]:
    ws = workspace(org_id)
    lender = ws.get("lender") or {}
    consents = [{k: v for k, v in c.items() if k != "token"} for c in lender.get("consents") or []]
    packs = [{k: v for k, v in p.items() if k != "token"} for p in lender.get("packs") or []]
    return {
        "consents": list(reversed(consents)),
        "packs": list(reversed(packs)),
        "access_log": list(reversed(lender.get("access_log") or [])),
        "kill_switch": bool(ws.get("kill_switch")),
    }


def audit_tail(org_id: str, *, limit: int = 50) -> Dict[str, Any]:
    ws = workspace(org_id)
    rows = list(reversed(ws.get("audit") or []))[: max(1, min(limit, 200))]
    return {"audit": rows, "kill_switch": bool(ws.get("kill_switch"))}
