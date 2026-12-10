"""Outbound SMS. Twilio when the three TWILIO_* variables are set; otherwise stub.

Voice and WhatsApp are not transports. India DLT registration is an operator
step with the provider: a rejection comes back as status ``error``.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Dict
from urllib.parse import urlencode

log = logging.getLogger("intellens.sms")


def twilio_configured() -> bool:
    return bool(
        os.environ.get("TWILIO_ACCOUNT_SID")
        and os.environ.get("TWILIO_AUTH_TOKEN")
        and os.environ.get("TWILIO_FROM")
    )


def transport() -> str:
    if twilio_configured():
        return "twilio"
    return "stub"


def send_sms(*, to: str, body: str) -> Dict[str, Any]:
    """Send or stub. Never logs the auth token. The handset is logged as its last four digits."""
    tail = to[-4:] if to else ""
    if transport() != "twilio":
        log.info("sms_stub to=…%s body=%s", tail, body[:160])
        return {"status": "stubbed", "to": to, "sms": False}
    return _send_twilio(to=to, body=body, tail=tail)


def _send_twilio(*, to: str, body: str, tail: str) -> Dict[str, Any]:
    import base64
    import urllib.error
    import urllib.request

    sid = os.environ["TWILIO_ACCOUNT_SID"]
    token = os.environ["TWILIO_AUTH_TOKEN"]
    sender = os.environ["TWILIO_FROM"]
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    data = urlencode({"To": to, "From": sender, "Body": body}).encode("utf-8")
    basic = base64.b64encode(f"{sid}:{token}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Authorization": f"Basic {basic}",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "CiteAlpha-SMS/1",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            if 200 <= int(resp.status) < 300:
                return {"status": "sent", "to": to, "sms": True}
            return {"status": "error", "to": to, "sms": True, "detail": f"http_{resp.status}"}
    except urllib.error.HTTPError as exc:
        log.warning("sms_http to=…%s status=%s", tail, exc.code)
        return {"status": "error", "to": to, "sms": True, "detail": f"http_{exc.code}"}
    except Exception as exc:  # noqa: BLE001 — the outbox keeps the row and retries
        log.warning("sms_failed to=…%s err=%s", tail, type(exc).__name__)
        return {"status": "error", "to": to, "sms": True, "detail": type(exc).__name__}
