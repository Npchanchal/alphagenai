"""GRIL measurement ops: no-detection sweep and cost/latency baseline (spec §15 / §17).

  python -m app.jobs.gril_ops sweep --sample 0.05
  python -m app.jobs.gril_ops baseline
  python -m app.jobs.gril_ops baseline --record --docs 0 --note "cold start"

Sweep samples documents with **no** GRIL detections and logs them for human review.
Baseline records per-document cost/latency placeholders against the current extract path
(no network unless documents are re-read from the local store).
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.data.store_lock import locked

OPS_FILENAME = "gril_ops_ledger.json"


def _ops_path() -> Path:
    override = os.environ.get("INTELLENS_DATA_DIR", "").strip()
    if override:
        base = Path(override)
        base.mkdir(parents=True, exist_ok=True)
        return base / OPS_FILENAME
    return Path(__file__).resolve().parents[1] / "data" / OPS_FILENAME


@locked
def _load_ops() -> Dict[str, Any]:
    path = _ops_path()
    if not path.exists():
        return {"sweeps": [], "baselines": []}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"sweeps": [], "baselines": []}


@locked
def _save_ops(blob: Dict[str, Any]) -> None:
    path = _ops_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(blob, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _extract_guidance_rows(extracts: Dict[str, Any]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    docs = extracts.get("docs") if isinstance(extracts, dict) else None
    if not isinstance(docs, dict):
        return rows
    for doc in docs.values():
        if not isinstance(doc, dict):
            continue
        chunks = doc.get("chunks") or {}
        if not isinstance(chunks, dict):
            continue
        for chunk in chunks.values():
            if not isinstance(chunk, dict):
                continue
            for g in chunk.get("guidance") or []:
                if isinstance(g, dict):
                    rows.append(g)
    return rows


def no_detection_sweep(*, sample_frac: float = 0.05, seed: int = 42) -> Dict[str, Any]:
    """Weekly 5% human sweep of companies/docs with no GRIL detections.

    A company is a miss candidate when neither disclosure extracts nor stored
    outcomes yield a Direct / Indirect / Conditional classify under extended mode.
    """
    from app.data.seed import get_outcomes, list_companies
    from app.services import disclosures, gril

    relevant = (gril.RELEVANCE_DIRECT, gril.RELEVANCE_INDIRECT, gril.RELEVANCE_CONDITIONAL)
    pool: List[Dict[str, Any]] = []
    for c in list_companies():
        cid = c["id"]
        try:
            extracts = disclosures.load_extracts(cid) or {}
        except Exception:
            extracts = {"docs": {}}
        rows = _extract_guidance_rows(extracts)
        detections = 0
        for row in rows:
            value = row.get("low") if row.get("low") is not None else row.get("value")
            hit = gril.classify(
                metric=row.get("metric"),
                value=value,
                period=row.get("period"),
                direction=row.get("direction") or row.get("guidance_direction"),
                extended=True,
            )
            if hit.get("relevance_class") in relevant:
                detections += 1
        if detections == 0:
            for o in get_outcomes(cid):
                metric = getattr(o, "metric", None)
                period = getattr(o, "period", None)
                value = getattr(o, "guided_low", None)
                if value is None:
                    value = getattr(o, "guided_high", None)
                hit = gril.classify(metric=metric, value=value, period=period, extended=True)
                if hit.get("relevance_class") in relevant:
                    detections += 1
                    break
        if detections == 0:
            pool.append(
                {
                    "company_id": cid,
                    "extract_guidance_rows": len(rows),
                    "reason": "no_direct_indirect_conditional_detections",
                }
            )

    rng = random.Random(seed)
    n = max(1, int(round(len(pool) * sample_frac))) if pool else 0
    sampled = rng.sample(pool, k=min(n, len(pool))) if pool else []
    entry = {
        "at": datetime.now(timezone.utc).isoformat(),
        "sample_frac": sample_frac,
        "pool_size": len(pool),
        "sampled": len(sampled),
        "items": sampled,
        "note": "Human reviewer explains each miss; recalibrate after ~3 months (spec §13)",
    }
    blob = _load_ops()
    sweeps = list(blob.get("sweeps") or [])
    sweeps.insert(0, entry)
    blob["sweeps"] = sweeps[:52]
    _save_ops(blob)
    return entry


def cost_latency_baseline(
    *,
    record: bool = False,
    docs: int = 0,
    note: str = "",
) -> Dict[str, Any]:
    """Capture or report the extract cost/latency baseline (spec §17 open item).

    When ``docs>0``, times local ``disclosures.load_extracts`` for that many companies
    (store only — no model call). Recording without a live Bedrock/Gemini run stores
    the structural baseline so later compare jobs have a yardstick.
    """
    from app.data.seed import list_companies
    from app.services import disclosures
    from app.services.llm_client import llm_configured

    companies = list_companies()[: max(0, docs)]
    started = time.perf_counter()
    loaded = 0
    for c in companies:
        try:
            disclosures.load_extracts(c["id"])
            loaded += 1
        except Exception:
            continue
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    per_doc_ms = (elapsed_ms / loaded) if loaded else None

    entry = {
        "at": datetime.now(timezone.utc).isoformat(),
        "docs_sampled": loaded,
        "elapsed_ms": round(elapsed_ms, 2),
        "per_doc_ms": round(per_doc_ms, 2) if per_doc_ms is not None else None,
        "llm_configured": llm_configured(),
        "model_calls": 0,
        "estimated_usd": 0.0,
        "note": note
        or (
            "Store-read baseline only. Run extract_model_compare when Gemini credit "
            "or Bedrock quota is available (PLAN_GRIL B1)."
        ),
        "compare_job": "python -m app.jobs.extract_model_compare",
    }

    blob = _load_ops()
    if record or not blob.get("baselines"):
        baselines = list(blob.get("baselines") or [])
        baselines.insert(0, entry)
        blob["baselines"] = baselines[:40]
        _save_ops(blob)
        entry["recorded"] = True
    else:
        entry["recorded"] = False
        entry["latest"] = (blob.get("baselines") or [None])[0]
    return entry


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="GRIL no-detection sweep and cost/latency baseline")
    sub = p.add_subparsers(dest="cmd", required=True)

    sw = sub.add_parser("sweep", help="Sample ~5% of no-detection documents")
    sw.add_argument("--sample", type=float, default=0.05)
    sw.add_argument("--seed", type=int, default=42)

    bl = sub.add_parser("baseline", help="Show or record cost/latency baseline")
    bl.add_argument("--record", action="store_true")
    bl.add_argument("--docs", type=int, default=0)
    bl.add_argument("--note", default="")

    args = p.parse_args(argv)
    if args.cmd == "sweep":
        print(json.dumps(no_detection_sweep(sample_frac=args.sample, seed=args.seed), indent=2))
        return 0
    if args.cmd == "baseline":
        print(json.dumps(cost_latency_baseline(record=args.record, docs=args.docs, note=args.note), indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
