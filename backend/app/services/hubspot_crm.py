"""Optional HubSpot CRM sync for CiteAlpha pilot intake (sales CRM, not marketing lists).

Set ``HUBSPOT_PRIVATE_APP_TOKEN`` (or ``HUBSPOT_ACCESS_TOKEN``) to enable. Portal is
na2 by default (``HUBSPOT_API_BASE``, ``HUBSPOT_PORTAL_ID``).

Pilot form copy promises we do not add requesters to marketing lists — this module
only upserts a CRM contact and funnel properties. It never sets marketing consent.
"""

from __future__ import annotations

import json
import logging
import os
import urllib.error
import urllib.request
from typing import Any, Dict, Optional

log = logging.getLogger("intellens.hubspot")

DEFAULT_API_BASE = "https://api-na2.hubapi.com"
DEFAULT_PORTAL_ID = "248266031"


def configured() -> bool:
    return bool(_token())


def _token() -> str:
    return (
        os.environ.get("HUBSPOT_PRIVATE_APP_TOKEN")
        or os.environ.get("HUBSPOT_ACCESS_TOKEN")
        or ""
    ).strip()


def _api_base() -> str:
    return (os.environ.get("HUBSPOT_API_BASE") or DEFAULT_API_BASE).rstrip("/")


def _portal_id() -> str:
    return (os.environ.get("HUBSPOT_PORTAL_ID") or DEFAULT_PORTAL_ID).strip()


def _request(method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    token = _token()
    if not token:
        return {"status": "skipped", "reason": "no_token"}
    url = f"{_api_base()}{path}"
    if "portalId=" not in url:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}portalId={_portal_id()}"
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/json")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")
            return {"status": "ok", "http": resp.status, "body": json.loads(raw) if raw else {}}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:800]
        log.warning("hubspot_http_%s %s %s", exc.code, path, detail)
        return {"status": "error", "http": exc.code, "detail": detail}
    except Exception as exc:  # noqa: BLE001 — intake must survive CRM outage
        log.exception("hubspot_request_failed")
        return {"status": "error", "detail": str(exc)}


def _split_name(name: str) -> tuple[str, str]:
    parts = [p for p in (name or "").strip().split() if p]
    if not parts:
        return "", ""
    if len(parts) == 1:
        return parts[0], ""
    return parts[0], " ".join(parts[1:])


def _contact_properties(row: Dict[str, Any]) -> Dict[str, str]:
    first, last = _split_name(str(row.get("name") or ""))
    props: Dict[str, str] = {
        "email": str(row.get("email") or "").strip(),
        "firstname": first,
        "lastname": last,
        "company": str(row.get("firm") or "").strip(),
        "jobtitle": str(row.get("role") or "").strip(),
        "lifecyclestage": "lead",
        "ca_funnel_stage": "pilot_requested",
        "ca_source_channel": "inbound_form",
        "ca_primary_sku_interest": "pilot",
    }
    note = str(row.get("message") or "").strip()
    team = str(row.get("team_size") or "").strip()
    coverage_bits = [b for b in (note, f"Team size: {team}" if team else "") if b]
    if coverage_bits:
        props["ca_coverage_ask"] = "\n".join(coverage_bits)[:65000]
    # Drop empties so we do not clear HubSpot fields on sparse updates.
    return {k: v for k, v in props.items() if v}


def find_contact_id_by_email(email: str) -> Optional[str]:
    email = (email or "").strip().lower()
    if not email:
        return None
    result = _request(
        "POST",
        "/crm/v3/objects/contacts/search",
        {
            "filterGroups": [
                {
                    "filters": [
                        {
                            "propertyName": "email",
                            "operator": "EQ",
                            "value": email,
                        }
                    ]
                }
            ],
            "properties": ["email"],
            "limit": 1,
        },
    )
    if result.get("status") != "ok":
        return None
    rows = (result.get("body") or {}).get("results") or []
    if not rows:
        return None
    return str(rows[0].get("id") or "") or None


def upsert_pilot_contact(row: Dict[str, Any]) -> Dict[str, Any]:
    """Create or update a HubSpot contact from a pilot intake row. No marketing opt-in."""
    if not _token():
        return {"status": "skipped", "reason": "no_token"}
    props = _contact_properties(row)
    email = props.get("email") or ""
    if not email:
        return {"status": "skipped", "reason": "no_email"}

    existing = find_contact_id_by_email(email)
    if existing:
        result = _request("PATCH", f"/crm/v3/objects/contacts/{existing}", {"properties": props})
        result["contact_id"] = existing
        result["action"] = "update"
        return result

    result = _request("POST", "/crm/v3/objects/contacts", {"properties": props})
    body = result.get("body") or {}
    result["contact_id"] = body.get("id")
    result["action"] = "create"
    return result


def sync_pilot_request(row: Dict[str, Any]) -> Dict[str, Any]:
    """Best-effort CRM sync. Never raises; never blocks pilot intake."""
    try:
        out = upsert_pilot_contact(row)
    except Exception as exc:  # noqa: BLE001
        log.exception("hubspot_sync_failed")
        out = {"status": "error", "detail": str(exc)}
    if out.get("status") == "ok":
        log.info(
            "hubspot_pilot_synced action=%s contact_id=%s",
            out.get("action"),
            out.get("contact_id"),
        )
    return out
