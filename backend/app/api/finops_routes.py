"""CiteAlpha FinOps API — cash, connectors, payouts, GST, lender portal."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from app.services.entitlements import has_feature, resolve_actor
from app.services.pilot_checklist import pilot_evaluation_ended

router = APIRouter()


async def _require_finops(request: Request, ent: Dict[str, Any] = Depends(resolve_actor)) -> Dict[str, Any]:
    if ent.get("kind") == "guest" or ent.get("source") == "guest":
        if ent.get("user_id"):
            raise HTTPException(status_code=403, detail="Sign in with a FinOps seat to open the cash centre")
        raise HTTPException(status_code=401, detail="Authentication required")
    if not has_feature(ent, "finops"):
        if ent.get("plan") == "pilot" and pilot_evaluation_ended(str(ent.get("org_id") or "")):
            raise HTTPException(status_code=403, detail="This evaluation has ended. FinOps stays on a paid desk.")
        raise HTTPException(
            status_code=403,
            detail=f"Plan {ent.get('plan')} / role {ent.get('role')} lacks finops",
        )
    return ent


def _actor(ent: Dict[str, Any]) -> str:
    return str(ent.get("email") or ent.get("user_id") or ent.get("role") or "seat")


def _org(ent: Dict[str, Any]) -> str:
    org = str(ent.get("org_id") or "").strip()
    if not org:
        raise HTTPException(status_code=403, detail="Organisation required for FinOps")
    return org


class ConnectBody(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=120)
    snapshot: Optional[Dict[str, Any]] = None


class BankStatementBody(BaseModel):
    bank_id: str = Field(..., min_length=1, max_length=64)
    lines: List[Dict[str, Any]] = Field(..., min_length=1)


class MatchBody(BaseModel):
    line_id: str


class PayoutBody(BaseModel):
    beneficiary: str = Field(..., min_length=1, max_length=120)
    amount: float = Field(..., gt=0)
    note: str = ""
    require_checker: bool = True


class DecisionBody(BaseModel):
    decision: str = Field(..., pattern="^(approve|reject)$")


class KillSwitchBody(BaseModel):
    enabled: bool


class GstResolveBody(BaseModel):
    note: str = ""


class GstPackBody(BaseModel):
    period: str = Field(..., min_length=4, max_length=16)


class LenderConsentBody(BaseModel):
    lender_name: str = Field(..., min_length=1, max_length=120)
    scope: List[str] = Field(default_factory=lambda: ["cash", "aging"])
    days: int = Field(default=30, ge=1, le=90)


class LenderPackBody(BaseModel):
    consent_id: str


@router.get("/api/finops/cash")
def finops_cash(ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.cash_centre(_org(ent))


@router.get("/api/finops/workspace")
def finops_workspace(ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    ws = finops.workspace(_org(ent), seed_sample=True)
    # Never leak lender tokens to the desk JSON dump
    lender = ws.get("lender") or {}
    ws = {
        **ws,
        "lender": {
            "consents": [{k: v for k, v in c.items() if k != "token"} for c in lender.get("consents") or []],
            "packs": [{k: v for k, v in p.items() if k != "token"} for p in lender.get("packs") or []],
            "access_log": lender.get("access_log") or [],
        },
    }
    return ws


@router.post("/api/finops/connectors/{connector}")
def finops_connect(connector: str, body: ConnectBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.connect_erp(
        _org(ent),
        connector=connector,
        company_name=body.company_name,
        actor=_actor(ent),
        snapshot=body.snapshot,
    )


@router.post("/api/finops/bank-statements")
def finops_bank_statement(body: BankStatementBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.ingest_bank_statement(
        _org(ent),
        bank_id=body.bank_id,
        lines=body.lines,
        actor=_actor(ent),
    )


@router.post("/api/finops/matches/accept")
def finops_accept_match(body: MatchBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.accept_match(_org(ent), line_id=body.line_id, actor=_actor(ent))


@router.get("/api/finops/approvals")
def finops_approvals(status: Optional[str] = None, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.list_approvals(_org(ent), status=status)


@router.post("/api/finops/approvals/{approval_id}/decision")
def finops_decide(approval_id: str, body: DecisionBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.decide_approval(
        _org(ent),
        approval_id=approval_id,
        decision=body.decision,
        actor=_actor(ent),
    )


@router.get("/api/finops/payouts")
def finops_payouts(ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.list_payouts(_org(ent))


@router.post("/api/finops/payouts")
def finops_create_payout(body: PayoutBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.create_payout(
        _org(ent),
        beneficiary=body.beneficiary,
        amount=body.amount,
        actor=_actor(ent),
        note=body.note,
        require_checker=body.require_checker,
    )


@router.get("/api/finops/gst")
def finops_gst(ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.gst_overview(_org(ent))


@router.post("/api/finops/gst/mismatches/{mismatch_id}/resolve")
def finops_gst_resolve(mismatch_id: str, body: GstResolveBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.resolve_gst_mismatch(_org(ent), mismatch_id=mismatch_id, actor=_actor(ent), note=body.note)


@router.post("/api/finops/gst/filing-packs")
def finops_gst_pack(body: GstPackBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.create_gst_filing_pack(_org(ent), period=body.period, actor=_actor(ent))


@router.get("/api/finops/lender")
def finops_lender_admin(ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.lender_admin(_org(ent))


@router.post("/api/finops/lender/consents")
def finops_lender_consent(body: LenderConsentBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.grant_lender_consent(
        _org(ent),
        lender_name=body.lender_name,
        scope=body.scope,
        actor=_actor(ent),
        days=body.days,
    )


@router.post("/api/finops/lender/packs")
def finops_lender_pack(body: LenderPackBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.request_lender_pack(_org(ent), consent_id=body.consent_id, actor=_actor(ent))


@router.get("/api/finops/lender/pack/{token}")
def finops_lender_portal(token: str) -> Dict[str, Any]:
    """Public read-only lender portal — consented pack only."""
    from app.services import finops

    return finops.lender_pack_by_token(token)


@router.post("/api/finops/kill-switch")
def finops_kill_switch(body: KillSwitchBody, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    role = str(ent.get("role") or "").lower()
    if role not in ("admin", "owner") and str(ent.get("platform_admin_role") or "") != "super":
        raise HTTPException(status_code=403, detail="Only organisation admin or owner may toggle the kill switch")
    return finops.set_kill_switch(_org(ent), enabled=body.enabled, actor=_actor(ent))


@router.get("/api/finops/audit")
def finops_audit(limit: int = 50, ent=Depends(_require_finops)) -> Dict[str, Any]:
    from app.services import finops

    return finops.audit_tail(_org(ent), limit=limit)
