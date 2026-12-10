"""MSA billing (B2B) + retail paywall (B2C)."""

from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import HTTPException

from app.data.seed import get_data, save_data

# Illustrative INR list prices — commercial pack is source of truth for contracts
RETAIL_PRICE_INR = float(os.environ.get("RETAIL_PRICE_INR", "4999"))
DESK_SEAT_INR = float(os.environ.get("DESK_SEAT_INR", "45000"))


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _store() -> Dict[str, Any]:
    data = get_data()
    return data.setdefault("billing", {"invoices": [], "subscriptions": {}})


def retail_marketing_allowed() -> bool:
    from app.services.legal_attest import sebi_retail_status

    return sebi_retail_status() == "counsel_approved"


def create_msa_invoice(
    *,
    org_id: str,
    plan: str,
    seats: int,
    amount_inr: Optional[float] = None,
    po_number: Optional[str] = None,
    coverage: Optional[Any] = None,
    buyer_gstin: Optional[str] = None,
) -> Dict[str, Any]:
    """``coverage`` records the markets and exchanges sold (``*``, ``IN``, ``IN:NSE``, ``US``).
    Signing does not open them: an owner can sign their own form, so platform billing
    applies the scope (``orgs.set_coverage``), as it does the plan."""
    from app.services import market_scope

    plan_n = (plan or "desk").lower()
    seats_n = max(1, int(seats))
    grants = market_scope.normalize_grants(coverage) if coverage else None
    if coverage and not grants:
        raise HTTPException(status_code=400, detail="coverage names no market or exchange")
    if amount_inr is None:
        amount_inr = DESK_SEAT_INR * seats_n if plan_n in ("desk", "pilot") else DESK_SEAT_INR * seats_n
    inv = {
        "id": f"msa-{uuid.uuid4().hex[:10]}",
        "org_id": org_id,
        "kind": "msa",
        "plan": plan_n,
        "seats": seats_n,
        "coverage": grants,
        "amount_inr": float(amount_inr),
        "currency": "INR",
        "status": "issued",
        "po_number": po_number,
        "esign_status": "pending",
        "created_at": _now(),
        "pay_url": None,
    }
    _apply_gst(inv, buyer_gstin)
    store = _store()
    store["invoices"].append(inv)
    save_data()
    try:
        from app.db.auth_db import insert_billing, use_db_auth

        if use_db_auth():
            insert_billing(
                {
                    "id": inv["id"],
                    "org_id": org_id,
                    "kind": "msa",
                    "status": "issued",
                    "amount_inr": inv["amount_inr"],
                    "payload": inv,
                    "created_at": inv["created_at"],
                }
            )
    except Exception:
        pass
    return inv


def sign_msa(invoice_id: str, *, signer_email: str, org_id: str) -> Dict[str, Any]:
    store = _store()
    for inv in store["invoices"]:
        if (
            inv["id"] == invoice_id
            and inv.get("kind") == "msa"
            and str(inv.get("org_id") or "") == org_id
        ):
            if inv.get("signable") is False:
                raise HTTPException(
                    status_code=400,
                    detail=inv.get("block_reason") or "This order cannot be signed yet.",
                )
            inv["esign_status"] = "signed"
            inv["signed_by"] = signer_email
            inv["signed_at"] = _now()
            inv["status"] = "active"
            store["subscriptions"][inv["org_id"]] = {
                "plan": inv["plan"],
                "seats": inv["seats"],
                "coverage": inv.get("coverage"),
                "invoice_id": inv["id"],
                "status": "active",
            }
            save_data()
            return inv
    raise HTTPException(status_code=404, detail="MSA invoice not found")


def create_retail_checkout(*, org_id: str, user_email: str) -> Dict[str, Any]:
    """Quote-only (W8.8). No PSP, including after a future retail attest."""
    del org_id, user_email
    raise HTTPException(
        status_code=403,
        detail="Paid plans are quote and order form only. There is no in-app checkout.",
    )


def confirm_retail_payment(order_id: str, *, payment_ref: str = "") -> Dict[str, Any]:
    """Refused until a payment provider is wired (W8.8). Arguments kept for the route."""
    del order_id, payment_ref
    raise HTTPException(
        status_code=403,
        detail="Paid plans are quote and order form only. There is no in-app checkout.",
    )


def create_msa_from_pilot(
    *,
    org_id: str,
    seats: int = 5,
    signer_hint: Optional[str] = None,
) -> Dict[str, Any]:
    """Pilot → paid path: issue Desk MSA after pilot checklist is ready."""
    inv = create_msa_invoice(org_id=org_id, plan="desk", seats=seats)
    inv["conversion_path"] = "pilot_to_desk"
    inv["signer_hint"] = signer_hint
    inv["next_steps"] = [
        "Complete the pilot checklist in the Analyst Workbench",
        "Sign the order form (e-sign or wet-ink via counsel)",
        "Provision Desk seats",
        "Invoicing is by quote. There is no in-app payment.",
    ]
    save_data()
    return inv


def list_invoices(org_id: Optional[str] = None) -> List[Dict[str, Any]]:
    rows = list(_store().get("invoices") or [])
    if org_id:
        rows = [r for r in rows if r.get("org_id") == org_id]
    return rows


def subscription_for(org_id: str) -> Optional[Dict[str, Any]]:
    return (_store().get("subscriptions") or {}).get(org_id)


GST_RATE = 0.18
END_REASONS = frozenset(
    {
        "price",
        "coverage",
        "cite_not_trusted",
        "score_moved_without_changelog",
        "never_cited",
        "budget",
        "other",
    }
)


def _apply_gst(inv: Dict[str, Any], buyer_gstin: Optional[str]) -> None:
    """Tax arithmetic. A tax invoice exists only when both GSTINs are on the record."""
    taxable = float(inv["amount_inr"])
    tax = round(taxable * GST_RATE, 2)
    supplier = (os.environ.get("INTELLENS_GSTIN") or "").strip() or None
    supplier_state = (os.environ.get("INTELLENS_GST_STATE") or "").strip()
    buyer = (buyer_gstin or "").strip() or None
    buyer_state = buyer[:2] if buyer and len(buyer) >= 2 and buyer[:2].isdigit() else ""
    intra = bool(supplier_state and buyer_state and supplier_state == buyer_state)
    half = round(tax / 2, 2)
    inv.update(
        {
            "taxable_inr": taxable,
            "gst_rate": GST_RATE,
            "cgst_inr": half if intra else 0.0,
            "sgst_inr": round(tax - half, 2) if intra else 0.0,
            "igst_inr": 0.0 if intra else tax,
            "tax_inr": tax,
            "total_inr": round(taxable + tax, 2),
            "supplier_gstin": supplier,
            "buyer_gstin": buyer,
            "tax_invoice": bool(supplier and buyer),
            "payment_reference": None,
            "payment_status": "unpaid",
        }
    )
    if inv["tax_invoice"]:
        inv["tax_note"] = None
    else:
        inv["tax_note"] = (
            "A GSTIN is missing, so this is a proforma until finance records both GSTINs."
        )


def _coverage_for_quote(company_id: str) -> Dict[str, Any]:
    """What may be sold for this name. Does not invent a score or a history."""
    from app.services.repository import get_company_gci
    from app.services.score_policy import HAND_LABELED, RANKABLE_TIERS

    detail = get_company_gci(company_id)
    quality = detail.data_quality
    tier = detail.confidence_tier
    labeled = quality == HAND_LABELED and tier in RANKABLE_TIERS
    citeable = False
    try:
        from app.data.gci_score_cache import get_listing_score

        cached = get_listing_score(company_id) or {}
        citeable = cached.get("series_kind") == "citeable_pit" and cached.get("confidence_tier") in RANKABLE_TIERS
    except Exception:
        citeable = False
    return {
        "company_id": company_id,
        "name": detail.name,
        "data_quality": quality,
        "confidence_tier": tier,
        "as_of": detail.as_of,
        "labeled": labeled,
        "citeable_history": citeable,
    }


def create_quote(
    *,
    org_id: str,
    plan: str,
    seats: int,
    amount_inr: float,
    company_ids: List[str],
    redistribution_accepted: bool,
    buyer_gstin: Optional[str] = None,
) -> Dict[str, Any]:
    """Enterprise or One-Stop order. The rupee amount is typed by a person.

    A company is included only when it is hand-labeled and Established or Deep.
    Enterprise and One-Stop also need a citeable point-in-time series.
    """
    plan_n = (plan or "").lower().replace("_", "").replace("-", "")
    if plan_n in ("onestop",):
        plan_n = "onestop"
    elif plan_n == "enterprise":
        plan_n = "enterprise"
    elif plan_n == "desk":
        plan_n = "desk"
    else:
        raise HTTPException(status_code=400, detail="plan must be desk, enterprise, or onestop")
    if amount_inr is None or float(amount_inr) <= 0:
        raise HTTPException(status_code=400, detail="Type the rupee amount. The pricing sheet is not a quote.")
    if not company_ids:
        raise HTTPException(status_code=400, detail="Name the companies on the order.")
    rows = [_coverage_for_quote(cid) for cid in company_ids]
    blocked = [row for row in rows if not row["labeled"]]
    history_short = [
        row for row in rows if row["labeled"] and not row["citeable_history"] and plan_n in ("enterprise", "onestop")
    ]
    reasons = []
    if blocked:
        reasons.append(
            "Not hand-labeled at Established or Deep: " + ", ".join(row["company_id"] for row in blocked)
        )
    if history_short:
        reasons.append(
            "No citeable point-in-time history: " + ", ".join(row["company_id"] for row in history_short)
        )
    if not redistribution_accepted:
        reasons.append("The order must accept the clause that GCI is not advice, a rating, or a call.")
    from app.services.legal import REDISTRIBUTION_CLAUSE

    signable = not reasons
    inv = create_msa_invoice(
        org_id=org_id,
        plan=plan_n,
        seats=seats,
        amount_inr=float(amount_inr),
        buyer_gstin=buyer_gstin,
    )
    inv["kind"] = "quote"
    inv["companies"] = rows
    inv["redistribution_clause"] = REDISTRIBUTION_CLAUSE
    inv["redistribution_accepted"] = bool(redistribution_accepted)
    inv["signable"] = signable
    inv["block_reason"] = "; ".join(reasons) if reasons else None
    if not signable:
        inv["status"] = "draft"
    save_data()
    return inv


def record_payment(
    invoice_id: str,
    *,
    org_id: str,
    payment_reference: str,
    amount_inr: Optional[float] = None,
) -> Dict[str, Any]:
    """A person records a bank or UPI reference. This does not call a payment provider."""
    reference = (payment_reference or "").strip()
    if len(reference) < 4:
        raise HTTPException(status_code=400, detail="A payment reference is required.")
    store = _store()
    for inv in store["invoices"]:
        if inv["id"] != invoice_id or str(inv.get("org_id") or "") != org_id:
            continue
        if amount_inr is not None and abs(float(amount_inr) - float(inv.get("total_inr") or inv["amount_inr"])) > 1:
            raise HTTPException(status_code=400, detail="The amount does not match the invoice total.")
        inv["payment_reference"] = reference
        inv["payment_status"] = "recorded"
        inv["paid_at"] = _now()
        save_data()
        return inv
    raise HTTPException(status_code=404, detail="Invoice not found")


def end_subscription(org_id: str, *, reason: str, note: str = "") -> Dict[str, Any]:
    """Why a desk left. A reason is required. ``other`` needs a note."""
    if reason not in END_REASONS:
        raise HTTPException(status_code=400, detail="Pick a reason from the list.")
    if reason == "other" and not (note or "").strip():
        raise HTTPException(status_code=400, detail="Say what the other reason was.")
    store = _store()
    sub = (store.get("subscriptions") or {}).get(org_id) or {"org_id": org_id, "status": "none"}
    sub = dict(sub)
    sub["status"] = "ended"
    sub["end_reason"] = reason
    sub["end_note"] = (note or "").strip()
    sub["ended_at"] = _now()
    store.setdefault("subscriptions", {})[org_id] = sub
    store.setdefault("ends", []).append({"org_id": org_id, **{k: sub[k] for k in ("end_reason", "end_note", "ended_at")}})
    save_data()
    return sub
