"""AWS / standalone pipeline worker: coverage walks, archive, guidance review, refresh.

Run on a task that shares the data volume with the API but does not serve HTTP::

    python -m app.jobs.pipeline_worker

Env (typical production worker):

- ``INTELLENS_GUIDANCE_REVIEW=1``
- ``INTELLENS_INDIA_COVERAGE=1`` / ``INTELLENS_US_COVERAGE=1``
- ``INTELLENS_DATA_DIR`` + ``AUTH_SQLITE_PATH`` on EFS
- ``INTELLENS_PUBLIC_URL`` + ``INTELLENS_API_KEY`` for the 6h IR refresh POST
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from typing import Optional


def _refresh_interval_sec() -> int:
    raw = os.environ.get("INTELLENS_REFRESH_HOURS", "6")
    try:
        hours = float(raw)
    except ValueError:
        hours = 6.0
    return max(300, int(hours * 3600))


def _post_refresh() -> dict:
    base = (os.environ.get("INTELLENS_PUBLIC_URL") or "").rstrip("/")
    key = (
        os.environ.get("INTELLENS_API_KEY")
        or os.environ.get("API_KEY")
        or ""
    ).strip()
    if not base or not key:
        return {"ok": False, "error": "missing_public_url_or_api_key"}
    url = f"{base}/api/ingest/refresh"
    body = json.dumps({"limit": int(os.environ.get("INTELLENS_REFRESH_LIMIT", "30")), "live": True}).encode()
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "X-API-Key": key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return {"ok": False, "error": f"http_{exc.code}", "detail": exc.read().decode("utf-8", errors="replace")[:500]}
    except Exception as exc:  # noqa: BLE001 — keep the refresh loop alive
        return {"ok": False, "error": type(exc).__name__, "detail": str(exc)[:500]}


def _refresh_loop() -> None:
    """Every INTELLENS_REFRESH_HOURS, POST live refresh to the public API."""
    flag = os.environ.get("INTELLENS_WORKER_REFRESH", "1").strip().lower()
    if flag in ("0", "false", "no", "off"):
        print(json.dumps({"worker_refresh": "disabled"}), flush=True)
        return
    # Stagger the first refresh so startup walks get the CPU first.
    time.sleep(min(900, _refresh_interval_sec() // 4))
    while True:
        report = _post_refresh()
        print(json.dumps({"worker_refresh": report.get("ok"), "detail": report}, default=str), flush=True)
        try:
            from app.services.ledger_digest import send_weekly

            print(json.dumps({"ledger_digest": send_weekly()}), flush=True)
        except Exception as exc:  # noqa: BLE001
            print(json.dumps({"ledger_digest": "error", "detail": type(exc).__name__}), flush=True)
        time.sleep(_refresh_interval_sec())


def main(argv: Optional[list[str]] = None) -> int:
    del argv  # unused; keep CLI shape stable
    print(json.dumps({"pipeline_worker": "start"}), flush=True)
    threading.Thread(target=_refresh_loop, name="gci-refresh-cron", daemon=True).start()
    from app.jobs.guidance_review import serve

    serve()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print(json.dumps({"pipeline_worker": "stopped"}), flush=True)
        raise SystemExit(0)
