"""GRIL taxonomy ops governance — review, retirement, formula sign-off, retro-identify.

Extends the metric catalog and score ledger. Does **not** move published GCI levels.
Spec: GRIL v3.1 §8, §12–§13. Plan: ``docs/PLAN_GRIL.md``.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from app.data.metric_catalog import (
    TAXONOMY_VERSION,
    formalisation_complete,
    formalisation_of,
    get_metric,
    list_metrics,
    with_formalisation,
)
from app.data.store_lock import locked

#: Quarters with no guidance before a parameter is a retirement candidate (spec §13).
RETIREMENT_QUARTERS = 8

GOVERNANCE_FILENAME = "taxonomy_governance.json"


def _packaged_path() -> Path:
    return Path(__file__).resolve().parents[1] / "data" / GOVERNANCE_FILENAME


def governance_path() -> Path:
    override = os.environ.get("INTELLENS_DATA_DIR", "").strip()
    if override:
        base = Path(override)
        base.mkdir(parents=True, exist_ok=True)
        return base / GOVERNANCE_FILENAME
    return _packaged_path()


def _empty() -> Dict[str, Any]:
    return {
        "taxonomy_version": TAXONOMY_VERSION,
        "formula_signoffs": {},
        "reviews": [],
        "retirements": [],
        "retro_identify": [],
        "updated_at": None,
    }


@locked
def load_governance() -> Dict[str, Any]:
    path = governance_path()
    if not path.exists():
        return _empty()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return _empty()
    if not isinstance(data, dict):
        return _empty()
    out = _empty()
    out.update(data)
    out.setdefault("formula_signoffs", {})
    out.setdefault("reviews", [])
    out.setdefault("retirements", [])
    out.setdefault("retro_identify", [])
    return out


@locked
def save_governance(blob: Dict[str, Any]) -> None:
    path = governance_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    blob = dict(blob)
    blob["updated_at"] = datetime.now(timezone.utc).isoformat()
    blob["taxonomy_version"] = TAXONOMY_VERSION
    path.write_text(json.dumps(blob, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def formula_link_signed_off(metric_id: str, blob: Optional[Dict[str, Any]] = None) -> bool:
    gov = blob if blob is not None else load_governance()
    row = (gov.get("formula_signoffs") or {}).get(metric_id)
    return bool(row and row.get("by") and row.get("at"))


def record_formula_signoff(
    metric_id: str,
    *,
    by: str,
    note: str = "",
) -> Dict[str, Any]:
    """Accounting reviewer approves formula links before first score (spec §13)."""
    mid = str(metric_id).strip()
    if get_metric(mid) is None:
        raise ValueError(f"Unknown metric {mid!r}")
    if not str(by or "").strip():
        raise ValueError("by (accounting reviewer id) is required")
    gov = load_governance()
    entry = {
        "metric_id": mid,
        "by": str(by).strip(),
        "note": str(note or "").strip(),
        "at": datetime.now(timezone.utc).isoformat(),
        "taxonomy_version": TAXONOMY_VERSION,
    }
    signoffs = dict(gov.get("formula_signoffs") or {})
    signoffs[mid] = entry
    gov["formula_signoffs"] = signoffs
    save_governance(gov)
    return entry


def unsigned_formula_metrics(*, include_gril_extended: bool = True) -> List[Dict[str, Any]]:
    """Metrics that still need accounting-reviewer formula sign-off before first score."""
    from app.services import gril

    gov = load_governance()
    out: List[Dict[str, Any]] = []
    for m in list_metrics():
        if m.get("gril_extended") and not include_gril_extended:
            continue
        mid = m["id"]
        link = gril.formula_link_for(mid)
        if link is None:
            continue
        if formula_link_signed_off(mid, gov):
            continue
        out.append(
            {
                "metric_id": mid,
                "display_name": m.get("display_name"),
                "formula_link": link,
                "formalisation": formalisation_of(m),
                "gril_extended": bool(m.get("gril_extended")),
            }
        )
    return out


def _period_sort_key(period: str) -> str:
    return str(period or "").upper()


def guidance_periods_by_metric() -> Dict[str, List[str]]:
    """Distinct guided periods per metric from the in-memory outcomes store."""
    from app.data.seed import get_outcomes, list_companies

    by_metric: Dict[str, set] = {}
    for c in list_companies():
        for o in get_outcomes(c["id"]):
            mid = getattr(o, "metric", None) or (o.get("metric") if isinstance(o, dict) else None)
            period = getattr(o, "period", None) or (o.get("period") if isinstance(o, dict) else None)
            if not mid or not period:
                continue
            by_metric.setdefault(str(mid), set()).add(str(period))
    return {k: sorted(v, key=_period_sort_key) for k, v in by_metric.items()}


def retirement_candidates(
    *,
    min_idle_quarters: int = RETIREMENT_QUARTERS,
    as_of_periods: Optional[Sequence[str]] = None,
) -> List[Dict[str, Any]]:
    """Parameters with no guidance for ``min_idle_quarters`` consecutive quarters.

    Uses distinct period labels on stored outcomes as a lower-bound idle count.
    Does not delete records — methodology owner decides retirement.
    """
    periods_map = guidance_periods_by_metric()
    # When the store has few periods, still surface metrics never guided.
    out: List[Dict[str, Any]] = []
    for m in list_metrics():
        mid = m["id"]
        periods = periods_map.get(mid) or []
        idle = 0 if periods else min_idle_quarters
        if as_of_periods:
            known = set(periods)
            trailing = [p for p in as_of_periods if p not in known]
            idle = max(idle, len(trailing))
        elif periods:
            # Without a calendar, treat "never recently guided" as idle = 0 when any period exists.
            idle = 0
        if idle >= min_idle_quarters:
            out.append(
                {
                    "metric_id": mid,
                    "display_name": m.get("display_name"),
                    "guided_periods": periods,
                    "idle_quarters_estimate": idle,
                    "action": "review_for_retirement",
                    "rule": f"No guidance for {min_idle_quarters} consecutive quarters; records retained",
                }
            )
    return out


def record_quarterly_review(
    *,
    by: str,
    note: str = "",
    lookback_quarters: int = 4,
) -> Dict[str, Any]:
    """Append a quarterly taxonomy review stamp (spec §13)."""
    if not str(by or "").strip():
        raise ValueError("by (methodology owner id) is required")
    gov = load_governance()
    formalised = [with_formalisation(m) for m in list_metrics() if formalisation_complete(m)]
    incomplete = [
        {"metric_id": m["id"], "display_name": m.get("display_name")}
        for m in list_metrics()
        if not formalisation_complete(m)
    ]
    entry = {
        "at": datetime.now(timezone.utc).isoformat(),
        "by": str(by).strip(),
        "note": str(note or "").strip(),
        "lookback_quarters": lookback_quarters,
        "taxonomy_version": TAXONOMY_VERSION,
        "formalisation_complete": len(formalised),
        "formalisation_incomplete": len(incomplete),
        "unsigned_formula_links": len(unsigned_formula_metrics()),
        "retirement_candidates": len(retirement_candidates()),
    }
    reviews = list(gov.get("reviews") or [])
    reviews.insert(0, entry)
    gov["reviews"] = reviews[:40]
    save_governance(gov)
    return entry


def retro_identify(
    *,
    metric_id: str,
    statement_keys: Sequence[Dict[str, Any]],
    by: str,
    note: str = "",
    publish: bool = False,
) -> Dict[str, Any]:
    """Mark earlier statements as retro-identified under the current taxonomy version.

    Records stay **out of published GCI** unless ``publish=True`` and change control
    is explicit (caller must also append score ledger + changelog).
    """
    mid = str(metric_id).strip()
    if get_metric(mid) is None:
        raise ValueError(f"Unknown metric {mid!r}")
    if not str(by or "").strip():
        raise ValueError("by is required")
    if publish:
        raise ValueError(
            "publish=True requires explicit score-ledger + changelog change control; "
            "refuse silent promotion of retro-identified rows into published GCI"
        )
    gov = load_governance()
    rows = []
    for raw in statement_keys:
        rows.append(
            {
                "company_id": raw.get("company_id"),
                "period": raw.get("period"),
                "metric": mid,
                "source_url": raw.get("source_url"),
                "quote_hash": raw.get("quote_hash") or raw.get("hash"),
                "status": "retro-identified",
                "taxonomy_version": TAXONOMY_VERSION,
                "in_published_gci": False,
            }
        )
    entry = {
        "at": datetime.now(timezone.utc).isoformat(),
        "by": str(by).strip(),
        "note": str(note or "").strip(),
        "metric_id": mid,
        "taxonomy_version": TAXONOMY_VERSION,
        "count": len(rows),
        "statements": rows,
        "in_published_gci": False,
    }
    hist = list(gov.get("retro_identify") or [])
    hist.insert(0, entry)
    gov["retro_identify"] = hist[:100]
    save_governance(gov)
    return entry


def publish_path_gril_safe() -> Dict[str, Any]:
    """Guard: extended GRIL and Qual 80/20 must stay off the published headline path."""
    from app.services.feature_flags import gril_extended_enabled
    from app.services.gci_scoring import (
        CORE_QUANT_WEIGHT,
        INTEGRITY_ENGINE_APPROVED,
        QUAL_COMPOSITE_PUBLISH_APPROVED,
        algorithm_id,
    )

    extended_on = gril_extended_enabled()
    return {
        # Fail closed when extended annotate is on — publish scoring must opt in.
        "ok": (not extended_on) and bool(INTEGRITY_ENGINE_APPROVED),
        "gril_extended_on_publish_path": extended_on,
        "qual_composite_publish_approved": QUAL_COMPOSITE_PUBLISH_APPROVED,
        "qual_composite_is_shadow": not QUAL_COMPOSITE_PUBLISH_APPROVED,
        "published_algorithm_id": algorithm_id(),
        "integrity_engine_approved": INTEGRITY_ENGINE_APPROVED,
        "core_quant_weight_shadow": float(CORE_QUANT_WEIGHT),
        "taxonomy_version": TAXONOMY_VERSION,
        "note": (
            "Publish scoring refuses INTELLENS_GRIL_EXTENDED unless opted in; "
            f"Qual 80/20 composite approved={QUAL_COMPOSITE_PUBLISH_APPROVED} "
            "(Keystone still shadow until CORE_ENGINE_APPROVED; headline is Integrity)"
        ),
    }


def taxonomy_status() -> Dict[str, Any]:
    """Dashboard payload for ops / labeling review."""
    gov = load_governance()
    metrics = [with_formalisation(m) for m in list_metrics()]
    return {
        "taxonomy_version": TAXONOMY_VERSION,
        "metric_count": len(metrics),
        "formalisation_complete": sum(1 for m in metrics if m["formalisation"]["complete"]),
        "formalisation_incomplete": sum(1 for m in metrics if not m["formalisation"]["complete"]),
        "unsigned_formula_links": len(unsigned_formula_metrics()),
        "retirement_candidates": len(retirement_candidates()),
        "last_review": (gov.get("reviews") or [None])[0],
        "formula_signoff_count": len(gov.get("formula_signoffs") or {}),
        "retro_identify_count": len(gov.get("retro_identify") or []),
        "publish_path": publish_path_gril_safe(),
    }
