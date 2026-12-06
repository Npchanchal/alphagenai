"""Operator GRIL measurement jobs — catalog + in-process runners for Admin System.

CLI equivalents (for ops notes):
  python -m app.jobs.gril_eval
  python -m app.jobs.taxonomy_governance status
  python -m app.jobs.gril_ops sweep --sample 0.05
  python -m app.jobs.gril_ops baseline --record
  python -m app.jobs.extract_model_compare ready

Does not move published GCI levels.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List

JOBS: List[Dict[str, Any]] = [
    {
        "id": "gril_eval",
        "label": "GRIL golden eval",
        "command": "python -m app.jobs.gril_eval",
        "href": "/admin?section=system#gril-job-gril_eval",
        "description": "Recall / precision / field accuracy on the agreed golden set (95 / 90 / 98).",
    },
    {
        "id": "taxonomy_status",
        "label": "Taxonomy governance status",
        "command": "python -m app.jobs.taxonomy_governance status",
        "href": "/admin?section=system#gril-job-taxonomy_status",
        "description": "Formalisation, formula sign-offs, retirement candidates, publish-path guard.",
    },
    {
        "id": "gril_sweep",
        "label": "No-detection sweep (5%)",
        "command": "python -m app.jobs.gril_ops sweep --sample 0.05",
        "href": "/admin?section=system#gril-job-gril_sweep",
        "description": "Sample ~5% of companies with no Direct/Indirect/Conditional detections.",
    },
    {
        "id": "gril_baseline",
        "label": "Cost / latency baseline",
        "command": "python -m app.jobs.gril_ops baseline --record",
        "href": "/admin?section=system#gril-job-gril_baseline",
        "description": "Record store-read cost/latency baseline for later model-compare.",
    },
    {
        "id": "extract_compare_ready",
        "label": "Extract model-compare ready",
        "command": "python -m app.jobs.extract_model_compare ready",
        "href": "/admin?section=system#gril-job-extract_compare_ready",
        "description": "Whether Gemini credit / Bedrock quota can run extract_model_compare (B1).",
    },
]


def catalog() -> Dict[str, Any]:
    return {
        "jobs": list(JOBS),
        "note": "Runs in-process. Same work as the CLI. Does not change published GCI.",
    }


def _run_gril_eval() -> Dict[str, Any]:
    from pathlib import Path

    from app.jobs import gril_eval

    cases = Path(gril_eval.DEFAULT_CASES)
    if not cases.is_file():
        raise FileNotFoundError(f"GRIL golden cases missing at {cases}")
    report = gril_eval.evaluate_cases(gril_eval._load_cases(cases))
    report["command"] = "python -m app.jobs.gril_eval"
    return report


def _run_taxonomy_status() -> Dict[str, Any]:
    from app.services import taxonomy_governance as tg

    out = tg.taxonomy_status()
    out["command"] = "python -m app.jobs.taxonomy_governance status"
    return out


def _run_sweep() -> Dict[str, Any]:
    from app.jobs import gril_ops

    out = gril_ops.no_detection_sweep(sample_frac=0.05, seed=42)
    out["command"] = "python -m app.jobs.gril_ops sweep --sample 0.05"
    return out


def _run_baseline() -> Dict[str, Any]:
    from app.jobs import gril_ops

    out = gril_ops.cost_latency_baseline(record=True, docs=0, note="admin portal")
    out["command"] = "python -m app.jobs.gril_ops baseline --record"
    return out


def _run_compare_ready() -> Dict[str, Any]:
    from app.jobs import extract_model_compare as emc

    out = emc.readiness()
    out["command"] = "python -m app.jobs.extract_model_compare ready"
    return out


_RUNNERS: Dict[str, Callable[[], Dict[str, Any]]] = {
    "gril_eval": _run_gril_eval,
    "taxonomy_status": _run_taxonomy_status,
    "gril_sweep": _run_sweep,
    "gril_baseline": _run_baseline,
    "extract_compare_ready": _run_compare_ready,
}


def run_job(job_id: str) -> Dict[str, Any]:
    runner = _RUNNERS.get(str(job_id or "").strip())
    if runner is None:
        raise ValueError(f"Unknown GRIL job {job_id!r}")
    meta = next((j for j in JOBS if j["id"] == job_id), {})
    result = runner()
    return {
        "ok": True,
        "job_id": job_id,
        "label": meta.get("label"),
        "command": meta.get("command"),
        "result": result,
    }
