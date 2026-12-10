"""Event-driven delivery alerts: email, SMS, browser push, and phone digests.

A domain write calls :func:`emit`. Matching subscriptions become outbox rows.
A signed-in seat can also register an email, a mobile number, and an iOS or
Android token, and mark companies for a daily or weekly note. Those notes are
queued by :func:`queue_due_digests`. Mail, SMS, and push run in
:func:`dispatch`, never inside the store lock and never inside the writer that
published a GCI. The screener rail stays ``repository.list_alerts``. Analyst
monitors stay the skill-memo path.

See ``docs/prd/PRD_ALERTS.md``.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

log = logging.getLogger("intellens.notify")

KINDS = ("filing.stored", "gci.published", "guidance.accepted", "commitment.updated")
CHANNELS = ("email", "sms", "push")
SCOPES = ("company", "watchlist", "coverage", "item")
ITEM_KINDS = ("gci", "guidance", "commitment")
MAX_SUBS_PER_ORG = 50
MAX_PUSH_PER_SUBSCRIBER = 10
MAX_SCHEDULES = 40
HOURLY_CAP = 30
COALESCE_MINUTES = 15
MAX_ATTEMPTS = 3
CADENCES = ("daily", "weekly")
PHONE_PLATFORMS = ("ios", "android")

DISCLAIMER = "This is a change in the delivery record. It is not investment advice."
CHECK_FACT = "This is a delivery check for your CiteAlpha seat. No company record changed."

_REASON = {
    "methodology": "a methodology change",
    "data_correction": "a data correction",
    "new_filing": "a new filing",
    "flag_change": "an audit-flag change",
    "display_fix": "a display correction",
}
_KIND_TITLE = {
    "filing.stored": "New filing",
    "gci.published": "Published GCI",
    "guidance.accepted": "Guidance accepted",
    "commitment.updated": "Commitment updated",
    "delivery.check": "Delivery check",
    "digest.daily": "Daily delivery record",
    "digest.weekly": "Weekly delivery record",
}

_LOCK = threading.Lock()
_CACHE: Dict[str, Any] = {"path": None, "mtime": None, "data": None}
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE = re.compile(r"^\+[1-9]\d{7,14}$")

Mailer = Callable[..., Dict[str, Any]]
SmsSender = Callable[..., Dict[str, Any]]
PushSender = Callable[..., Dict[str, Any]]


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _stamp(moment: Optional[datetime] = None) -> str:
    return (moment or _now()).strftime("%Y-%m-%dT%H:%M:%SZ")


def _path() -> Path:
    env = os.environ.get("INTELLENS_DATA_DIR", "").strip()
    base = Path(env) if env else Path(__file__).resolve().parents[1] / "data"
    return base / "notifications.json"


def _empty() -> Dict[str, Any]:
    return {"subscriptions": [], "profiles": {}, "push": [], "events": [], "outbox": [], "schedules": []}


def _load() -> Dict[str, Any]:
    path = _path()
    key = str(path)
    mtime = path.stat().st_mtime if path.exists() else None
    if _CACHE["path"] == key and _CACHE["mtime"] == mtime and _CACHE["data"] is not None:
        return _CACHE["data"]
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else _empty()
    for name, default in _empty().items():
        data.setdefault(name, default if not isinstance(default, dict) else {})
    _CACHE.update(path=key, mtime=mtime, data=data)
    return data


def _save(data: Dict[str, Any]) -> None:
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
    _CACHE.update(path=str(path), mtime=path.stat().st_mtime, data=data)


def _trim(data: Dict[str, Any]) -> None:
    data["events"] = data["events"][-4000:]
    queued = [r for r in data["outbox"] if r.get("status") in ("queued", "sending")]
    done = [r for r in data["outbox"] if r.get("status") not in ("queued", "sending")]
    data["outbox"] = done[-1500:] + queued


def subscriber_of(ent: Dict[str, Any]) -> str:
    uid = ent.get("user_id")
    if uid:
        return str(uid)
    return "api:" + str(ent.get("org_id") or "org")


def _has_subscribers() -> bool:
    """True when an immediate subscription or a daily/weekly schedule exists."""
    with _LOCK:
        data = _load()
        return bool(data.get("subscriptions") or data.get("schedules"))


def _company_label(company_id: str) -> tuple:
    try:
        from app.data.seed import get_data

        for row in get_data().get("companies") or []:
            if row.get("id") == company_id:
                name = str(row.get("name") or company_id)
                ticker = str(row.get("ticker") or company_id)
                return name, ticker
    except Exception:  # noqa: BLE001 — a missing label must not block the note
        log.warning("notify_label_failed company=%s", company_id)
    return company_id, company_id.upper()


def _metric_phrase(metric: str) -> str:
    try:
        from app.services.guidance_profile import metric_phrase

        return metric_phrase(metric or "")
    except Exception:  # noqa: BLE001
        return (metric or "guidance").replace("_", " ")


def _gci_text(value: Any) -> Optional[str]:
    if value is None:
        return None
    try:
        return f"{float(value):.1f}"
    except (TypeError, ValueError):
        return None


def _names(event: Dict[str, Any]) -> tuple:
    if event.get("company_name"):
        return str(event["company_name"]), str(event.get("ticker") or "")
    company_id = str(event.get("company_id") or "")
    if not company_id:
        return "CiteAlpha", ""
    return _company_label(company_id)


def _fact(event: Dict[str, Any]) -> str:
    kind = event.get("kind")
    if kind == "delivery.check":
        return CHECK_FACT
    name, ticker = _names(event)
    if kind == "filing.stored":
        title = str(event.get("title") or "Filing")
        dated = str(event.get("date") or "")
        lead = f"{name} ({ticker}): {title}" + (f", dated {dated}." if dated else ".")
        if event.get("review_status") == "pending":
            return f"A filing for {name} ({ticker}) was stored and is awaiting review: {title}" + (
                f", dated {dated}." if dated else "."
            )
        return "New filing for " + lead
    if kind == "gci.published":
        level = _gci_text(event.get("gci"))
        as_of = str(event.get("as_of") or "")
        reason = _REASON.get(str(event.get("reason") or ""), "an update to the record")
        tier = str(event.get("tier") or "").strip()
        tier_bit = f" ({tier})" if tier else ""
        if level is None:
            return f"The published GCI for {name} ({ticker}) was withdrawn as of {as_of}, after {reason}."
        return (
            f"The published GCI for {name} ({ticker}) is {level} as of {as_of}{tier_bit}, after {reason}."
        )
    if kind == "guidance.accepted":
        phrase = str(event.get("metric_phrase") or _metric_phrase(str(event.get("metric") or "")))
        period = str(event.get("period") or "")
        return (
            f"A reviewer accepted the {period} {phrase} row for {name} ({ticker}) onto the delivery record."
        )
    if kind == "commitment.updated":
        state = str(event.get("state") or "updated")
        subject = str(event.get("subject") or "a commitment")[:120]
        return f"A commitment for {name} ({ticker}) was {state}: {subject}."
    return f"A delivery record changed for {name} ({ticker})."


def _link(event: Dict[str, Any]) -> str:
    from app.services.mailer import public_base_url

    company_id = str(event.get("company_id") or "")
    if company_id:
        return f"{public_base_url()}/companies/{company_id}"
    return public_base_url() + "/account#delivery"


def render(event: Dict[str, Any], facts: Optional[List[str]] = None) -> Dict[str, str]:
    """Subject, email/SMS body, and the short browser text. No advice, no metric ids."""
    lines = facts or [_fact(event)]
    kind = str(event.get("kind") or "")
    name, ticker = _names(event)
    title = _KIND_TITLE.get(kind, "Delivery record")
    if kind == "filing.stored" and len(lines) > 1:
        subject = f"CiteAlpha: {len(lines)} new filings for {ticker or name}"
    elif ticker:
        subject = f"CiteAlpha: {ticker} — {title}"
    else:
        subject = f"CiteAlpha: {title}"
    url = _link(event)
    as_of = str(event.get("as_of") or event.get("date") or _now().date().isoformat())
    body = "\n".join(lines) + f"\n\nData as of {as_of}.\nOpen the record: {url}\n\n{DISCLAIMER}"
    if kind.startswith("digest."):
        sms_line = " ".join(lines)
        push_body = (" ".join(lines) + " " + DISCLAIMER)[:180]
    else:
        sms_line = lines[0] if len(lines) == 1 else f"{len(lines)} new filings for {ticker or name}."
        push_body = lines[0] if len(lines) == 1 else f"{len(lines)} new filings. " + lines[-1]
    sms = f"CiteAlpha: {sms_line} {DISCLAIMER}"[:320]
    return {
        "subject": subject[:140],
        "body": body,
        "sms": sms[:320],
        "push_title": (f"{ticker}: {title}" if ticker else title)[:80],
        "push_body": push_body[:180],
        "url": url,
    }


def _event_id(event: Dict[str, Any]) -> str:
    raw = "|".join(
        [
            str(event.get("kind") or ""),
            str(event.get("item_ref") or ""),
            str(event.get("source_id") or ""),
        ]
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def _grants(sub: Dict[str, Any]) -> List[str]:
    return list(sub.get("grants") or [])


def _in_scope(sub: Dict[str, Any], company_id: Optional[str]) -> bool:
    if not company_id:
        return False
    from app.services.market_scope import ALL, company_in_scope

    grants = _grants(sub)
    if ALL in grants:
        return True
    return company_in_scope(grants, company_id)


def _matches(sub: Dict[str, Any], event: Dict[str, Any]) -> bool:
    kinds = sub.get("events") or ["*"]
    kind = event.get("kind")
    if "*" not in kinds and kind not in kinds:
        return False
    company_id = event.get("company_id")
    if company_id and not _in_scope(sub, str(company_id)):
        return False
    scope = sub.get("scope")
    if scope == "company":
        return sub.get("company_id") == company_id
    if scope == "item":
        return sub.get("item_ref") == event.get("item_ref")
    if scope == "watchlist":
        from app.services.session_auth import user_watchlist

        return str(company_id or "") in set(user_watchlist(sub.get("user_id")))
    if scope == "coverage":
        return bool(company_id)
    return False


def _profile(data: Dict[str, Any], subscriber_id: str) -> Dict[str, Any]:
    profiles = data.setdefault("profiles", {})
    return profiles.setdefault(subscriber_id, {})


def _address(data: Dict[str, Any], sub: Dict[str, Any], channel: str) -> Optional[str]:
    profile = _profile(data, sub["subscriber_id"])
    if channel == "email":
        return sub.get("email") or profile.get("email")
    if channel == "sms":
        return profile.get("phone")
    return None


def _push_rows(data: Dict[str, Any], subscriber_id: str) -> List[Dict[str, Any]]:
    return [p for p in data.get("push") or [] if p.get("subscriber_id") == subscriber_id]


def _hourly_count(data: Dict[str, Any], subscriber_id: str, channel: str, now: datetime) -> int:
    cutoff = _stamp(now - timedelta(hours=1))
    n = 0
    for row in data["outbox"]:
        if row.get("subscriber_id") != subscriber_id or row.get("channel") != channel:
            continue
        if row.get("status") not in ("sent", "stubbed", "sending", "queued"):
            continue
        if str(row.get("sent_at") or row.get("created_at") or "") >= cutoff:
            n += 1
    return n


def _coalesce_target(data: Dict[str, Any], sub: Dict[str, Any], event: Dict[str, Any], channel: str, now: datetime) -> Optional[Dict[str, Any]]:
    if event.get("kind") != "filing.stored":
        return None
    cutoff = _stamp(now - timedelta(minutes=COALESCE_MINUTES))
    for row in reversed(data["outbox"]):
        if row.get("status") != "queued":
            continue
        if row.get("subscription_id") != sub["subscription_id"] or row.get("channel") != channel:
            continue
        if row.get("kind") != "filing.stored" or row.get("company_id") != event.get("company_id"):
            continue
        if str(row.get("created_at") or "") >= cutoff:
            return row
    return None


def _public_sub(sub: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "subscription_id": sub["subscription_id"],
        "scope": sub["scope"],
        "company_id": sub.get("company_id"),
        "item_ref": sub.get("item_ref"),
        "events": sub.get("events") or ["*"],
        "channels": sub.get("channels") or [],
        "email": sub.get("email"),
        "created_at": sub.get("created_at"),
    }


def _public_delivery(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "kind": row.get("kind"),
        "channel": row.get("channel"),
        "company_id": row.get("company_id"),
        "subject": row.get("subject"),
        "body": row.get("body"),
        "status": row.get("status"),
        "detail": row.get("detail"),
        "created_at": row.get("created_at"),
        "sent_at": row.get("sent_at"),
    }


def _known_company(company_id: str) -> bool:
    from app.services.market_scope import listing_of

    if listing_of(company_id):
        return True
    from app.data.seed import get_data

    return any(c.get("id") == company_id for c in get_data().get("companies") or [])


def validate_phone(phone: Optional[str]) -> Optional[str]:
    if phone is None or phone == "":
        return None
    text = str(phone).strip().replace(" ", "")
    if not _PHONE.match(text):
        raise ValueError("Enter the phone number with its country code, starting with +")
    return text


def validate_email(email: Optional[str]) -> Optional[str]:
    if not email:
        return None
    text = str(email).strip()
    if not _EMAIL.match(text) or any(c in text for c in "\r\n"):
        raise ValueError("Email address is not usable")
    return text


def _item_ref(body: Dict[str, Any]) -> str:
    kind = body.get("item_kind")
    company_id = str(body.get("company_id") or "")
    if kind == "gci":
        return f"gci:{company_id}"
    if kind == "guidance":
        period = str(body.get("period") or "").strip()
        metric = str(body.get("metric") or "").strip()
        if not period or not metric:
            raise ValueError("A guidance item needs a period and a metric")
        return f"guidance:{company_id}:{period}:{metric}"
    if kind == "commitment":
        cid = str(body.get("commitment_id") or "").strip()
        if not cid:
            raise ValueError("A commitment item needs its id")
        return f"commitment:{cid}"
    raise ValueError("Item kind must be gci, guidance, or commitment")


def subscribe(ent: Dict[str, Any], body: Dict[str, Any]) -> Dict[str, Any]:
    scope = str(body.get("scope") or "")
    if scope not in SCOPES:
        raise ValueError(f"Scope must be one of {', '.join(SCOPES)}")
    channels = [c for c in dict.fromkeys(body.get("channels") or [])]
    if not channels or any(c not in CHANNELS for c in channels):
        raise ValueError("Choose email, SMS, or a browser alert")
    events = list(body.get("events") or ["*"])
    if any(e != "*" and e not in KINDS for e in events):
        raise ValueError("Unknown event kind")
    subscriber = subscriber_of(ent)
    if scope == "watchlist" and subscriber.startswith("api:"):
        raise ValueError("Watchlist alerts follow a signed-in seat")
    company_id = str(body.get("company_id") or "").strip() or None
    item_ref = None
    if scope == "company":
        if not company_id or not _known_company(company_id):
            raise ValueError("Unknown company")
    if scope == "item":
        if body.get("item_kind") == "commitment":
            from app.services.commitment_store import get_commitment

            row = get_commitment(str(body.get("commitment_id") or ""))
            if not row:
                raise ValueError("Unknown commitment")
            company_id = str(row.get("company_id") or "") or company_id
            body = {**body, "company_id": company_id}
        elif not company_id or not _known_company(company_id):
            raise ValueError("Unknown company")
        item_ref = _item_ref(body)
    email = validate_email(body.get("email"))
    if "email" in channels:
        account = validate_email(ent.get("email"))
        if account:
            email = account
        elif not email:
            raise ValueError("Email needs an address on the seat or on this subscription")
    phone = validate_phone(body.get("phone"))
    from app.services.market_scope import grants_of

    grants = grants_of(ent)
    with _LOCK:
        data = _load()
        org_id = str(ent.get("org_id") or "")
        mine = [s for s in data["subscriptions"] if s.get("org_id") == org_id]
        if len(mine) >= MAX_SUBS_PER_ORG:
            raise ValueError(f"Subscription limit reached ({MAX_SUBS_PER_ORG} per organisation)")
        profile = _profile(data, subscriber)
        if email:
            profile["email"] = email
        if phone:
            profile["phone"] = phone
        sub = {
            "subscription_id": "sub_" + uuid.uuid4().hex[:12],
            "org_id": org_id,
            "subscriber_id": subscriber,
            "user_id": ent.get("user_id"),
            "scope": scope,
            "company_id": company_id if scope in ("company", "item") else None,
            "item_ref": item_ref,
            "events": events,
            "channels": channels,
            "email": email,
            "grants": grants,
            "created_at": _stamp(),
        }
        data["subscriptions"].append(sub)
        _save(data)
        return _public_sub(sub)


def delete_subscription(ent: Dict[str, Any], subscription_id: str) -> bool:
    subscriber = subscriber_of(ent)
    with _LOCK:
        data = _load()
        keep = [
            s
            for s in data["subscriptions"]
            if not (s.get("subscriber_id") == subscriber and s.get("subscription_id") == subscription_id)
        ]
        if len(keep) == len(data["subscriptions"]):
            return False
        data["subscriptions"] = keep
        _save(data)
        return True


def set_phone(ent: Dict[str, Any], phone: Optional[str]) -> Dict[str, Any]:
    cleaned = validate_phone(phone)
    with _LOCK:
        data = _load()
        profile = _profile(data, subscriber_of(ent))
        profile["phone"] = cleaned
        if ent.get("email"):
            profile.setdefault("email", validate_email(ent.get("email")))
        _save(data)
        return {"phone": cleaned}


def add_push(ent: Dict[str, Any], *, endpoint: str, p256dh: str, auth: str) -> Dict[str, Any]:
    if not str(endpoint or "").startswith("https://") or not p256dh or not auth:
        raise ValueError("Browser alert subscription is incomplete")
    subscriber = subscriber_of(ent)
    with _LOCK:
        data = _load()
        rows = data.setdefault("push", [])
        for row in rows:
            if row.get("subscriber_id") == subscriber and row.get("endpoint") == endpoint:
                row["p256dh"] = p256dh
                row["auth"] = auth
                _save(data)
                return {"endpoint_id": row["endpoint_id"], "updated": True}
        mine = [r for r in rows if r.get("subscriber_id") == subscriber]
        if len(mine) >= MAX_PUSH_PER_SUBSCRIBER:
            raise ValueError(f"Browser alert limit reached ({MAX_PUSH_PER_SUBSCRIBER})")
        row = {
            "endpoint_id": "push_" + uuid.uuid4().hex[:12],
            "subscriber_id": subscriber,
            "org_id": str(ent.get("org_id") or ""),
            "endpoint": endpoint,
            "p256dh": p256dh,
            "auth": auth,
            "created_at": _stamp(),
        }
        rows.append(row)
        _save(data)
        return {"endpoint_id": row["endpoint_id"], "updated": False}


def remove_push(ent: Dict[str, Any], endpoint: str) -> bool:
    subscriber = subscriber_of(ent)
    with _LOCK:
        data = _load()
        keep = [
            r
            for r in data.get("push") or []
            if not (r.get("subscriber_id") == subscriber and r.get("endpoint") == endpoint)
        ]
        if len(keep) == len(data.get("push") or []):
            return False
        data["push"] = keep
        _save(data)
        return True


def snapshot(ent: Dict[str, Any], *, limit: int = 30) -> Dict[str, Any]:
    from app.services.web_push import configured, public_key

    subscriber = subscriber_of(ent)
    with _LOCK:
        data = _load()
        profile = _profile(data, subscriber)
        subs = [_public_sub(s) for s in data["subscriptions"] if s.get("subscriber_id") == subscriber]
        deliveries = [
            _public_delivery(r)
            for r in reversed(data["outbox"])
            if r.get("subscriber_id") == subscriber
        ][:limit]
        browsers = sum(1 for p in data.get("push") or [] if p.get("subscriber_id") == subscriber)
        ios = _device_row(profile, "ios")
        android = _device_row(profile, "android")
        schedules = [
            {
                "company_id": row.get("company_id"),
                "cadence": row.get("cadence"),
                "last_sent_at": row.get("last_sent_at"),
            }
            for row in data.get("schedules") or []
            if row.get("subscriber_id") == subscriber
        ]
    return {
        "phone": profile.get("phone"),
        "email": profile.get("email") or ent.get("email"),
        "push_configured": configured(),
        "vapid_public_key": public_key(),
        "browsers": browsers,
        "ios_registered": ios is not None,
        "android_registered": android is not None,
        "ios_tail": (ios or {}).get("token", "")[-4:] or None,
        "android_tail": (android or {}).get("token", "")[-4:] or None,
        "schedules": schedules,
        "subscriptions": subs,
        "deliveries": deliveries,
        "kinds": list(KINDS),
        "disclaimer": DISCLAIMER,
        "hourly_cap": HOURLY_CAP,
    }


def _new_row(
    *,
    event: Dict[str, Any],
    sub: Dict[str, Any],
    channel: str,
    text: Dict[str, str],
    address: Optional[str],
    push_id: Optional[str],
    now: datetime,
    status: str,
    detail: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "id": "dlv_" + uuid.uuid4().hex[:12],
        "event_id": event.get("event_id"),
        "event_ids": [event.get("event_id")],
        "subscription_id": sub.get("subscription_id"),
        "org_id": sub.get("org_id"),
        "subscriber_id": sub.get("subscriber_id"),
        "channel": channel,
        "to": (address or "")[-4:] if channel in ("sms", "ios", "android") and address else address,
        "kind": event.get("kind"),
        "company_id": event.get("company_id"),
        "subject": text["subject"],
        "body": text["body"] if channel == "email" else text["sms"] if channel == "sms" else text["push_body"],
        "push_title": text["push_title"],
        "url": text["url"],
        "facts": [_fact(event)],
        "push_id": push_id,
        "status": status,
        "detail": detail,
        "attempts": 0,
        "created_at": _stamp(now),
        "sent_at": None,
    }


def _enqueue_locked(data: Dict[str, Any], event: Dict[str, Any], subs: Iterable[Dict[str, Any]], now: datetime) -> List[str]:
    event_id = _event_id(event)
    if any(e.get("event_id") == event_id for e in data["events"]):
        return []
    event = {**event, "event_id": event_id}
    data["events"].append(
        {
            "event_id": event_id,
            "kind": event.get("kind"),
            "company_id": event.get("company_id"),
            "item_ref": event.get("item_ref"),
            "summary": str(event.get("summary") or _fact(event))[:400],
            "at": _stamp(now),
        }
    )
    ids: List[str] = []
    text = render(event)
    check = event.get("kind") == "delivery.check"
    for sub in subs:
        if check:
            if sub.get("subscription_id") != "check":
                continue
        elif not _matches(sub, event):
            continue
        for channel in sub.get("channels") or []:
            merged = _coalesce_target(data, sub, event, channel, now)
            if merged is not None:
                facts = list(merged.get("facts") or [])
                facts.append(_fact(event))
                fresh = render(event, facts)
                merged["facts"] = facts
                merged["subject"] = fresh["subject"]
                merged["body"] = fresh["body"] if channel == "email" else fresh["sms"] if channel == "sms" else fresh["push_body"]
                merged["push_title"] = fresh["push_title"]
                merged.setdefault("event_ids", []).append(event_id)
                ids.append(merged["id"])
                continue
            over = event.get("kind") != "delivery.check" and _hourly_count(data, sub["subscriber_id"], channel, now) >= HOURLY_CAP
            if channel == "push":
                browsers = _push_rows(data, sub["subscriber_id"])
                if not browsers:
                    row = _new_row(
                        event=event, sub=sub, channel=channel, text=text, address=None, push_id=None,
                        now=now, status="skipped", detail="no_browser",
                    )
                    data["outbox"].append(row)
                    ids.append(row["id"])
                    continue
                for browser in browsers:
                    row = _new_row(
                        event=event, sub=sub, channel=channel, text=text, address=None,
                        push_id=browser["endpoint_id"], now=now,
                        status="inbox" if over else "queued",
                        detail="hourly_cap" if over else None,
                    )
                    data["outbox"].append(row)
                    ids.append(row["id"])
                continue
            address = _address(data, sub, channel)
            if not address:
                row = _new_row(
                    event=event, sub=sub, channel=channel, text=text, address=None, push_id=None,
                    now=now, status="skipped", detail="no_address",
                )
            elif over:
                row = _new_row(
                    event=event, sub=sub, channel=channel, text=text, address=address, push_id=None,
                    now=now, status="inbox", detail="hourly_cap",
                )
            else:
                row = _new_row(
                    event=event, sub=sub, channel=channel, text=text, address=address, push_id=None,
                    now=now, status="queued",
                )
            data["outbox"].append(row)
            ids.append(row["id"])
    _trim(data)
    return ids


def emit(event: Dict[str, Any]) -> List[str]:
    """Match and enqueue. No network. Returns new or coalesced delivery ids."""
    if not event.get("kind"):
        return []
    if not _has_subscribers():
        return []
    event = _stamp_labels(event)
    now = _now()
    with _LOCK:
        data = _load()
        subs = list(data.get("subscriptions") or [])
        if not subs and not data.get("schedules"):
            return []
        before = len(data["events"])
        ids = _enqueue_locked(data, event, subs, now)
        if len(data["events"]) != before:
            _save(data)
        return ids


def _schedule(ids: List[str]) -> None:
    flag = os.environ.get("INTELLENS_NOTIFY_ASYNC", "1").strip().lower()
    if flag in ("0", "false", "no", "off") or not ids:
        return

    def _run() -> None:
        try:
            dispatch(only=ids)
        except Exception:  # noqa: BLE001 — the job retries anything left queued
            log.warning("notify_dispatch_failed", exc_info=True)

    threading.Thread(target=_run, name="notify-dispatch", daemon=True).start()


def emit_async(event: Dict[str, Any]) -> List[str]:
    ids = emit(event)
    queued = []
    if ids:
        with _LOCK:
            data = _load()
            queued = [r["id"] for r in data["outbox"] if r["id"] in ids and r.get("status") == "queued"]
    _schedule(queued)
    return ids


def _stamp_labels(event: Dict[str, Any]) -> Dict[str, Any]:
    """Resolve display names before the notification lock, so a writer that already holds the store lock cannot deadlock."""
    out = dict(event)
    company_id = str(out.get("company_id") or "")
    if company_id and not out.get("company_name"):
        name, ticker = _company_label(company_id)
        out["company_name"] = name
        out["ticker"] = ticker
    if out.get("metric") and not out.get("metric_phrase"):
        out["metric_phrase"] = _metric_phrase(str(out["metric"]))
    return out


def _safe_note(event: Dict[str, Any]) -> None:
    try:
        emit_async(event)
    except Exception:  # noqa: BLE001 — a note must not fail the write that caused it
        log.warning("notify_emit_failed kind=%s", event.get("kind"), exc_info=True)


def note_ledger(row: Any) -> None:
    reason = getattr(row, "reason", None) or (row.get("reason") if isinstance(row, dict) else None)
    if reason == "snapshot":
        return
    company_id = getattr(row, "company_id", None) or row.get("company_id")
    as_of = getattr(row, "as_of", None) or row.get("as_of")
    algorithm = getattr(row, "algorithm_id", None) or row.get("algorithm_id")
    version = getattr(row, "dataset_version", None) or row.get("dataset_version")
    gci = getattr(row, "gci", None) if not isinstance(row, dict) else row.get("gci")
    tier = getattr(row, "confidence_tier", None) if not isinstance(row, dict) else row.get("confidence_tier")
    _safe_note(
        {
            "kind": "gci.published",
            "company_id": company_id,
            "item_ref": f"gci:{company_id}",
            "source_id": "|".join(str(x or "") for x in (company_id, as_of, algorithm, version)),
            "as_of": as_of,
            "gci": gci,
            "tier": tier,
            "reason": reason,
        }
    )


def note_filing(doc: Dict[str, Any]) -> None:
    doc_id = str(doc.get("doc_id") or "")
    company_id = doc.get("company_id")
    _safe_note(
        {
            "kind": "filing.stored",
            "company_id": company_id,
            "item_ref": f"filing:{doc_id}",
            "source_id": doc_id,
            "title": str(doc.get("title") or "Filing")[:180],
            "doc_type": doc.get("doc_type"),
            "date": doc.get("date"),
            "as_of": doc.get("date"),
            "review_status": doc.get("review_status"),
        }
    )


def note_guidance(*, company_id: str, period: str, metric: str, source_id: str) -> None:
    _safe_note(
        {
            "kind": "guidance.accepted",
            "company_id": company_id,
            "item_ref": f"guidance:{company_id}:{period}:{metric}",
            "source_id": source_id,
            "period": period,
            "metric": metric,
        }
    )


def note_commitment(row: Dict[str, Any]) -> None:
    cid = str(row.get("id") or "")
    state = str(row.get("review_status") or row.get("state") or "updated")
    when = str(row.get("reviewed_at") or row.get("updated_at") or "")
    _safe_note(
        {
            "kind": "commitment.updated",
            "company_id": row.get("company_id"),
            "item_ref": f"commitment:{cid}",
            "source_id": f"{cid}|{state}|{when}",
            "state": state,
            "subject": row.get("subject") or row.get("type") or "commitment",
            "as_of": (when or "")[:10] or None,
        }
    )


def _device_row(profile: Dict[str, Any], platform: str) -> Optional[Dict[str, Any]]:
    for row in profile.get("devices") or []:
        if row.get("platform") == platform and row.get("token"):
            return row
    return None


def _device_token(value: Optional[str]) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    if len(text) < 8 or any(ch.isspace() for ch in text):
        raise ValueError("Paste the token from the CiteAlpha app on that phone, with no spaces")
    return text[:4096]


def _apply_device(devices: List[Dict[str, Any]], platform: str, token: str) -> List[Dict[str, Any]]:
    kept = [row for row in devices if row.get("platform") != platform]
    if token:
        kept.append({"platform": platform, "token": token})
    return kept


def save_preferences(ent: Dict[str, Any], body: Dict[str, Any]) -> Dict[str, Any]:
    """Replace this seat's contacts and the companies it wants on a daily or weekly note."""
    email = validate_email(body.get("email")) if body.get("email") else None
    if email is None:
        email = validate_email(ent.get("email"))
    phone = validate_phone(body.get("phone")) if "phone" in body else None
    stocks = list(body.get("stocks") or [])
    if len(stocks) > MAX_SCHEDULES:
        raise ValueError(f"Choose at most {MAX_SCHEDULES} companies")
    picked: Dict[str, str] = {}
    for row in stocks:
        company_id = str((row or {}).get("company_id") or "").strip()
        cadence = str((row or {}).get("cadence") or "")
        if cadence not in CADENCES:
            raise ValueError("Each company is daily or weekly")
        if not company_id or not _known_company(company_id):
            raise ValueError("Unknown company")
        picked[company_id] = cadence
    cleaned = list(picked.items())
    ios = _device_token(body.get("ios_token")) if "ios_token" in body and body.get("ios_token") is not None else None
    android = (
        _device_token(body.get("android_token"))
        if "android_token" in body and body.get("android_token") is not None
        else None
    )
    from app.services.market_scope import grants_of

    grants = grants_of(ent)
    subscriber = subscriber_of(ent)
    with _LOCK:
        data = _load()
        profile = dict(_profile(data, subscriber))
        if body.get("email"):
            profile["email"] = email
        elif email and not profile.get("email"):
            profile["email"] = email
        if "phone" in body:
            profile["phone"] = phone
        devices = [row for row in (profile.get("devices") or []) if row.get("platform") in PHONE_PLATFORMS]
        if ios is not None:
            devices = _apply_device(devices, "ios", ios)
        if android is not None:
            devices = _apply_device(devices, "android", android)
        profile["devices"] = devices
        if cleaned and not profile.get("email") and not profile.get("phone") and not devices:
            raise ValueError("Add an email, a mobile number, or a phone for alerts.")
        previous = {
            (row.get("company_id"), row.get("cadence")): row.get("last_sent_at")
            for row in data.get("schedules") or []
            if row.get("subscriber_id") == subscriber
        }
        others = [row for row in data.get("schedules") or [] if row.get("subscriber_id") != subscriber]
        mine = [
            {
                "subscriber_id": subscriber,
                "org_id": str(ent.get("org_id") or ""),
                "company_id": company_id,
                "cadence": cadence,
                "grants": grants,
                "last_sent_at": previous.get((company_id, cadence)),
            }
            for company_id, cadence in cleaned
        ]
        data["profiles"][subscriber] = profile
        data["schedules"] = others + mine
        _save(data)
    return snapshot(ent)


def _due(cadence: str, last_sent: Optional[str], now: datetime) -> bool:
    if cadence not in CADENCES:
        return False
    if not last_sent:
        return True
    try:
        sent = datetime.strptime(str(last_sent)[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return True
    if cadence == "daily":
        return sent.date() < now.astimezone(timezone.utc).date()
    return now.astimezone(timezone.utc) - sent >= timedelta(days=7)


def _digest_channels(profile: Dict[str, Any]) -> List[tuple]:
    channels: List[tuple] = []
    if profile.get("email"):
        channels.append(("email", profile["email"]))
    if profile.get("phone"):
        channels.append(("sms", profile["phone"]))
    for platform in PHONE_PLATFORMS:
        row = _device_row(profile, platform)
        if row:
            channels.append((platform, row["token"]))
    return channels


def _digest_lines(company_ids: List[str], events: List[Dict[str, Any]], since_label: str) -> List[str]:
    by_company: Dict[str, List[str]] = {}
    for event in events:
        kind = str(event.get("kind") or "")
        if kind == "delivery.check" or kind.startswith("digest."):
            continue
        summary = str(event.get("summary") or "").strip()
        if summary:
            by_company.setdefault(str(event.get("company_id") or ""), []).append(summary)
    lines: List[str] = []
    del since_label
    for company_id in company_ids:
        held = by_company.get(company_id) or []
        if not held:
            continue
        lines.extend(held[:8])
    return lines


def queue_due_digests(*, now: Optional[datetime] = None) -> List[str]:
    """Queue one note per seat and cadence. A second run in the same window queues nothing."""
    now = now or _now()
    with _LOCK:
        data = _load()
        groups: Dict[tuple, List[Dict[str, Any]]] = {}
        for row in data.get("schedules") or []:
            if not _due(str(row.get("cadence") or ""), row.get("last_sent_at"), now):
                continue
            key = (row.get("subscriber_id"), row.get("cadence"))
            groups.setdefault(key, []).append(row)
        ids: List[str] = []
        advanced = False
        for (subscriber, cadence), rows in groups.items():
            visible = [
                row
                for row in rows
                if row.get("company_id") and _in_scope({"grants": row.get("grants") or []}, str(row.get("company_id")))
            ]
            if not visible or not subscriber:
                continue
            profile = _profile(data, str(subscriber))
            channels = _digest_channels(profile)
            if not channels:
                continue
            company_ids = [str(row["company_id"]) for row in visible]
            window_days = 7 if cadence == "weekly" else 1
            cutoff = now - timedelta(days=window_days)
            cutoff_s = _stamp(cutoff)
            events = [
                event
                for event in data.get("events") or []
                if event.get("company_id") in company_ids and str(event.get("at") or "") >= cutoff_s
            ]
            lines = _digest_lines(company_ids, events, cutoff.date().isoformat())
            sent_at = _stamp(now)
            for row in visible:
                row["last_sent_at"] = sent_at
            advanced = True
            if not lines:
                continue
            event = {
                "kind": f"digest.{cadence}",
                "company_id": None,
                "company_name": "CiteAlpha",
                "ticker": "",
                "as_of": now.date().isoformat(),
                "event_id": "digest-" + uuid.uuid4().hex[:12],
            }
            text = render(event, lines)
            sub = {
                "subscription_id": f"digest:{cadence}",
                "org_id": visible[0].get("org_id") or "",
                "subscriber_id": subscriber,
            }
            for channel, address in channels:
                out = _new_row(
                    event=event,
                    sub=sub,
                    channel=channel,
                    text=text,
                    address=address,
                    push_id=None,
                    now=now,
                    status="queued",
                )
                data["outbox"].append(out)
                ids.append(out["id"])
        if advanced:
            _trim(data)
            _save(data)
        return ids


def send_check(ent: Dict[str, Any], channels: List[str]) -> List[Dict[str, Any]]:
    chosen = [c for c in dict.fromkeys(channels or [])]
    if not chosen or any(c not in CHANNELS for c in chosen):
        raise ValueError("Choose email, SMS, or a browser alert")
    subscriber = subscriber_of(ent)
    event = {
        "kind": "delivery.check",
        "company_id": None,
        "item_ref": f"check:{subscriber}",
        "source_id": uuid.uuid4().hex,
    }
    now = _now()
    sub = {
        "subscription_id": "check",
        "org_id": str(ent.get("org_id") or ""),
        "subscriber_id": subscriber,
        "channels": chosen,
    }
    with _LOCK:
        data = _load()
        if ent.get("email"):
            _profile(data, subscriber)["email"] = validate_email(ent.get("email"))
        ids = _enqueue_locked(data, event, [sub], now)
        _save(data)
    dispatch(only=ids)
    with _LOCK:
        data = _load()
        return [_public_delivery(r) for r in data["outbox"] if r["id"] in ids]


def _apply_result(row: Dict[str, Any], result: Dict[str, Any], now: datetime) -> None:
    status = str(result.get("status") or "error")
    if status in ("sent", "stubbed"):
        row["status"] = status
        row["sent_at"] = _stamp(now)
        row["detail"] = None
        return
    row["attempts"] = int(row.get("attempts") or 0) + 1
    row["status"] = "error"
    row["detail"] = str(result.get("detail") or "error")[:120]
    if result.get("drop"):
        row["detail"] = "subscription_gone"


def dispatch(
    *,
    only: Optional[List[str]] = None,
    mail: Optional[Mailer] = None,
    sms: Optional[SmsSender] = None,
    push: Optional[PushSender] = None,
    device: Optional[PushSender] = None,
    retry: bool = False,
) -> Dict[str, Any]:
    """Send queued rows. Pass ``retry=True`` to try rows that already failed."""
    from app.services import device_push, mailer, sms as sms_mod, web_push

    mail = mail or mailer.send_mail
    sms = sms or sms_mod.send_sms
    push = push or web_push.send_push
    device = device or device_push.send_device
    want = set(only) if only is not None else None
    now = _now()
    batch: List[Dict[str, Any]] = []
    with _LOCK:
        data = _load()
        for row in data["outbox"]:
            if want is not None and row["id"] not in want:
                continue
            status = row.get("status")
            if status == "queued" or (retry and status == "error" and int(row.get("attempts") or 0) < MAX_ATTEMPTS):
                row["status"] = "sending"
                batch.append(dict(row))
        if batch:
            _save(data)
    sent = stubbed = failed = 0
    for row in batch:
        if row["channel"] == "email":
            result = mail(to=row.get("to") or "", subject=row.get("subject") or "CiteAlpha", body=row.get("body") or "")
        elif row["channel"] == "sms":
            profile_phone = _phone_for(row["subscriber_id"])
            result = sms(to=profile_phone or "", body=row.get("body") or "")
        elif row["channel"] in PHONE_PLATFORMS:
            token = _token_for(row["subscriber_id"], row["channel"])
            if not token:
                result = {"status": "error", "detail": "no_device"}
            else:
                result = device(
                    platform=row["channel"],
                    token=token,
                    title=row.get("push_title") or "CiteAlpha",
                    body=row.get("body") or "",
                )
        elif row["channel"] == "push":
            browser = _browser(row.get("push_id"))
            if not browser:
                result = {"status": "error", "detail": "no_browser"}
            else:
                result = push(
                    endpoint=browser["endpoint"],
                    p256dh=browser["p256dh"],
                    auth=browser["auth"],
                    payload={
                        "title": row.get("push_title") or "CiteAlpha",
                        "body": row.get("body") or "",
                        "url": row.get("url") or "",
                    },
                )
                if result.get("drop"):
                    _drop_browser(browser["endpoint_id"])
        else:
            result = {"status": "error", "detail": "unknown_channel"}
        if result.get("status") == "sent":
            sent += 1
        elif result.get("status") == "stubbed":
            stubbed += 1
        else:
            failed += 1
        with _LOCK:
            data = _load()
            for held in data["outbox"]:
                if held["id"] == row["id"]:
                    _apply_result(held, result, now)
                    break
            _save(data)
    return {"sent": sent, "stubbed": stubbed, "failed": failed, "n": len(batch)}


def _phone_for(subscriber_id: str) -> Optional[str]:
    with _LOCK:
        data = _load()
        return (_profile(data, subscriber_id) or {}).get("phone")


def _token_for(subscriber_id: str, platform: str) -> Optional[str]:
    with _LOCK:
        data = _load()
        row = _device_row(_profile(data, subscriber_id), platform)
        return None if row is None else row.get("token")


def _browser(endpoint_id: Optional[str]) -> Optional[Dict[str, Any]]:
    if not endpoint_id:
        return None
    with _LOCK:
        data = _load()
        for row in data.get("push") or []:
            if row.get("endpoint_id") == endpoint_id:
                return dict(row)
    return None


def _drop_browser(endpoint_id: str) -> None:
    with _LOCK:
        data = _load()
        data["push"] = [r for r in data.get("push") or [] if r.get("endpoint_id") != endpoint_id]
        _save(data)
