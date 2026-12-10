"""Shared cron / pipeline observability ledger on the data volume.

Worker and API tasks do not share memory. Live progress and finished-run
summaries are written under ``INTELLENS_DATA_DIR`` so Admin System
(``system.ops`` / super) can show how each job is running and what it
processed in each run.
"""

from __future__ import annotations

import json
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

_LOCK = threading.RLock()
_LAST_PROGRESS_WRITE: Dict[str, float] = {}
_PROGRESS_MIN_INTERVAL_SEC = 2.0
_MAX_RUNS = 80

JOB_IDS = (
    "india_coverage",
    "us_coverage",
    "guidance_review",
    "filing_archive",
    "gci_refresh",
    "pipeline_daily",
)


def _base() -> Optional[Path]:
    raw = os.environ.get("INTELLENS_DATA_DIR", "").strip()
    if not raw:
        return None
    path = Path(raw)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _progress_path() -> Optional[Path]:
    base = _base()
    return base / "pipeline_progress.json" if base else None


def _runs_path() -> Optional[Path]:
    base = _base()
    return base / "pipeline_runs.json" if base else None


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _now() -> str:
    return now_iso()


def set_progress(job_id: str, payload: Dict[str, Any], *, force: bool = False) -> None:
    """Publish live progress for a job. Throttled unless ``force`` (start/finish)."""
    path = _progress_path()
    if path is None or not job_id:
        return
    now = time.monotonic()
    with _LOCK:
        if not force:
            last = _LAST_PROGRESS_WRITE.get(job_id, 0.0)
            if now - last < _PROGRESS_MIN_INTERVAL_SEC:
                return
        _LAST_PROGRESS_WRITE[job_id] = now
        blob: Dict[str, Any] = {}
        if path.exists():
            try:
                blob = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                blob = {}
        if not isinstance(blob, dict):
            blob = {}
        jobs = blob.setdefault("jobs", {})
        if not isinstance(jobs, dict):
            jobs = {}
            blob["jobs"] = jobs
        row = dict(payload)
        row["job_id"] = job_id
        row["updated_at"] = _now()
        jobs[job_id] = row
        blob["as_of"] = row["updated_at"]
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(blob, separators=(",", ":")), encoding="utf-8")
        os.replace(tmp, path)


def clear_progress(job_id: str) -> None:
    path = _progress_path()
    if path is None or not job_id:
        return
    with _LOCK:
        if not path.exists():
            return
        try:
            blob = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return
        jobs = blob.get("jobs") if isinstance(blob, dict) else None
        if not isinstance(jobs, dict) or job_id not in jobs:
            return
        jobs.pop(job_id, None)
        blob["as_of"] = _now()
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(blob, separators=(",", ":")), encoding="utf-8")
        os.replace(tmp, path)


def record_run(job_id: str, summary: Dict[str, Any]) -> Dict[str, Any]:
    """Append one finished-run summary. Keeps the last ``_MAX_RUNS`` rows."""
    path = _runs_path()
    row = {
        "job_id": job_id,
        "finished_at": summary.get("finished_at") or _now(),
        "ok": bool(summary.get("ok", True)),
        **{k: v for k, v in summary.items() if k not in ("job_id", "finished_at")},
    }
    if path is None:
        return row
    with _LOCK:
        blob: Dict[str, Any] = {"runs": []}
        if path.exists():
            try:
                blob = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                blob = {"runs": []}
        runs = list(blob.get("runs") or [])
        runs = (runs + [row])[-_MAX_RUNS:]
        blob = {"as_of": row["finished_at"], "runs": runs}
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(blob, separators=(",", ":")), encoding="utf-8")
        os.replace(tmp, path)
    # Finished runs clear the live card unless a new roll already started.
    clear_progress(job_id)
    return row


def live_progress() -> Dict[str, Any]:
    path = _progress_path()
    if path is None or not path.exists():
        return {"as_of": None, "jobs": {}}
    try:
        blob = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"as_of": None, "jobs": {}}
    jobs = blob.get("jobs") if isinstance(blob, dict) else {}
    return {
        "as_of": blob.get("as_of") if isinstance(blob, dict) else None,
        "jobs": jobs if isinstance(jobs, dict) else {},
    }


def recent_runs(*, limit: int = 40, job_id: Optional[str] = None) -> List[Dict[str, Any]]:
    path = _runs_path()
    if path is None or not path.exists():
        return []
    try:
        blob = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    runs = list(blob.get("runs") or [])
    if job_id:
        runs = [r for r in runs if r.get("job_id") == job_id]
    return list(reversed(runs[-limit:]))


def observability() -> Dict[str, Any]:
    """Payload for Admin System: live cards + recent finished runs."""
    live = live_progress()
    return {
        "as_of": _now(),
        "live": live.get("jobs") or {},
        "live_as_of": live.get("as_of"),
        "recent_runs": recent_runs(limit=40),
        "job_ids": list(JOB_IDS),
    }
