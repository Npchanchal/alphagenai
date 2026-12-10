"""Guidance profile: how results land against guidance and how guidance moves in-year.

Describes the record next to the GCI. It never feeds the GCI
(``test_profile_does_not_move_gci``). Only rows that could enter the GCI count:
dual-cited, reviewed, closed. Below ``MIN_PROFILE_ROWS`` closed figures we give
counts and no label.
"""

from __future__ import annotations

import re
import statistics
from collections import defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

from app.services.gci_scoring import (
    GuidanceOutcome,
    OutcomeLabel,
    classify_outcome,
    metric_direction,
    normalized_surprise,
    revision_direction,
)

MIN_PROFILE_ROWS = 6
BIAS_CUTOFF = 20.0
WALK_SHARE = 0.30
MIXED_SHARE = 0.25
STABLE_SHARE = 0.20
#: Pilot only. Neither spec version calibrates it on Indian data.
SPREAD_CUTOFF = 1.25

RESULT_LABELS = {
    "usually_above": "Results tend to land above the guided range",
    "balanced": "No consistent lean above or below the guided range",
    "usually_below": "Results tend to land below the guided range",
}
PATH_LABELS = {
    "walk_down": "Guidance is often revised toward a weaker figure during the year",
    "walk_up": "Guidance is often revised toward a stronger figure during the year",
    "mixed": "In-year revisions go both ways",
    "stable": "Opening guidance usually stands until results",
}

_CLOSED = (OutcomeLabel.EXCEEDED, OutcomeLabel.MET, OutcomeLabel.MISSED)
_REVENUE_PREFIX = "revenue_growth"
_MARGIN_IDS = ("ebitda_margin_pct", "operating_margin_pct", "net_margin_pct")
_UNIT_SUFFIX = {"pct": "%", "mmt": " MMT", "days": " days", "inr_cr": " cr", "units": " units", "usd_mn": "m"}
_UNIT_PREFIX = {"inr_cr": "₹", "usd_mn": "$", "usd": "$"}


def closed_rows(outcomes: Sequence[GuidanceOutcome]) -> List[GuidanceOutcome]:
    from app.services.score_policy import excluded_from_score

    return [
        o
        for o in outcomes
        if not o.unmapped
        and not excluded_from_score(o)
        and classify_outcome(o) in _CLOSED
    ]


def _join(parts: List[str]) -> str:
    if len(parts) <= 1:
        return "".join(parts)
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def _results_sentence(n: int, above: int, inside: int, below: int) -> str:
    if not n:
        return ""
    counts = [(side, c) for side, c in (("above", above), ("within", inside), ("below", below)) if c]
    if len(counts) == 1:
        subject = "The one closed guidance figure" if n == 1 else f"All {n} closed guidance figures"
        return f"{subject} came in {counts[0][0]} the guided range."
    (first_side, first), rest = counts[0], counts[1:]
    parts = [f"{first} came in {first_side} the range"] + [f"{c} {side} it" for side, c in rest]
    return f"Of {n} closed guidance figures, {_join(parts)}."


def _revision_sentence(n: int, revised: int, weaker: int, stronger: int) -> str:
    if not n:
        return ""
    if n == 1:
        if not revised:
            return "Guidance for the one closed figure was not revised during the year."
        side = "stronger" if stronger else "weaker" if weaker else ""
        return "Guidance for the one closed figure was revised during the year" + (
            f", toward a {side} figure." if side else "."
        )
    if not revised:
        return f"None of the {n} closed figures had guidance revised during the year."
    scope = f"all {n}" if revised == n else f"{revised} of {n}"
    head = f"Guidance was revised during the year for {scope} closed figures"
    if stronger and weaker:
        return f"{head}: {stronger} toward a stronger figure and {weaker} toward a weaker one."
    if stronger or weaker:
        side, count = ("stronger", stronger) if stronger else ("weaker", weaker)
        if count == revised:
            return f"{head}, each time toward a {side} figure."
        return f"{head}, {count} of them toward a {side} figure."
    return f"{head}."


def results_vs_range(rows: Sequence[GuidanceOutcome]) -> Dict[str, Any]:
    labels = [classify_outcome(o) for o in rows]
    above = labels.count(OutcomeLabel.EXCEEDED)
    inside = labels.count(OutcomeLabel.MET)
    below = labels.count(OutcomeLabel.MISSED)
    n = len(labels)
    bias = round(100.0 * (above - below) / n, 1) if n >= MIN_PROFILE_ROWS else None
    label: Optional[str] = None
    if bias is not None:
        if bias >= BIAS_CUTOFF:
            label = "usually_above"
        elif bias <= -BIAS_CUTOFF:
            label = "usually_below"
        else:
            label = "balanced"
    sentence = _results_sentence(n, above, inside, below)
    return {
        "above": above,
        "inside": inside,
        "below": below,
        "bias_index": bias,
        "label": label,
        "label_text": RESULT_LABELS.get(label or ""),
        "sentence": sentence,
    }


def in_year_revisions(rows: Sequence[GuidanceOutcome]) -> Dict[str, Any]:
    weaker = stronger = revised = 0
    for o in rows:
        move = revision_direction(o)
        if move in (None, "unchanged"):
            continue
        revised += 1
        direction = metric_direction(o.metric)
        if direction == "two_sided":
            continue
        up_is_good = direction == "higher"
        if (move == "raised") == up_is_good:
            stronger += 1
        else:
            weaker += 1
    n = len(rows)
    label: Optional[str] = None
    if n >= MIN_PROFILE_ROWS:
        if weaker / n >= MIXED_SHARE and stronger / n >= MIXED_SHARE:
            label = "mixed"
        elif weaker / n >= WALK_SHARE:
            label = "walk_down"
        elif stronger / n >= WALK_SHARE:
            label = "walk_up"
        elif revised / n < STABLE_SHARE:
            label = "stable"
    sentence = _revision_sentence(n, revised, weaker, stronger)
    return {
        "revised": revised,
        "toward_weaker": weaker,
        "toward_stronger": stronger,
        "label": label,
        "label_text": PATH_LABELS.get(label or ""),
        "sentence": sentence,
    }


def surprise_spread(rows: Sequence[GuidanceOutcome]) -> Dict[str, Any]:
    """Robust spread of s* (1.4826 × median absolute deviation). Pilot seats only."""
    values = [s for s in (normalized_surprise(o) for o in rows) if s is not None]
    if len(values) < MIN_PROFILE_ROWS:
        return {"value": None, "label": None, "pilot": True}
    mid = statistics.median(values)
    spread = round(1.4826 * statistics.median(abs(v - mid) for v in values), 2)
    return {
        "value": spread,
        "label": "precise" if spread <= SPREAD_CUTOFF else "variable",
        "pilot": True,
    }


def metric_phrase(metric: str, *, start: bool = False) -> str:
    """'revenue growth (constant currency)', 'EBITDA margin'. Capitalised when ``start``."""
    from app.data.metric_catalog import display_name_for

    name = display_name_for(metric).replace(" % of ", " as a share of ").replace(" %", "")
    name = re.sub(r"\s*\((MMT|units)\)$", "", name).replace(" / ", " or ")
    name = re.sub(r"\s+guidance$", "", name, flags=re.IGNORECASE).strip()
    if start:
        return name[:1].upper() + name[1:]
    if len(name) > 1 and name[1].islower():
        name = name[0].lower() + name[1:]
    return name


def _num(v: float) -> str:
    return f"{v:,.2f}".rstrip("0").rstrip(".")


def human_date(iso: Optional[str]) -> str:
    """'2025-02-12' → '12 Feb 2025'. Anything else is returned unchanged."""
    from datetime import date

    try:
        d = date.fromisoformat(str(iso)[:10])
    except ValueError:
        return str(iso or "")
    return f"{d.day} {d.strftime('%b %Y')}"


def _unit(metric: str) -> str:
    from app.data.metric_catalog import get_metric

    return str((get_metric(metric) or {}).get("unit"))


def value_text(metric: str, value: float) -> str:
    unit = _unit(metric)
    if unit == "usd":
        return f"${float(value):.2f}"
    return f"{_UNIT_PREFIX.get(unit, '')}{_num(float(value))}{_UNIT_SUFFIX.get(unit, '')}"


def range_text(metric: str, low: Optional[float], high: Optional[float], point: float) -> str:
    lo = point if low is None else low
    hi = point if high is None else high
    if lo == hi:
        return value_text(metric, lo)
    lo, hi = min(lo, hi), max(lo, hi)
    unit = _unit(metric)
    prefix = _UNIT_PREFIX.get(unit, "")
    low_text = f"{lo:.2f}" if unit == "usd" else _num(lo)
    return f"{prefix}{low_text}–{value_text(metric, hi)[len(prefix):]}"


def guided_text(o: GuidanceOutcome) -> str:
    return range_text(o.metric, o.guided_low, o.guided_high, o.guided_value)


def _figure(o: GuidanceOutcome) -> str:
    return f"guided {guided_text(o)}, reported {value_text(o.metric, float(o.actual_value))}"


def divergences(rows: Sequence[GuidanceOutcome]) -> List[Dict[str, Any]]:
    """Same-period revenue and margin landing on opposite sides of their ranges."""
    by_period: Dict[str, Dict[str, List[GuidanceOutcome]]] = defaultdict(
        lambda: {"revenue": [], "margin": []}
    )
    for o in rows:
        if o.metric.startswith(_REVENUE_PREFIX):
            by_period[o.period]["revenue"].append(o)
        elif o.metric in _MARGIN_IDS:
            by_period[o.period]["margin"].append(o)
    found: List[Dict[str, Any]] = []
    for period in sorted(by_period):
        for rev in by_period[period]["revenue"]:
            for mar in by_period[period]["margin"]:
                r, m = classify_outcome(rev), classify_outcome(mar)
                if r == OutcomeLabel.EXCEEDED and m == OutcomeLabel.MISSED:
                    kind, high, low = "revenue_above_margin_below", rev, mar
                elif r == OutcomeLabel.MISSED and m == OutcomeLabel.EXCEEDED:
                    kind, high, low = "margin_above_revenue_below", mar, rev
                else:
                    continue
                found.append(
                    {
                        "period": period,
                        "kind": kind,
                        "metrics": [rev.metric, mar.metric],
                        "sentence": (
                            f"{period}: {metric_phrase(high.metric)} came in above its guided range "
                            f"({_figure(high)}) while {metric_phrase(low.metric)} came in below it "
                            f"({_figure(low)})."
                        ),
                        "sources": [
                            u for u in (rev.source_url, mar.source_url) if u
                        ],
                    }
                )
    return found


def lead_time(rows: Sequence[GuidanceOutcome], *, market_id: str = "IN", fy_end_mmdd: Optional[str] = None) -> Dict[str, Any]:
    """How far ahead of period end guidance was first given (decision D-07: shown, never scored)."""
    from datetime import date

    from app.services.disclosures import period_end
    from app.services.gci_scoring import CORE_LATE_GUIDANCE_DAYS

    days: List[int] = []
    after_close = 0
    for o in rows:
        end = period_end(o.period, market_id, fy_end_mmdd)
        if not end or not o.guidance_as_of:
            continue
        try:
            gap = (date.fromisoformat(end) - date.fromisoformat(str(o.guidance_as_of)[:10])).days
        except ValueError:
            continue
        if gap < 0:
            after_close += 1
        else:
            days.append(gap)
    late = sum(1 for d in days if d < CORE_LATE_GUIDANCE_DAYS)
    median = int(statistics.median(days)) if days else None
    if median is None:
        sentence = "No dated opening guidance yet."
    else:
        sentence = f"Guidance was first given a median {median} days before the period ended"
        if late:
            sentence += f"; {late} of {len(days)} within {CORE_LATE_GUIDANCE_DAYS} days of period end"
        sentence += "."
    return {
        "dated": len(days),
        "median_days": median,
        "late": late,
        "after_period_end": after_close,
        "late_cutoff_days": CORE_LATE_GUIDANCE_DAYS,
        "sentence": sentence,
    }


# ── Companion indexes ───────────────────────────────────────────────────────
# Each answers one question a delivery score should not blend in. Preview only:
# never ranked, never part of the GCI, and no value below COMPANION_MIN_ROWS rows.

COMPANION_MIN_ROWS = 3
#: Growth Accuracy: points lost per percentage point outside the guided range. Uncalibrated.
GROWTH_POINTS_PER_PP = 10.0
#: Guidance Setting: a range wider than this multiple of the median width for the metric.
WIDE_RANGE_MULTIPLE = 2.0
#: Guidance Setting: a point or one-sided promise cleared by more than this (rate in points, amount as a share).
CLEARED_POINT_PP = 1.0
CLEARED_POINT_SHARE = 0.10
#: Guidance Bias: the method lab's diffusion preset (metric direction on, growth floor).
GUIDANCE_BIAS_PRESET = "guidance_bias"
COMPANION_IDS = (
    "revision_discipline",
    "guidance_visibility",
    "commitment_delivery",
    "guidance_setting",
    "growth_accuracy_pp",
    "guidance_bias",
    "guidance_continuity",
)


def _companion(
    cid: str,
    name: str,
    question: str,
    replaces: str,
    value: Optional[float],
    rows: int,
    sentence: str,
    parameters: Dict[str, Any],
    items: List[Dict[str, Any]],
    **extra: Any,
) -> Dict[str, Any]:
    return {
        "id": cid,
        "algorithm_id": f"companion_{cid}_v1",
        "name": name,
        "question": question,
        "replaces": replaces,
        "value": value if rows >= COMPANION_MIN_ROWS else None,
        "rows": rows,
        "min_rows": COMPANION_MIN_ROWS,
        "status": "preview",
        "part_of_gci": False,
        "rankable": False,
        "sentence": sentence,
        "parameters": parameters,
        "items": items,
        **extra,
    }


def _mean(values: Sequence[float]) -> Optional[float]:
    return round(statistics.fmean(values), 1) if values else None


def revision_discipline(rows: Sequence[GuidanceOutcome]) -> Dict[str, Any]:
    """Share of closed figures never revised toward a weaker figure before results."""
    from decimal import Decimal

    from app.services.gci_scoring import _econ_sign, _step_direction, _vintages

    items: List[Dict[str, Any]] = []
    for o in rows:
        vs = [v for v in _vintages(o) if v["index"] == 0 or not o.as_of or str(v["as_of"] or "") <= str(o.as_of)]
        weaker = stronger = unsigned = 0
        for prev, cur in zip(vs, vs[1:]):
            step = _econ_sign(
                o.metric,
                _step_direction(
                    (Decimal(str(prev["low"])), Decimal(str(prev["high"]))),
                    (Decimal(str(cur["low"])), Decimal(str(cur["high"]))),
                ),
                o.bound,
            )
            if step < 0:
                weaker += 1
            elif step > 0:
                stronger += 1
            else:
                unsigned += 1
        left_prior = 0
        for prev, cur in zip(vs, vs[1:]):
            # Left the prior range: new band does not overlap the previous closed interval.
            p_lo, p_hi = float(prev["low"]), float(prev["high"])
            c_lo, c_hi = float(cur["low"]), float(cur["high"])
            if c_hi < p_lo or c_lo > p_hi:
                left_prior += 1
        items.append({
            "period": o.period,
            "parameter": o.metric,
            "updates": len(vs) - 1,
            "toward_weaker": weaker,
            "toward_stronger": stronger,
            "mixed_or_two_sided": unsigned,
            "left_prior_range": left_prior,
        })
    n = len(items)
    kept = sum(1 for i in items if not i["toward_weaker"])
    updates = sum(i["updates"] for i in items)
    weaker = sum(i["toward_weaker"] for i in items)
    left_range = sum(i["left_prior_range"] for i in items)
    if not n:
        sentence = "No closed guidance figures yet."
    else:
        sentence = (
            f"In {kept} of {n} closed figure{'' if n == 1 else 's'} guidance was never revised toward a weaker figure before results "
            f"({updates} in-year updates in all, {weaker} toward a weaker figure"
            f"{f', {left_range} left the prior range' if left_range else ''})."
        )
    return _companion(
        "revision_discipline",
        "Revision Discipline",
        "Does management walk guidance down during the year?",
        "GCI Core §14 revision-frequency penalty (v2.4 penalises every revision, including honest raises)",
        round(100.0 * kept / n, 1) if n else None,
        n,
        sentence,
        {"counts": "revisions dated on or before the result date", "left_prior_range": "new band does not overlap prior"},
        items,
        updates_per_figure=round(updates / n, 2) if n else None,
        left_prior_range_count=left_range,
    )


def guidance_visibility(
    rows: Sequence[GuidanceOutcome], *, market_id: str = "IN", fy_end_mmdd: Optional[str] = None
) -> Dict[str, Any]:
    """How much of the period guidance covered: lead time over the period length, capped at 100."""
    from app.services.disclosures import period_end
    from app.services.gci_scoring import CORE_HORIZON_DAYS, _days, core_cadence

    items: List[Dict[str, Any]] = []
    after_close = undated = 0
    for o in rows:
        end = period_end(o.period, market_id, fy_end_mmdd)
        lead = _days(o.guidance_as_of, end) if end else None
        if lead is None:
            undated += 1
            continue
        if lead < 0:
            after_close += 1
            continue
        horizon = CORE_HORIZON_DAYS[core_cadence(o.period)]
        items.append({
            "period": o.period,
            "parameter": o.metric,
            "lead_days": lead,
            "horizon_days": horizon,
            "score": round(100.0 * min(1.0, lead / horizon), 1),
        })
    n = len(items)
    if not n:
        sentence = "No dated opening guidance yet."
    else:
        median = int(statistics.median(i["lead_days"] for i in items))
        sentence = f"Opening guidance came a median {median} days before the period ended, across {n} dated figure{'' if n == 1 else 's'}."
        if undated:
            sentence += f" {undated} closed figures have no guidance date."
    return _companion(
        "guidance_visibility",
        "Guidance Visibility",
        "How early in the period does management commit to a number?",
        "GCI Core §13.3 lead-time factor (a 0.8–1.1 multiplier on the delivery score in v2.4)",
        _mean([i["score"] for i in items]),
        n,
        sentence,
        {"horizon_days": dict(CORE_HORIZON_DAYS), "scale": "lead days ÷ period days, capped at 1"},
        items,
        undated=undated,
        after_period_end=after_close,
    )


def commitment_delivery(commitments: Sequence[Dict[str, Any]], *, as_of: str) -> Dict[str, Any]:
    """Accepted commitments scored as in GCI Core §10 — the Qual branch, standalone."""
    from app.services.gci_scoring import core_qual_branch

    qual = core_qual_branch(commitments, as_of=as_of)
    scored = [f for f in qual["families"] if f["low"] is not None]
    due = len(scored)
    if not qual["families"]:
        sentence = "No reviewed commitments on file."
    elif not due:
        sentence = "No reviewed commitments have fallen due yet."
    elif qual["qual_gci"] is None:
        sentence = (
            f"{due} commitments have fallen due; some outcomes are not yet confirmed, "
            f"so the reading is a range of {qual['qual_low']} to {qual['qual_high']}."
        )
    else:
        sentence = f"{due} commitments have fallen due; delivery reads {qual['qual_gci']} on a 0–100 scale."
    return _companion(
        "commitment_delivery",
        "Commitment Delivery",
        "Does management deliver dated non-financial commitments on time?",
        "GCI Core §17 Qual weight (20% of the v2.4 composite)",
        qual["qual_gci"],
        due,
        sentence,
        {"method": "GCI Core §10, §15.2, §16"},
        qual["families"],
        low=qual["qual_low"] if due >= COMPANION_MIN_ROWS else None,
        high=qual["qual_high"] if due >= COMPANION_MIN_ROWS else None,
    )


def _width(o: GuidanceOutcome) -> Optional[float]:
    """Range width: points for a rate, percent of the midpoint for an amount; None if unmeasurable."""
    from app.data.metric_catalog import metric_is_rate

    lo, hi = sorted((float(o.guided_low if o.guided_low is not None else o.guided_value),
                     float(o.guided_high if o.guided_high is not None else o.guided_value)))
    if metric_is_rate(o.metric):
        return hi - lo
    mid = abs((lo + hi) / 2)
    return None if mid == 0 else 100.0 * (hi - lo) / mid


def setting_reference(rows_by_company: Dict[str, Sequence[GuidanceOutcome]]) -> Dict[str, float]:
    """Median non-zero range width per metric across covered companies (three ranges or more)."""
    widths: Dict[str, List[float]] = defaultdict(list)
    for rows in rows_by_company.values():
        for o in closed_rows(rows):
            if o.bound:
                continue
            w = _width(o)
            if w:
                widths[o.metric].append(w)
    return {m: round(statistics.median(v), 4) for m, v in widths.items() if len(v) >= 3}


def _clearance(o: GuidanceOutcome) -> Optional[bool]:
    """True when the result cleared the favourable edge by more than the range is wide."""
    from app.data.metric_catalog import metric_is_rate

    direction = metric_direction(o.metric)
    side = (o.bound or "").strip().lower()
    if direction == "two_sided" and not side:
        return None
    lo, hi = sorted((float(o.guided_low if o.guided_low is not None else o.guided_value),
                     float(o.guided_high if o.guided_high is not None else o.guided_value)))
    actual = float(o.actual_value)
    up = direction != "lower" if not side else side == "floor"
    edge = (lo if side == "floor" else hi) if up else (hi if side == "ceiling" else lo)
    gap = actual - edge if up else edge - actual
    if gap <= 0:
        return False
    if hi > lo and not side:
        return gap > hi - lo
    margin = CLEARED_POINT_PP if metric_is_rate(o.metric) else CLEARED_POINT_SHARE * abs(edge)
    return gap > margin


def guidance_setting(rows: Sequence[GuidanceOutcome], *, reference: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """GAP-18: share of figures guided with an informative range that was not cleared by a wide margin."""
    ref = reference or {}
    items: List[Dict[str, Any]] = []
    for o in rows:
        w = None if o.bound else _width(o)
        typical = ref.get(o.metric)
        wide = bool(w and typical and w > WIDE_RANGE_MULTIPLE * typical)
        cleared = _clearance(o)
        items.append({
            "period": o.period,
            "parameter": o.metric,
            "width": None if w is None else round(w, 4),
            "typical_width": typical,
            "wide_range": wide,
            "cleared_by_wide_margin": bool(cleared),
        })
    n = len(items)
    wide = sum(1 for i in items if i["wide_range"])
    cleared = sum(1 for i in items if i["cleared_by_wide_margin"])
    flagged = sum(1 for i in items if i["wide_range"] or i["cleared_by_wide_margin"])
    if not n:
        sentence = "No closed guidance figures yet."
    elif not flagged:
        sentence = f"None of the {n} closed figures used an unusually wide range or was beaten by a wide margin."
    else:
        sentence = (
            f"Of {n} closed figure{'' if n == 1 else 's'}, {wide} used a range more than twice the typical width for that metric "
            f"across covered companies and {cleared} were beaten by more than the range's own width."
        )
    return _companion(
        "guidance_setting",
        "Guidance Setting",
        "Are ranges informative, or set wide or low enough to be easy to meet?",
        "Not in GCI v2.4: a wide range or a low floor scores as met (GAP-18)",
        round(100.0 * (n - flagged) / n, 1) if n else None,
        n,
        sentence,
        {
            "wide_range_multiple": WIDE_RANGE_MULTIPLE,
            "point_margin_pp": CLEARED_POINT_PP,
            "point_margin_share": CLEARED_POINT_SHARE,
            "reference": "median width per metric across covered companies, three ranges or more",
        },
        items,
        wide_ranges=wide,
        beaten_by_wide_margin=cleared,
    )


def growth_accuracy_pp(rows: Sequence[GuidanceOutcome]) -> Dict[str, Any]:
    """Growth figures read in percentage points outside the opening range (inside = 0)."""
    from app.data.metric_catalog import metric_is_growth

    items: List[Dict[str, Any]] = []
    for o in rows:
        if not metric_is_growth(o.metric):
            continue
        lo, hi = sorted((float(o.guided_low if o.guided_low is not None else o.guided_value),
                         float(o.guided_high if o.guided_high is not None else o.guided_value)))
        actual = float(o.actual_value)
        side = (o.bound or "").strip().lower()
        below = max(0.0, lo - actual) if side != "ceiling" else 0.0
        above = max(0.0, actual - hi) if side != "floor" else 0.0
        pp = below or above
        items.append({
            "period": o.period,
            "parameter": o.metric,
            "guided_low": lo,
            "guided_high": hi,
            "actual": actual,
            "pp_outside": round(pp, 2),
            "side": "below" if below else "above" if above else "inside",
            "score": round(max(0.0, 100.0 - GROWTH_POINTS_PER_PP * pp), 1),
        })
    n = len(items)
    if not n:
        sentence = "No closed growth guidance yet."
    else:
        inside = sum(1 for i in items if i["side"] == "inside")
        above = sum(1 for i in items if i["side"] == "above")
        below = sum(1 for i in items if i["side"] == "below")
        median = statistics.median(i["pp_outside"] for i in items)
        sentence = (
            f"Across {n} closed growth figure{'' if n == 1 else 's'}, {inside} landed inside the guided range, {above} above and "
            f"{below} below; the median distance outside the range was {_num(median)} percentage points."
        )
    return _companion(
        "growth_accuracy_pp",
        "Growth Accuracy",
        "How far, in percentage points, did reported growth land from the guided range?",
        "GCI v2.4 §9 relative deviation on growth (a 1-point beat on 1–3% guidance scores as a total miss)",
        _mean([i["score"] for i in items]),
        n,
        sentence,
        {"points_per_pp": GROWTH_POINTS_PER_PP, "band": "opening guidance"},
        items,
    )


_BIAS_TAGS = ("beat", "in_line", "miss", "outside_range")


def guidance_bias(rows: Sequence[GuidanceOutcome]) -> Dict[str, Any]:
    """Which side of the opening guidance results land on: 50 is the midpoint, above 50 the better side."""
    from app.services.gci_scoring import lab_resolve, lab_row_score, lab_tag

    resolved = lab_resolve({"method": "diffusion", "preset": GUIDANCE_BIAS_PRESET})
    items: List[Dict[str, Any]] = []
    for o in rows:
        lo, hi = sorted((float(o.guided_low if o.guided_low is not None else o.guided_value),
                         float(o.guided_high if o.guided_high is not None else o.guided_value)))
        actual = float(o.actual_value)
        scored = lab_row_score("diffusion", resolved["params"], o.metric, lo, hi, actual, bound=o.bound)
        items.append({
            "period": o.period,
            "parameter": o.metric,
            "guided_low": lo,
            "guided_high": hi,
            "actual": actual,
            "tag": lab_tag(o.metric, lo, hi, actual, o.bound),
            "score": scored["score"],
            "reason": scored["reason"],
        })
    counts = {t: sum(1 for i in items if i["tag"] == t) for t in _BIAS_TAGS}
    scores = [i["score"] for i in items if i["score"] is not None]
    n = len(items)
    value = _mean(scores)
    if not n:
        sentence = "No closed guidance figures yet."
    else:
        phrases = {
            "beat": "beat the opening guidance",
            "in_line": "landed inside the opening range",
            "miss": "missed the opening guidance",
            "outside_range": "fell outside a two-sided range",
        }
        parts = [f"{counts[t]} {phrases[t]}" for t in _BIAS_TAGS if counts[t]]
        sentence = f"Of {n} closed figure{'' if n == 1 else 's'}, {_join(parts)}."
        if value is not None and len(scores) >= COMPANION_MIN_ROWS:
            sentence += f" Average reading {_num(value)}, where 50 is the guided midpoint and above 50 the better side."
    return _companion(
        "guidance_bias",
        "Guidance Bias",
        "Do results land on the better or the worse side of the guided midpoint?",
        "Proposed 50-centred headline (v2.5 Diffusion note); a signed level pays for guiding low, so direction is read here",
        value,
        len(scores),
        sentence,
        {
            "formula": "50 + 50 × clamp(signed deviation from the opening midpoint ÷ scale, −1, 1)",
            "method": resolved["method"],
            "preset": resolved["preset"],
            **resolved["params"],
            "tags": "against the range as guided; two-sided metrics read in range or outside range",
        },
        items,
        tags=counts,
    )


def guidance_continuity(outcomes: Sequence[GuidanceOutcome]) -> Dict[str, Any]:
    """Share of guided metrics that were re-guided in the next closed period (drops listed)."""
    from app.services.changes import sort_periods

    # All non-unmapped rows that carried a guide (including dropped) for continuity.
    guided = [o for o in outcomes if not o.unmapped and (o.guided_low is not None or o.guided_value is not None)]
    by_metric: Dict[str, List[GuidanceOutcome]] = defaultdict(list)
    for o in guided:
        by_metric[o.metric].append(o)
    items: List[Dict[str, Any]] = []
    drops: List[Dict[str, Any]] = []
    pairs = re_guided = 0
    for metric, rows in sorted(by_metric.items()):
        order = {p: i for i, p in enumerate(sort_periods([o.period for o in rows]))}
        rows = sorted(rows, key=lambda o: order[o.period])
        for prev, cur in zip(rows, rows[1:]):
            pairs += 1
            if cur.dropped:
                drops.append({"parameter": metric, "from_period": prev.period, "to_period": cur.period, "kind": "dropped"})
                items.append({"parameter": metric, "from_period": prev.period, "to_period": cur.period, "re_guided": False})
                continue
            re_guided += 1
            items.append({"parameter": metric, "from_period": prev.period, "to_period": cur.period, "re_guided": True})
        # Last period with no successor among closed outcomes: if dropped, already counted; if prior year had guide
        # and this metric vanishes from later periods of the company, flag as silent stop when periods exist after.
        periods_all = sort_periods(list({o.period for o in outcomes if not o.unmapped}))
        if rows and periods_all:
            last = rows[-1]
            last_i = order.get(last.period)
            later = [p for p in periods_all if order.get(p, -1) > (last_i if last_i is not None else -1)]
            # If other metrics have later periods but this metric stops: continuity break
            if later and not last.dropped:
                # metric absent in later periods
                later_metrics = {o.metric for o in outcomes if o.period in later and not o.unmapped}
                if metric not in later_metrics:
                    drops.append({"parameter": metric, "from_period": last.period, "to_period": later[0], "kind": "silent_stop"})
                    pairs += 1
                    items.append({"parameter": metric, "from_period": last.period, "to_period": later[0], "re_guided": False})
    n = pairs
    value = round(100.0 * re_guided / n, 1) if n else None
    if not n:
        sentence = "Not enough consecutive guided periods to read continuity."
    elif not drops:
        sentence = f"Every guided metric that had a next period was re-guided ({re_guided} of {n})."
    else:
        sentence = (
            f"{re_guided} of {n} guided metric-period steps were re-guided; "
            f"{len(drops)} drop or silent stop{'' if len(drops) == 1 else 's'}."
        )
    return _companion(
        "guidance_continuity",
        "Guidance Continuity",
        "Was guidance carried forward, or was a metric dropped?",
        "Not in GCI: silence and withdrawals are coverage and flags, not a delivery miss",
        value,
        n,
        sentence,
        {"pair_rule": "same metric across consecutive guided periods; silent_stop when later periods exist without the metric"},
        items,
        drops=drops,
        re_guided=re_guided,
    )


# Compound "issue still there?" gates (desk tells). Diagnosis only — never moves GCI.
_DIAG_HIGH_GCI = 70.0
_DIAG_LOW_GCI = 55.0
_DIAG_EXCEEDED_SHARE = 0.4
_DIAG_MET_SHARE = 0.5
_DIAG_MISSED_SHARE = 0.4
_DIAG_BIAS_HIGH = 60.0
_DIAG_BIAS_LOW = 40.0


def integrity_diagnosis(
    outcomes: Sequence[GuidanceOutcome],
    *,
    coverage_status: Optional[str] = None,
    coverage_reason: Optional[str] = None,
    audit_flags: Optional[Sequence[str]] = None,
    commitments: Sequence[Dict[str, Any]] = (),
    setting_ref: Optional[Dict[str, float]] = None,
    market_id: str = "IN",
    fy_end_mmdd: Optional[str] = None,
    as_of: str = "",
    gci: Optional[float] = None,
    unscored_basis_n: int = 0,
) -> Dict[str, Any]:
    """Desk checklist: map Integrity stack fields to problem patterns (A1–F9). Never moves GCI.

    Compound tells require the full conjunction (high/low GCI + label shares + Bias/Setting),
    so a single companion reading alone does not fire sandbag / empty-range / over-promise.
    """
    rows = closed_rows(outcomes)
    flags = set(audit_flags or [])
    if coverage_status and coverage_status != "scored":
        return {
            "status": "coverage",
            "patterns": [
                {
                    "id": "F9" if coverage_status == "no_quantified_guidance" else "coverage",
                    "label": "No scored delivery record",
                    "detail": coverage_reason or coverage_status,
                }
            ],
            "note": "Coverage is not a miss. Integrity level is null until dual-cited closed rows exist.",
            "part_of_gci": False,
            "gci": gci,
        }

    bias = guidance_bias(rows)
    setting = guidance_setting(rows, reference=setting_ref or {})
    rev = revision_discipline(rows)
    cont = guidance_continuity(outcomes)
    div = divergences(rows)
    profile = guidance_profile(outcomes, market_id=market_id)
    patterns: List[Dict[str, Any]] = []

    labels = [classify_outcome(o) for o in rows]
    n = len(labels)
    exceeded_n = labels.count(OutcomeLabel.EXCEEDED)
    met_n = labels.count(OutcomeLabel.MET)
    missed_n = labels.count(OutcomeLabel.MISSED)
    exceeded_share = (exceeded_n / n) if n else 0.0
    met_share = (met_n / n) if n else 0.0
    missed_share = (missed_n / n) if n else 0.0

    bias_val = bias.get("value")
    results_label = (profile.get("results_vs_range") or {}).get("label")
    cleared = int(setting.get("beaten_by_wide_margin") or 0)
    wide = int(setting.get("wide_ranges") or 0)
    high_gci = gci is not None and gci >= _DIAG_HIGH_GCI
    low_gci = gci is not None and gci < _DIAG_LOW_GCI

    # A1 — sandbag / reputation theatre: high GCI + many exceeds + Bias high + Setting clearance or usually_above
    if (
        high_gci
        and exceeded_share >= _DIAG_EXCEEDED_SHARE
        and bias_val is not None
        and bias_val >= _DIAG_BIAS_HIGH
        and (cleared > 0 or results_label == "usually_above")
    ):
        patterns.append(
            {
                "id": "A1",
                "label": "Sandbag / reputation theatre pattern",
                "detail": bias.get("sentence"),
            }
        )

    # A3 — empty / wide ranges: high GCI + mostly met + Setting wide
    if high_gci and met_share >= _DIAG_MET_SHARE and wide > 0:
        patterns.append(
            {
                "id": "A3",
                "label": "Empty / wide ranges",
                "detail": setting.get("sentence"),
            }
        )

    # A2 — over-promise: low GCI + many misses + Bias low
    if (
        low_gci
        and missed_share >= _DIAG_MISSED_SHARE
        and bias_val is not None
        and bias_val <= _DIAG_BIAS_LOW
    ):
        patterns.append(
            {
                "id": "A2",
                "label": "Over-promise pattern",
                "detail": bias.get("sentence"),
            }
        )

    if (rev.get("left_prior_range_count") or 0) > 0 or (
        profile.get("in_year_revisions", {}).get("label") == "walk_down"
    ):
        patterns.append({"id": "B1", "label": "Walk-down pattern", "detail": rev.get("sentence")})
    if profile.get("in_year_revisions", {}).get("label") == "walk_up":
        patterns.append({"id": "B2", "label": "Walk-up pattern", "detail": rev.get("sentence")})
    if "guidance_withdrawal" in flags or (cont.get("drops") or []):
        patterns.append({"id": "B3", "label": "Withdrawal / continuity break", "detail": cont.get("sentence")})
    if "definition_shift" in flags:
        patterns.append({"id": "C1", "label": "Definition shift (analyst flag)", "detail": "definition_shift flag set"})
    if unscored_basis_n > 0:
        patterns.append(
            {
                "id": "C2",
                "label": "Basis / unit mismatch (unscored)",
                "detail": f"{unscored_basis_n} row(s) excluded for basis, unit, or scope mismatch",
            }
        )
    if "restatement" in flags:
        patterns.append({"id": "C4", "label": "Restatement (analyst flag)", "detail": "restatement flag set"})
    if div:
        patterns.append({"id": "F6", "label": "Cross-metric divergence", "detail": f"{len(div)} period(s)"})
    metrics = {o.metric for o in rows}
    if len(metrics) == 1 and len(rows) >= 2:
        patterns.append({"id": "A5", "label": "Thin metric set (possible cherry-pick)", "detail": next(iter(metrics))})

    return {
        "status": "scored",
        "patterns": patterns,
        "gci": gci,
        "label_shares": {
            "n": n,
            "exceeded": exceeded_n,
            "met": met_n,
            "missed": missed_n,
            "exceeded_share": round(exceeded_share, 3),
            "met_share": round(met_share, 3),
            "missed_share": round(missed_share, 3),
        },
        "companions": {
            "guidance_bias": {"value": bias.get("value"), "sentence": bias.get("sentence")},
            "guidance_setting": {
                "value": setting.get("value"),
                "wide_ranges": setting.get("wide_ranges"),
                "beaten_by_wide_margin": setting.get("beaten_by_wide_margin"),
                "sentence": setting.get("sentence"),
            },
            "revision_discipline": {
                "value": rev.get("value"),
                "left_prior_range_count": rev.get("left_prior_range_count"),
                "sentence": rev.get("sentence"),
            },
            "guidance_continuity": {
                "value": cont.get("value"),
                "drops": cont.get("drops"),
                "sentence": cont.get("sentence"),
            },
        },
        "audit_flags": sorted(flags),
        "divergences_n": len(div),
        "unscored_basis_n": unscored_basis_n,
        "as_of": as_of,
        "fy_end_mmdd": fy_end_mmdd,
        "part_of_gci": False,
        "note": "Integrity diagnosis reads the stack beside GCI Verity. It never moves the headline.",
    }


def companion_indexes(
    outcomes: Sequence[GuidanceOutcome],
    *,
    market_id: str = "IN",
    fy_end_mmdd: Optional[str] = None,
    commitments: Sequence[Dict[str, Any]] = (),
    as_of: str,
    setting_ref: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    rows = closed_rows(outcomes)
    indexes = [
        revision_discipline(rows),
        guidance_visibility(rows, market_id=market_id, fy_end_mmdd=fy_end_mmdd),
        commitment_delivery(commitments, as_of=as_of),
        guidance_setting(rows, reference=setting_ref),
        growth_accuracy_pp(rows),
        guidance_bias(rows),
        guidance_continuity(outcomes),
    ]
    return {
        "as_of": as_of,
        "closed_figures": len(rows),
        "indexes": indexes,
        "note": (
            "Companion indexes measure what the GCI should not blend into a delivery score. "
            "Preview: not ranked and not part of any published GCI. Integrity Stack includes Continuity."
        ),
    }


# ── Record diagnostics (GAP-19, GAP-20, GAP-21) ─────────────────────────────


def guidance_diagnostics(
    outcomes: Sequence[GuidanceOutcome],
    *,
    commitments: Sequence[Dict[str, Any]] = (),
) -> Dict[str, Any]:
    """Withdrawals, reinstatements, deadline extensions, basis switches and thin history.

    Shown beside the score; none of them moves it.
    """
    from app.data.metric_catalog import normalize_basis
    from app.services.changes import sort_periods
    from app.services.gci_scoring import CORE_THIN_HISTORY_PERIODS

    by_metric: Dict[str, List[GuidanceOutcome]] = defaultdict(list)
    for o in outcomes:
        by_metric[o.metric].append(o)
    withdrawals: List[Dict[str, Any]] = []
    reinstatements: List[Dict[str, Any]] = []
    basis_switches: List[Dict[str, Any]] = []
    for metric, rows in sorted(by_metric.items()):
        order = {p: i for i, p in enumerate(sort_periods([o.period for o in rows]))}
        rows = sorted(rows, key=lambda o: order[o.period])
        dropped_at: Optional[str] = None
        last_basis: Optional[Tuple[str, str]] = None
        for o in rows:
            if o.dropped:
                withdrawals.append({"parameter": metric, "period": o.period, "source_url": o.guidance_source_url})
                dropped_at = o.period
                continue
            if dropped_at:
                reinstatements.append({"parameter": metric, "withdrawn": dropped_at, "reinstated": o.period})
                dropped_at = None
            basis = normalize_basis(o.reporting_basis)
            if basis and last_basis and last_basis[1] != basis:
                basis_switches.append({
                    "parameter": metric,
                    "from_period": last_basis[0],
                    "from_basis": last_basis[1],
                    "to_period": o.period,
                    "to_basis": basis,
                })
            if basis:
                last_basis = (o.period, basis)

    extensions: List[Dict[str, Any]] = []
    accepted = [c for c in commitments if c.get("review_status") == "accepted"]
    for old in accepted:
        if old.get("state") != "superseded":
            continue
        key = (old.get("type"), str(old.get("subject") or "").strip().lower())
        for new in accepted:
            if new is old or (new.get("type"), str(new.get("subject") or "").strip().lower()) != key:
                continue
            if str(new.get("due_date") or "") > str(old.get("due_date") or "") and str(new.get("as_of") or "") >= str(old.get("as_of") or ""):
                extensions.append({
                    "commitment_id": old.get("id"),
                    "replaced_by": new.get("id"),
                    "subject": old.get("subject"),
                    "old_deadline": old.get("due_date"),
                    "new_deadline": new.get("due_date"),
                })
                break

    rows = closed_rows(outcomes)
    periods = len({o.period for o in rows})
    per_param: Dict[str, int] = defaultdict(int)
    for o in rows:
        per_param[o.metric] += 1
    thin = periods < CORE_THIN_HISTORY_PERIODS
    return {
        "withdrawals": withdrawals,
        "reinstatements": reinstatements,
        "deadline_extensions": extensions,
        "basis_switches": basis_switches,
        "thin_history": {
            "closed_periods": periods,
            "threshold": CORE_THIN_HISTORY_PERIODS,
            "thin": thin,
            "single_family_parameters": sorted(m for m, n in per_param.items() if n == 1),
            "policy": (
                "Fewer closed periods than the threshold: the level is shown with THIN_HISTORY and its "
                "confidence tier, and is never ranked. A growth miss on a low base is read against the "
                "delivery ruleset's points floor and the Growth Accuracy index."
            ),
        },
        "note": "Diagnostics are shown beside the score and never move it.",
    }


def guidance_profile(outcomes: Sequence[GuidanceOutcome], *, market_id: str = "IN") -> Dict[str, Any]:
    rows = closed_rows(outcomes)
    return {
        "closed_figures": len(rows),
        "min_for_label": MIN_PROFILE_ROWS,
        "results_vs_range": results_vs_range(rows),
        "in_year_revisions": in_year_revisions(rows),
        "lead_time": lead_time(rows, market_id=market_id),
        "divergences": divergences(rows),
        "note": "Describes the delivery record. Not part of the GCI.",
    }


# ── Management dossier (descriptive; never feeds GCI) ───────────────────────

#: Key board / KMP seats shown even when no attributed figures yet.
KEY_DIRECTOR_POSITIONS = ("ceo", "cfo", "md", "chair")

#: Position → parameters used for member weight and group blend. Never feeds GCI.
POSITION_CATALOG: Dict[str, Dict[str, Any]] = {
    "ceo": {
        "label": "Chief Executive Officer",
        "short": "CEO",
        "group_weight": 1.0,
        "guidance_authority": 1.0,
        "sets_guidance": True,
        "board_role": True,
        "kmp": True,
    },
    "md": {
        "label": "Managing Director",
        "short": "MD",
        "group_weight": 1.0,
        "guidance_authority": 1.0,
        "sets_guidance": True,
        "board_role": True,
        "kmp": True,
    },
    "cfo": {
        "label": "Chief Financial Officer",
        "short": "CFO",
        "group_weight": 0.9,
        "guidance_authority": 0.95,
        "sets_guidance": True,
        "board_role": False,
        "kmp": True,
    },
    "coo": {
        "label": "Chief Operating Officer",
        "short": "COO",
        "group_weight": 0.7,
        "guidance_authority": 0.7,
        "sets_guidance": True,
        "board_role": False,
        "kmp": True,
    },
    "cto": {
        "label": "Chief Technology Officer",
        "short": "CTO",
        "group_weight": 0.5,
        "guidance_authority": 0.5,
        "sets_guidance": True,
        "board_role": False,
        "kmp": True,
    },
    "chair": {
        "label": "Chairperson",
        "short": "Chair",
        "group_weight": 0.6,
        "guidance_authority": 0.4,
        "sets_guidance": False,
        "board_role": True,
        "kmp": False,
    },
    "wtd": {
        "label": "Whole-time Director",
        "short": "WTD",
        "group_weight": 0.55,
        "guidance_authority": 0.55,
        "sets_guidance": True,
        "board_role": True,
        "kmp": True,
    },
    "independent_director": {
        "label": "Independent Director",
        "short": "ID",
        "group_weight": 0.25,
        "guidance_authority": 0.15,
        "sets_guidance": False,
        "board_role": True,
        "kmp": False,
    },
    "management": {
        "label": "Management (unspecified)",
        "short": "Management",
        "group_weight": 0.4,
        "guidance_authority": 0.5,
        "sets_guidance": True,
        "board_role": False,
        "kmp": False,
    },
    "other": {
        "label": "Other officer",
        "short": "Other",
        "group_weight": 0.35,
        "guidance_authority": 0.35,
        "sets_guidance": True,
        "board_role": False,
        "kmp": False,
    },
}

_POSITION_ALIASES: Tuple[Tuple[str, str], ...] = (
    ("CHIEF EXECUTIVE OFFICER", "ceo"),
    ("CHIEF EXECUTIVE", "ceo"),
    ("MANAGING DIRECTOR", "md"),
    ("CHIEF FINANCIAL OFFICER", "cfo"),
    ("CHIEF FINANCIAL", "cfo"),
    ("CHIEF OPERATING OFFICER", "coo"),
    ("CHIEF OPERATING", "coo"),
    ("CHIEF TECHNOLOGY OFFICER", "cto"),
    ("CHIEF TECHNOLOGY", "cto"),
    ("WHOLE-TIME DIRECTOR", "wtd"),
    ("WHOLE TIME DIRECTOR", "wtd"),
    ("INDEPENDENT DIRECTOR", "independent_director"),
    ("NON-EXECUTIVE CHAIRMAN", "chair"),
    ("NON EXECUTIVE CHAIRMAN", "chair"),
    ("CHAIRPERSON", "chair"),
    ("CHAIRMAN", "chair"),
    ("CHAIR", "chair"),
    ("CEO", "ceo"),
    ("CFO", "cfo"),
    ("COO", "coo"),
    ("CTO", "cto"),
    ("WTD", "wtd"),
    ("MD", "md"),
)


def _match_position_id(upper: str) -> Optional[str]:
    for alias, pid in _POSITION_ALIASES:
        if alias == upper or alias in upper:
            return pid
    if upper in ("MANAGEMENT", "MGMT", "IR", "SPOKEPERSON", "SPOKESPERSON"):
        return "management"
    return None


def parse_speaker(raw: Optional[str]) -> Dict[str, Any]:
    """Split a transcript speaker string into name + catalogued position."""
    text = (raw or "").strip()
    if not text:
        cat = POSITION_CATALOG["management"]
        return {
            "raw": "",
            "name": None,
            "position_id": "management",
            "position": cat["short"],
            "position_label": cat["label"],
        }

    upper = text.upper()
    pid = _match_position_id(upper)
    name: Optional[str] = None

    if pid:
        # "Salil Parekh, CEO" / "CEO: Salil Parekh" / "Salil Parekh - Chief Executive Officer"
        stripped = text
        for alias, alias_pid in _POSITION_ALIASES:
            if alias_pid != pid:
                continue
            for sep in (",", " - ", " – ", ":", "|"):
                pattern = re.compile(
                    rf"^\s*{re.escape(alias)}\s*{re.escape(sep)}\s*(.+)$",
                    re.IGNORECASE,
                )
                m = pattern.match(text)
                if m:
                    stripped = m.group(1).strip()
                    break
                pattern = re.compile(
                    rf"^(.+?)\s*{re.escape(sep)}\s*{re.escape(alias)}\s*$",
                    re.IGNORECASE,
                )
                m = pattern.match(text)
                if m:
                    stripped = m.group(1).strip()
                    break
            else:
                continue
            break
        if stripped.upper() != upper and stripped.upper() not in {a for a, _ in _POSITION_ALIASES}:
            # Drop leftover role tokens from the name side.
            cleaned = stripped
            for alias, alias_pid in _POSITION_ALIASES:
                if alias_pid == pid:
                    cleaned = re.sub(re.escape(alias), "", cleaned, flags=re.IGNORECASE).strip(" ,:-|")
            name = cleaned or None
        elif pid and upper in {a for a, p in _POSITION_ALIASES if p == pid}:
            name = None
        elif not any(a == upper for a, _ in _POSITION_ALIASES) and pid == "other":
            name = text
    else:
        pid = "other"
        name = text

    cat = POSITION_CATALOG[pid]
    return {
        "raw": text,
        "name": name,
        "position_id": pid,
        "position": cat["short"],
        "position_label": cat["label"],
    }


def _speaker_key(raw: Optional[str]) -> str:
    parsed = parse_speaker(raw)
    if parsed["name"]:
        return f"{parsed['name']} ({parsed['position']})"
    return str(parsed["position"])


def _position_parameters(position_id: str) -> Dict[str, Any]:
    cat = POSITION_CATALOG.get(position_id) or POSITION_CATALOG["other"]
    return {
        "position_id": position_id,
        "position": cat["short"],
        "position_label": cat["label"],
        "group_weight": cat["group_weight"],
        "guidance_authority": cat["guidance_authority"],
        "sets_guidance": cat["sets_guidance"],
        "board_role": cat["board_role"],
        "kmp": cat["kmp"],
    }


def _member_delivery_score(rows: Sequence[GuidanceOutcome]) -> Optional[float]:
    """Mean single-period delivery score for attributed closed figures. Not a published GCI."""
    from app.services.gci_scoring import outcome_score

    scores = [outcome_score(o) for o in rows]
    usable = [s for s in scores if s is not None]
    if not usable:
        return None
    return round(sum(usable) / len(usable), 1)


def speaker_records(outcomes: Sequence[GuidanceOutcome]) -> List[Dict[str, Any]]:
    """Closed dual-cited figures grouped by director name + position. Descriptive only."""
    from app.services.changes import sort_periods

    buckets: Dict[Tuple[str, str, Optional[str]], List[GuidanceOutcome]] = defaultdict(list)
    for o in closed_rows(outcomes):
        parsed = parse_speaker(o.speaker)
        key = (parsed["position_id"], parsed["position"], parsed["name"])
        buckets[key].append(o)

    records: List[Dict[str, Any]] = []
    for (position_id, position, name), rows in sorted(
        buckets.items(), key=lambda kv: (-len(kv[1]), kv[0][1], kv[0][2] or "")
    ):
        labels = [classify_outcome(o) for o in rows]
        exceeded = labels.count(OutcomeLabel.EXCEEDED)
        met = labels.count(OutcomeLabel.MET)
        missed = labels.count(OutcomeLabel.MISSED)
        periods = sort_periods(list({o.period for o in rows}))
        metrics = sorted({o.metric for o in rows})
        n = len(rows)
        delivered = exceeded + met
        params = _position_parameters(position_id)
        member_score = _member_delivery_score(rows)
        display = f"{name} ({position})" if name else position
        if n == 1:
            side = "met or beat" if delivered else "missed"
            sentence = f"Under {display}: the one closed figure {side} guidance."
        else:
            sentence = (
                f"Under {display}: met or beat in {delivered} of {n} closed figures"
                f"{f'; missed {missed}' if missed else ''}."
            )
            if periods:
                sentence += f" Coverage spans {periods[0]}–{periods[-1]}."
        if member_score is not None:
            sentence += f" Member delivery reading {member_score}."
        records.append(
            {
                "speaker": display,
                "name": name,
                "position_id": position_id,
                "position": position,
                "position_label": params["position_label"],
                "parameters": params,
                "member_score": member_score,
                "closed_figures": n,
                "exceeded": exceeded,
                "met": met,
                "missed": missed,
                "met_or_beat_share": round(100.0 * delivered / n, 1) if n else None,
                "periods": periods,
                "metrics": metrics,
                "sentence": sentence,
                "attributed": True,
                "part_of_gci": False,
            }
        )
    return records


def director_group_score(members: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Weighted blend of member delivery readings by position group_weight × evidence count."""
    scored = [m for m in members if m.get("member_score") is not None and m.get("attributed")]
    if not scored:
        return {
            "group_score": None,
            "members_scored": 0,
            "weight_sum": 0.0,
            "sentence": "No attributed closed figures yet to form a directors group reading.",
            "part_of_gci": False,
            "note": "Directors group reading describes attributed delivery. It never moves the published GCI.",
        }
    weight_sum = 0.0
    accum = 0.0
    for m in scored:
        w = float((m.get("parameters") or {}).get("group_weight") or 0.35) * max(
            1, int(m.get("closed_figures") or 1)
        )
        weight_sum += w
        accum += w * float(m["member_score"])
    value = round(accum / weight_sum, 1) if weight_sum else None
    return {
        "group_score": value,
        "members_scored": len(scored),
        "weight_sum": round(weight_sum, 2),
        "sentence": (
            f"Directors group delivery reading {value} across {len(scored)} attributed "
            f"seat{'' if len(scored) == 1 else 's'}, weighted by position and closed figures."
            if value is not None
            else "No directors group reading yet."
        ),
        "part_of_gci": False,
        "note": "Directors group reading describes attributed delivery. It never moves the published GCI.",
    }


def key_director_roster(members: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Full key-seat roster: attributed members plus empty CEO/CFO/MD/Chair slots."""
    by_position: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for m in members:
        by_position[str(m.get("position_id") or "other")].append(m)

    roster: List[Dict[str, Any]] = list(members)

    for pid in KEY_DIRECTOR_POSITIONS:
        if by_position.get(pid):
            continue
        params = _position_parameters(pid)
        roster.append(
            {
                "speaker": params["position"],
                "name": None,
                "position_id": pid,
                "position": params["position"],
                "position_label": params["position_label"],
                "parameters": params,
                "member_score": None,
                "closed_figures": 0,
                "exceeded": 0,
                "met": 0,
                "missed": 0,
                "met_or_beat_share": None,
                "periods": [],
                "metrics": [],
                "sentence": (
                    f"No closed guidance figures are attributed to the {params['position_label']} yet."
                ),
                "attributed": False,
                "part_of_gci": False,
            }
        )

    def _roster_sort(m: Dict[str, Any]) -> Tuple[Any, ...]:
        pid = str(m.get("position_id") or "other")
        try:
            seat_rank = list(KEY_DIRECTOR_POSITIONS).index(pid)
        except ValueError:
            seat_rank = 99
        return (
            0 if m.get("attributed") else 1,
            seat_rank,
            -float((m.get("parameters") or {}).get("group_weight") or 0),
            str(m.get("speaker") or ""),
        )

    return sorted(roster, key=_roster_sort)


def _delivery_timeline(rows: Sequence[GuidanceOutcome]) -> List[Dict[str, Any]]:
    from app.services.changes import sort_periods

    by_period: Dict[str, List[OutcomeLabel]] = defaultdict(list)
    for o in rows:
        by_period[o.period].append(classify_outcome(o))
    out: List[Dict[str, Any]] = []
    for period in sort_periods(list(by_period)):
        labels = by_period[period]
        out.append(
            {
                "period": period,
                "exceeded": labels.count(OutcomeLabel.EXCEEDED),
                "met": labels.count(OutcomeLabel.MET),
                "missed": labels.count(OutcomeLabel.MISSED),
                "closed": len(labels),
            }
        )
    return out


def _surprise_series(rows: Sequence[GuidanceOutcome]) -> List[Dict[str, Any]]:
    from app.services.changes import sort_periods

    items: List[Dict[str, Any]] = []
    for o in rows:
        s = normalized_surprise(o)
        if s is None:
            continue
        items.append(
            {
                "period": o.period,
                "parameter": o.metric,
                "speaker": _speaker_key(o.speaker),
                "surprise": round(s, 3),
                "label": classify_outcome(o).value,
            }
        )
    order = {p: i for i, p in enumerate(sort_periods(list({i["period"] for i in items})))}
    return sorted(items, key=lambda i: (order.get(i["period"], 0), i["parameter"]))


def _metric_delivery(rows: Sequence[GuidanceOutcome]) -> List[Dict[str, Any]]:
    by_metric: Dict[str, List[OutcomeLabel]] = defaultdict(list)
    for o in rows:
        by_metric[o.metric].append(classify_outcome(o))
    out: List[Dict[str, Any]] = []
    for metric, labels in sorted(by_metric.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        n = len(labels)
        exceeded = labels.count(OutcomeLabel.EXCEEDED)
        met = labels.count(OutcomeLabel.MET)
        missed = labels.count(OutcomeLabel.MISSED)
        out.append(
            {
                "parameter": metric,
                "closed_figures": n,
                "exceeded": exceeded,
                "met": met,
                "missed": missed,
                "met_or_beat_share": round(100.0 * (exceeded + met) / n, 1) if n else None,
            }
        )
    return out


def management_dossier(
    outcomes: Sequence[GuidanceOutcome],
    *,
    market_id: str = "IN",
    fy_end_mmdd: Optional[str] = None,
    commitments: Sequence[Dict[str, Any]] = (),
    as_of: str,
    setting_ref: Optional[Dict[str, float]] = None,
    audit_flags: Optional[Sequence[str]] = None,
    coverage_status: Optional[str] = None,
    coverage_reason: Optional[str] = None,
    gci: Optional[float] = None,
) -> Dict[str, Any]:
    """Full management-record payload for the Stock Management Dossier page.

    Companions, speaker slices, charts, and diagnosis describe the record.
    Nothing here feeds ``compute_company_gci`` (``test_management_dossier_does_not_move_gci``).
    """
    rows = closed_rows(outcomes)
    profile = guidance_profile(outcomes, market_id=market_id)
    companions = companion_indexes(
        outcomes,
        market_id=market_id,
        fy_end_mmdd=fy_end_mmdd,
        commitments=commitments,
        as_of=as_of,
        setting_ref=setting_ref,
    )
    diagnosis = integrity_diagnosis(
        outcomes,
        coverage_status=coverage_status,
        coverage_reason=coverage_reason,
        audit_flags=audit_flags,
        commitments=commitments,
        setting_ref=setting_ref,
        market_id=market_id,
        fy_end_mmdd=fy_end_mmdd,
        as_of=as_of,
        gci=gci,
    )
    labels = [classify_outcome(o) for o in rows]
    delivery_mix = {
        "exceeded": labels.count(OutcomeLabel.EXCEEDED),
        "met": labels.count(OutcomeLabel.MET),
        "missed": labels.count(OutcomeLabel.MISSED),
        "closed": len(labels),
    }
    members = speaker_records(outcomes)
    directors = key_director_roster(members)
    group = director_group_score(members)
    return {
        "as_of": as_of,
        "closed_figures": len(rows),
        "gci": gci,
        "part_of_gci": False,
        "note": (
            "Management dossier describes who set guidance and how the record reads "
            "beside the published GCI. Director member and group readings, companion indexes, "
            "and patterns never move the headline."
        ),
        "speakers": members,
        "directors": directors,
        "directors_group": group,
        "delivery_mix": delivery_mix,
        "profile": profile,
        "companions": companions,
        "diagnostics": guidance_diagnostics(outcomes, commitments=commitments),
        "integrity_diagnosis": diagnosis,
        "charts": {
            "delivery_timeline": _delivery_timeline(rows),
            "surprise_series": _surprise_series(rows),
            "metric_delivery": _metric_delivery(rows),
            "companion_bars": [
                {
                    "id": ix["id"],
                    "name": ix["name"],
                    "value": ix.get("value"),
                    "rows": ix.get("rows"),
                }
                for ix in companions.get("indexes") or []
            ],
            "member_scores": [
                {
                    "label": m["speaker"],
                    "value": m.get("member_score"),
                    "position": m.get("position"),
                    "group_weight": (m.get("parameters") or {}).get("group_weight"),
                }
                for m in directors
                if m.get("member_score") is not None
            ],
            "revision_direction": {
                "toward_weaker": (profile.get("in_year_revisions") or {}).get("toward_weaker") or 0,
                "toward_stronger": (profile.get("in_year_revisions") or {}).get("toward_stronger") or 0,
                "revised": (profile.get("in_year_revisions") or {}).get("revised") or 0,
                "closed": len(rows),
            },
            "results_vs_range": {
                "above": (profile.get("results_vs_range") or {}).get("above") or 0,
                "inside": (profile.get("results_vs_range") or {}).get("inside") or 0,
                "below": (profile.get("results_vs_range") or {}).get("below") or 0,
            },
        },
    }
