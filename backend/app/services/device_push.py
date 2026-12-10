"""Phone push for a token the seat registered as iOS or Android.

Android uses FCM when ``FCM_SERVER_KEY`` is set. iOS needs HTTP/2, which this
process does not open, so APNs is recorded as stubbed until a poster is
passed in. The token is logged as its last four characters.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Callable, Dict, Optional

log = logging.getLogger("intellens.device_push")

PLATFORMS = ("ios", "android")
Poster = Callable[..., Dict[str, Any]]


def send_device(
    *,
    platform: str,
    token: str,
    title: str,
    body: str,
    poster: Optional[Poster] = None,
) -> Dict[str, Any]:
    """Send or stub. Never logs the full token or the FCM key."""
    kind = str(platform or "").lower()
    if kind not in PLATFORMS or not token:
        return {"status": "error", "detail": "no_device"}
    tail = token[-4:]
    if poster is not None:
        return poster(platform=kind, token=token, title=title, body=body)
    if kind == "android" and os.environ.get("FCM_SERVER_KEY", "").strip():
        return _send_fcm(token=token, title=title, body=body, tail=tail)
    if kind == "ios":
        log.info("apns_stub token=…%s", tail)
        return {"status": "stubbed", "detail": "apns_http2_unavailable", "push": False}
    log.info("fcm_stub token=…%s", tail)
    return {"status": "stubbed", "detail": "fcm_not_configured", "push": False}


def _send_fcm(*, token: str, title: str, body: str, tail: str) -> Dict[str, Any]:
    import urllib.error
    import urllib.request

    key = os.environ["FCM_SERVER_KEY"]
    payload = json.dumps(
        {"to": token, "notification": {"title": title, "body": body}}
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://fcm.googleapis.com/fcm/send",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"key={key}",
            "Content-Type": "application/json",
            "User-Agent": "CiteAlpha-Device/1",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            if 200 <= int(resp.status) < 300:
                return {"status": "sent", "push": True}
            return {"status": "error", "push": True, "detail": f"http_{resp.status}"}
    except urllib.error.HTTPError as exc:
        log.warning("fcm_http token=…%s status=%s", tail, exc.code)
        return {"status": "error", "push": True, "detail": f"http_{exc.code}"}
    except Exception as exc:  # noqa: BLE001 — the outbox keeps the row and retries
        log.warning("fcm_failed token=…%s err=%s", tail, type(exc).__name__)
        return {"status": "error", "push": True, "detail": type(exc).__name__}
