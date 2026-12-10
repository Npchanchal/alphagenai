"""Delivery alerts. Preferences for any signed-in seat; immediate notes need `alerts`."""

from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException

from app.models.schemas import (
    NotifyCheckRequest,
    NotifyPreferencesRequest,
    NotifyProfileRequest,
    NotifyPushDelete,
    NotifyPushRequest,
    NotifySubscriptionRequest,
)
from app.services.entitlements import require_feature, require_session_or_key
from app.services.market_scope import require_in_scope

router = APIRouter()


def _value_error(exc: ValueError) -> HTTPException:
    return HTTPException(status_code=400, detail=str(exc))


@router.get("/api/notifications")
def notifications_snapshot(ent: Dict[str, Any] = Depends(require_session_or_key)) -> Dict[str, Any]:
    from app.services import notifications

    return notifications.snapshot(ent)


@router.put("/api/notifications/preferences")
def notifications_preferences(
    body: NotifyPreferencesRequest,
    ent: Dict[str, Any] = Depends(require_session_or_key),
) -> Dict[str, Any]:
    from app.services import notifications

    for stock in body.stocks:
        require_in_scope(ent, stock.company_id)
    try:
        return notifications.save_preferences(ent, body.model_dump())
    except ValueError as exc:
        raise _value_error(exc) from exc


@router.put("/api/notifications/profile")
def notifications_profile(
    body: NotifyProfileRequest,
    ent: Dict[str, Any] = Depends(require_feature("alerts")),
) -> Dict[str, Any]:
    from app.services import notifications

    try:
        return notifications.set_phone(ent, body.phone)
    except ValueError as exc:
        raise _value_error(exc) from exc


@router.post("/api/notifications/subscriptions")
def notifications_subscribe(
    body: NotifySubscriptionRequest,
    ent: Dict[str, Any] = Depends(require_feature("alerts")),
) -> Dict[str, Any]:
    from app.services import notifications

    payload = body.model_dump()
    if payload.get("item_kind") == "commitment" and payload.get("commitment_id"):
        from app.services.commitment_store import get_commitment

        row = get_commitment(str(payload["commitment_id"]))
        if not row:
            raise HTTPException(status_code=404, detail="Unknown commitment")
        require_in_scope(ent, str(row.get("company_id") or ""))
    try:
        return notifications.subscribe(ent, payload)
    except ValueError as exc:
        raise _value_error(exc) from exc


@router.delete("/api/notifications/subscriptions/{subscription_id}")
def notifications_unsubscribe(
    subscription_id: str,
    ent: Dict[str, Any] = Depends(require_feature("alerts")),
) -> Dict[str, Any]:
    from app.services import notifications

    if not notifications.delete_subscription(ent, subscription_id):
        raise HTTPException(status_code=404, detail="Subscription not found")
    return {"deleted": subscription_id}


@router.post("/api/notifications/push")
def notifications_push(
    body: NotifyPushRequest,
    ent: Dict[str, Any] = Depends(require_feature("alerts")),
) -> Dict[str, Any]:
    from app.services import notifications

    try:
        return notifications.add_push(ent, endpoint=body.endpoint, p256dh=body.p256dh, auth=body.auth)
    except ValueError as exc:
        raise _value_error(exc) from exc


@router.delete("/api/notifications/push")
def notifications_push_remove(
    body: NotifyPushDelete,
    ent: Dict[str, Any] = Depends(require_feature("alerts")),
) -> Dict[str, Any]:
    from app.services import notifications

    if not notifications.remove_push(ent, body.endpoint):
        raise HTTPException(status_code=404, detail="Browser not found")
    return {"deleted": True}


@router.post("/api/notifications/check")
def notifications_check(
    body: NotifyCheckRequest,
    ent: Dict[str, Any] = Depends(require_feature("alerts")),
) -> Dict[str, Any]:
    from app.services import notifications

    try:
        deliveries = notifications.send_check(ent, body.channels)
    except ValueError as exc:
        raise _value_error(exc) from exc
    return {"deliveries": deliveries, "record_changed": False}
