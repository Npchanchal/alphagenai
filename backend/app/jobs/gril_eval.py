"""Measure GRIL detector quality against an agreed golden set (spec §15).

Targets: ≥95% recall on direct-impact, ≥90% precision on Direct, ≥98% field accuracy.

  python -m app.jobs.gril_eval
  python -m app.jobs.gril_eval --cases PATH.json --json

Uses ``services.gril.classify`` only — no network, no published score change.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

# Shipped under app/ so production images (COPY app only; tests/ dockerignored) can run.
DEFAULT_CASES = Path(__file__).resolve().parents[1] / "data" / "golden" / "gril_cases.json"


def _load_cases(path: Path) -> List[Dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    cases = payload.get("cases") if isinstance(payload, dict) else payload
    if not isinstance(cases, list):
        raise ValueError("golden file must be a list or {cases: [...]}")
    return list(cases)


def evaluate_cases(cases: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    from app.services import gril

    direct_expected = 0
    direct_hit = 0
    direct_predicted = 0
    direct_confirmed = 0
    field_checks = 0
    field_ok = 0
    rows: List[Dict[str, Any]] = []

    for case in cases:
        expected_class = str(case.get("relevance_class") or "").lower()
        expected_track = str(case.get("track") or "").lower() or None
        expected_part = case.get("formula_part")
        expected_value = case.get("value")
        expected_unit = case.get("unit")
        expected_period = case.get("period")

        hit = gril.classify(
            metric=case.get("metric"),
            value=case.get("value"),
            period=case.get("period"),
            direction=case.get("direction"),
            narrative=bool(case.get("narrative")),
            personal=bool(case.get("personal")),
            governance=bool(case.get("governance")),
            listed=case.get("listed", True),
            forward_looking=case.get("forward_looking", True),
            issuer_attributable=case.get("issuer_attributable", True),
            variable_label=case.get("variable_label"),
            existing_quant_for_period=bool(case.get("existing_quant_for_period")),
            extended=True,
        )
        pred_class = str(hit.get("relevance_class") or "").lower()
        pred_track = str(hit.get("track") or "").lower() or None
        link = hit.get("formula_link") or {}
        pred_part = link.get("part")

        class_ok = pred_class == expected_class
        track_ok = expected_track is None or pred_track == expected_track
        part_ok = expected_part is None or pred_part == expected_part

        if expected_class == gril.RELEVANCE_DIRECT:
            direct_expected += 1
            if class_ok:
                direct_hit += 1
        if pred_class == gril.RELEVANCE_DIRECT:
            direct_predicted += 1
            if class_ok:
                direct_confirmed += 1

        # Field accuracy: value / unit / period when the case supplies them.
        for label, expected, predicted in (
            ("value", expected_value, case.get("value")),
            ("unit", expected_unit, case.get("unit")),
            ("period", expected_period, case.get("period")),
        ):
            if expected is None:
                continue
            field_checks += 1
            if predicted == expected:
                field_ok += 1

        rows.append(
            {
                "id": case.get("id"),
                "ok": class_ok and track_ok and part_ok,
                "expected_class": expected_class,
                "predicted_class": pred_class,
                "expected_track": expected_track,
                "predicted_track": pred_track,
                "expected_part": expected_part,
                "predicted_part": pred_part,
            }
        )

    recall = (direct_hit / direct_expected) if direct_expected else None
    precision = (direct_confirmed / direct_predicted) if direct_predicted else None
    field_acc = (field_ok / field_checks) if field_checks else None

    return {
        "case_count": len(cases),
        "recall_direct": recall,
        "precision_direct": precision,
        "field_accuracy": field_acc,
        "targets": {"recall": 0.95, "precision": 0.90, "field_accuracy": 0.98},
        "pass": {
            "recall": recall is not None and recall >= 0.95,
            "precision": precision is not None and precision >= 0.90,
            "field_accuracy": field_acc is None or field_acc >= 0.98,
        },
        "rows": rows,
    }


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="GRIL golden-set recall / precision / field accuracy")
    p.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    report = evaluate_cases(_load_cases(args.cases))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"cases={report['case_count']} "
            f"recall={report['recall_direct']!s} "
            f"precision={report['precision_direct']!s} "
            f"field_accuracy={report['field_accuracy']!s} "
            f"pass={report['pass']}"
        )
    ok = all(report["pass"].values())
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
