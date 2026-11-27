"""GCI-Relevance Identification Layer (GRIL) — pure rules.

Extraction pulls a number; GRIL decides whether that number matters to GCI.
A statement is GCI-Relevant iff it moves, or will move, a return or margin
formula component. Spec: CiteAlpha GRIL Consolidated Specification v2.0.

Does not write scores. Published GCI still requires dual citation and Core/v4
gates. Own the classify step; metric formula metadata lives on
``metric_catalog``. Commitments that are personal or governance stay on the
Commitment Record and never enter Qual or published GCI.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

RELEVANCE_DIRECT = "direct"
RELEVANCE_INDIRECT = "indirect"
RELEVANCE_CONDITIONAL = "conditional"
RELEVANCE_NON_RELEVANT = "non_relevant"

RELEVANCE_CLASSES = (
    RELEVANCE_DIRECT,
    RELEVANCE_INDIRECT,
    RELEVANCE_CONDITIONAL,
    RELEVANCE_NON_RELEVANT,
)

REASON_NO_NUMERIC = "no_numeric_value"
REASON_NO_PERIOD = "no_period"
REASON_NARRATIVE_ONLY = "narrative_only"
REASON_NOT_IN_TAXONOMY = "not_in_taxonomy"
REASON_PRIVATE_ISSUER = "private_issuer"
REASON_PERSONAL_THREAD = "personal_thread"
REASON_GOVERNANCE_TRACK = "governance_track"

PART_NUMERATOR = "numerator"
PART_DENOMINATOR = "denominator"
PART_MULTIPLIER = "multiplier"
PART_DIVIDER = "divider"
PARTS = (PART_NUMERATOR, PART_DENOMINATOR, PART_MULTIPLIER, PART_DIVIDER)

#: Family → default formula part and relevance class when a metric has no override.
_FAMILY_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "growth": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Revenue_t = Revenue_{t-1} × (1 + g)"],
    },
    "margin": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Margin = Profit / Revenue"],
    },
    "volume": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Revenue = Price × Volume"],
    },
    "capital": {
        "part": PART_DENOMINATOR,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["ROC = NOPAT / Capital Employed"],
    },
    "level": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Level enters earnings or EPS directly"],
    },
    "sector": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Sector ratio guided as a delivery metric"],
    },
}

#: Per-metric overrides (GRIL formula map + POC rulings).
_METRIC_OVERRIDES: Dict[str, Dict[str, Any]] = {
    "capex_guidance": {
        "part": PART_DENOMINATOR,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["ROC = NOPAT / Capital Employed", "Depreciation and interest rise with lag"],
    },
    "capex_usd_mn": {
        "part": PART_DENOMINATOR,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["ROC = NOPAT / Capital Employed"],
    },
    "wc_days": {
        "part": PART_DIVIDER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["FCF = OCF − ΔNWC − Capex"],
    },
    "fcf_guidance": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["FCF is a cash numerator"],
    },
    "fcf_usd_mn": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["FCF is a cash numerator"],
    },
    "eps_diluted_usd": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["EPS = Net Profit / Shares Outstanding"],
    },
    "eps_adjusted_usd": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["EPS = Net Profit / Shares Outstanding"],
    },
    "utilization_pct": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Revenue and operating leverage scale with utilisation"],
    },
    "shares_change_pct": {
        "part": PART_DENOMINATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["EPS = Net Profit / Shares Outstanding", "ROE = Net Profit / Equity"],
    },
    "tax_rate_pct": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["NOPAT = EBIT × (1 − Tax Rate)"],
    },
    "roce_pct": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["ROCE = EBIT / Capital Employed"],
    },
    "roe_pct": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["ROE = Net Profit / Equity"],
    },
    "dividend_payout_pct": {
        "part": PART_DIVIDER,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Dividend distribution (not EPS dilution)"],
    },
    "asp_growth_pct": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Revenue = Price × Volume"],
    },
    "headcount_growth_pct": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Employee cost and capacity scale with headcount"],
    },
}


def formula_link_for(metric_id: Optional[str]) -> Optional[Dict[str, Any]]:
    """Formula-graph edge for a catalog metric, or None when unknown."""
    from app.data.metric_catalog import get_metric

    if not metric_id:
        return None
    row = get_metric(metric_id)
    if row is None:
        return None
    mid = str(row.get("id") or metric_id)
    if "formula_link" in row and isinstance(row["formula_link"], dict):
        link = dict(row["formula_link"])
    elif mid in _METRIC_OVERRIDES:
        link = dict(_METRIC_OVERRIDES[mid])
    else:
        link = dict(_FAMILY_DEFAULTS.get(str(row.get("family") or ""), {
            "part": PART_NUMERATOR,
            "default_class": RELEVANCE_DIRECT,
            "formulas": [],
        }))
    link["metric"] = mid
    part = link.get("part")
    if part not in PARTS:
        link["part"] = PART_NUMERATOR
    cls = str(link.get("default_class") or RELEVANCE_DIRECT).lower()
    if cls not in RELEVANCE_CLASSES:
        link["default_class"] = RELEVANCE_DIRECT
    else:
        link["default_class"] = cls
    return link


def classify(
    *,
    metric: Optional[str] = None,
    value: Any = None,
    period: Optional[str] = None,
    trigger: Optional[str] = None,
    condition_state: Optional[str] = None,
    narrative: bool = False,
    personal: bool = False,
    governance: bool = False,
    listed: bool = True,
) -> Dict[str, Any]:
    """Map a parsed statement to a relevance class + formula link + reason.

    Output keys: ``relevance_class``, ``relevance_reason``, ``formula_link``,
    and ``condition_state`` when the class is conditional.
    """
    if not listed:
        return {
            "relevance_class": RELEVANCE_NON_RELEVANT,
            "relevance_reason": REASON_PRIVATE_ISSUER,
            "formula_link": None,
            "condition_state": None,
        }
    if personal:
        return {
            "relevance_class": RELEVANCE_NON_RELEVANT,
            "relevance_reason": REASON_PERSONAL_THREAD,
            "formula_link": None,
            "condition_state": None,
        }
    if governance:
        return {
            "relevance_class": RELEVANCE_NON_RELEVANT,
            "relevance_reason": REASON_GOVERNANCE_TRACK,
            "formula_link": None,
            "condition_state": None,
        }
    if narrative:
        return {
            "relevance_class": RELEVANCE_NON_RELEVANT,
            "relevance_reason": REASON_NARRATIVE_ONLY,
            "formula_link": None,
            "condition_state": None,
        }

    has_period = bool(str(period or "").strip())
    has_value = value is not None and str(value).strip() != ""
    if not has_value:
        return {
            "relevance_class": RELEVANCE_NON_RELEVANT,
            "relevance_reason": REASON_NO_NUMERIC,
            "formula_link": None,
            "condition_state": None,
        }
    if not has_period:
        return {
            "relevance_class": RELEVANCE_NON_RELEVANT,
            "relevance_reason": REASON_NO_PERIOD,
            "formula_link": None,
            "condition_state": None,
        }

    link = formula_link_for(metric)
    if link is None:
        return {
            "relevance_class": RELEVANCE_NON_RELEVANT,
            "relevance_reason": REASON_NOT_IN_TAXONOMY,
            "formula_link": None,
            "condition_state": None,
        }

    part = link["part"]
    preferred = str(link.get("default_class") or "").lower()
    if trigger or preferred == RELEVANCE_CONDITIONAL:
        state = (condition_state or "unknown").strip().lower() or "unknown"
        return {
            "relevance_class": RELEVANCE_CONDITIONAL,
            "relevance_reason": None,
            "formula_link": link,
            "condition_state": state,
        }
    # Prefer the formula-link default (family or metric override). Capex is a
    # denominator with lag → Indirect (GRIL §13); dividend payout is a Direct divider.
    if preferred in (RELEVANCE_DIRECT, RELEVANCE_INDIRECT, RELEVANCE_CONDITIONAL):
        cls = preferred
    elif part in (PART_NUMERATOR, PART_DENOMINATOR):
        cls = RELEVANCE_DIRECT
    elif part == PART_MULTIPLIER:
        cls = RELEVANCE_INDIRECT
    else:
        cls = RELEVANCE_INDIRECT

    return {
        "relevance_class": cls,
        "relevance_reason": None,
        "formula_link": link,
        "condition_state": None,
    }


def annotate_outcome(row: Dict[str, Any], *, listed: bool = True) -> Dict[str, Any]:
    """Copy of ``row`` with GRIL fields filled. Does not mutate the input."""
    out = dict(row)
    if out.get("relevance_class") in RELEVANCE_CLASSES:
        if out.get("formula_link") is None and out.get("metric"):
            out["formula_link"] = formula_link_for(str(out["metric"]))
        return out
    value = out.get("guided_value")
    if value is None:
        low, high = out.get("guided_low"), out.get("guided_high")
        if low is not None and high is not None:
            value = (float(low) + float(high)) / 2.0
        elif low is not None:
            value = low
        elif high is not None:
            value = high
    hit = classify(
        metric=out.get("metric"),
        value=value,
        period=out.get("period"),
        condition_state=out.get("condition_state"),
        listed=listed,
    )
    out["relevance_class"] = hit["relevance_class"]
    if hit.get("relevance_reason"):
        out["relevance_reason"] = hit["relevance_reason"]
    if hit.get("formula_link") is not None:
        out["formula_link"] = hit["formula_link"]
    if hit.get("condition_state") and not out.get("condition_state"):
        out["condition_state"] = hit["condition_state"]
    return out


def narrative_stub(
    *,
    quote: str,
    doc_id: str = "",
    url: str = "",
    date: str = "",
    reason: str = REASON_NARRATIVE_ONLY,
) -> Dict[str, Any]:
    """Tagged Non-Relevant capture — stored for audit, never scored."""
    return {
        "relevance_class": RELEVANCE_NON_RELEVANT,
        "relevance_reason": reason,
        "quote": quote,
        "doc_id": doc_id,
        "url": url,
        "date": date,
        "formula_link": None,
        "unmapped": True,
    }
