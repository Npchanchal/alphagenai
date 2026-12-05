"""GCI-Relevance Identification Layer (GRIL) — pure rules.

GRIL is **not** GCI. Extraction captures a statement; GRIL decides whether it
matters, which track applies, and which formula part it touches. GCI scoring
stays in ``gci_scoring`` / ``score_policy``.

Spec: CiteAlpha GRIL Consolidated Specification v3.1. Plan: ``docs/PLAN_GRIL.md``.

**Needed (``INTELLENS_GRIL``, default on):** exclude ``non_relevant`` and pending
``conditional`` from Core Quant; personal / governance stay on the Commitment
Record and never enter Qual.

**Optional (``INTELLENS_GRIL_EXTENDED``, default off):** Direct/Indirect labels,
formula links, Narrative Only capture, extended catalog metrics, trigger
registry, Qual six-test / orthogonality, Discovery drafts (never auto-admit).

Does not write scores. Published GCI still requires dual citation and Core/v4 gates.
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

TRACK_QUANT = "quant"
TRACK_QUAL = "qual"
TRACK_DISCOVERY = "discovery"
TRACKS = (TRACK_QUANT, TRACK_QUAL, TRACK_DISCOVERY)

REASON_NO_NUMERIC = "no_numeric_value"
REASON_NO_PERIOD = "no_period"
REASON_NO_DIRECTION = "no_direction"
REASON_NARRATIVE_ONLY = "narrative_only"
REASON_NOT_IN_TAXONOMY = "not_in_taxonomy"
REASON_UNMAPPED_PARAMETER = "unmapped_parameter"
REASON_PRIVATE_ISSUER = "private_issuer"
REASON_PERSONAL_THREAD = "personal_thread"
REASON_GOVERNANCE_TRACK = "governance_track"
REASON_CONTEXT_TO_QUANT = "context_to_quant"
REASON_NOT_FORWARD_LOOKING = "not_forward_looking"
REASON_NOT_ISSUER_ATTRIBUTABLE = "not_issuer_attributable"

PART_NUMERATOR = "numerator"
PART_DENOMINATOR = "denominator"
PART_MULTIPLIER = "multiplier"
PART_DIVIDER = "divider"
PARTS = (PART_NUMERATOR, PART_DENOMINATOR, PART_MULTIPLIER, PART_DIVIDER)

CONDITION_SATISFIED = "satisfied"
CONDITION_UNCONDITIONAL = "unconditional"
CONDITION_NOT_ACTIVATED = "not_activated"
CONDITION_UNKNOWN = "unknown"
CONDITION_STATES = (
    CONDITION_SATISFIED,
    CONDITION_UNCONDITIONAL,
    CONDITION_NOT_ACTIVATED,
    CONDITION_UNKNOWN,
)

DIRECTIONS = ("up", "down", "same")

#: Metric id → default conditional trigger id (spec: order book → revenue, …).
#: Capex stays Indirect (score capital / lag returns) — not Conditional.
_TRIGGER_BY_METRIC: Dict[str, str] = {
    "order_inflow_guidance": "revenue_recognition",
    "pre_sales_guidance": "revenue_recognition",
}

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
    "order_inflow_guidance": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_CONDITIONAL,
        "formulas": ["Order book → revenue when recognised; score revenue with lag"],
    },
    "credit_cost_pct": {
        "part": PART_DIVIDER,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Credit cost reduces net interest income / PAT"],
    },
    "gnpa_pct": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Asset quality drives credit cost and capital"],
    },
    "load_factor_pct": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Revenue = ASK × load factor × yield"],
    },
    "gross_sales": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Gross Sales enters revenue / turnover numerators"],
    },
    "net_sales": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Net Sales = Revenue from operations (margin denominator)"],
    },
    "gross_profit": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Gross Profit = Sales − Cost of sales", "Gross Margin = Gross Profit / Revenue"],
    },
    "employee_cost": {
        "part": PART_DIVIDER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Operating profit = Revenue − employee cost − other opex"],
    },
    "interest_expense": {
        "part": PART_DIVIDER,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["PAT = EBIT − Interest − Tax"],
    },
    "ebit_guidance": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["EBIT / operating profit is a return numerator"],
    },
    "pat_guidance": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["PAT is the net profit numerator", "EPS = PAT / Shares"],
    },
    "depreciation_amortisation": {
        "part": PART_DIVIDER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["EBITDA = EBIT + D&A", "Capex raises D&A with lag"],
    },
    "capital_employed": {
        "part": PART_DENOMINATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["ROCE = EBIT / Capital Employed"],
    },
    "total_debt": {
        "part": PART_DENOMINATOR,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Net Debt = Total Debt − Cash", "Capital Employed includes debt"],
    },
    "net_debt": {
        "part": PART_DENOMINATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Leverage = Net Debt / EBITDA"],
    },
    "total_equity": {
        "part": PART_DENOMINATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["ROE = Net Profit / Equity"],
    },
    "operating_cash_flow": {
        "part": PART_NUMERATOR,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["FCF = OCF − Capex (− ΔNWC)"],
    },
    "dividends_paid": {
        "part": PART_DIVIDER,
        "default_class": RELEVANCE_DIRECT,
        "formulas": ["Dividend distribution (not EPS)"],
    },
    "rd_spend": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["R&D scales future pipeline / opex; conditional on recognition"],
    },
    "pre_sales_guidance": {
        "part": PART_MULTIPLIER,
        "default_class": RELEVANCE_INDIRECT,
        "formulas": ["Pre-sales → recognised revenue with project lag"],
    },
}


def trigger_for_metric(metric_id: Optional[str]) -> Optional[str]:
    """Default trigger id for a catalog metric, or None when unconditional."""
    if not metric_id:
        return None
    return _TRIGGER_BY_METRIC.get(str(metric_id).strip())


def resolve_condition_state(
    current: Optional[str],
    *,
    trigger_hit: bool = False,
    force: Optional[str] = None,
) -> str:
    """Normalise condition_state. Auto-resolve only when ``trigger_hit`` is True.

    Filing detectors set ``trigger_hit``; GRIL never invents satisfaction from text alone.
    """
    if force is not None:
        state = str(force).strip().lower() or CONDITION_UNKNOWN
        return state if state in CONDITION_STATES else CONDITION_UNKNOWN
    if trigger_hit:
        return CONDITION_SATISFIED
    state = str(current or CONDITION_UNKNOWN).strip().lower() or CONDITION_UNKNOWN
    return state if state in CONDITION_STATES else CONDITION_UNKNOWN


def qual_six_tests(
    *,
    forward_looking: bool,
    direction: Optional[str],
    metric_admitted: bool,
    has_numeric: bool,
    issuer_attributable: bool,
    has_period: bool,
) -> tuple[bool, Optional[str]]:
    """Spec §6 Qual eligibility. Returns (pass, reason_code_if_fail)."""
    if not forward_looking:
        return False, REASON_NOT_FORWARD_LOOKING
    d = str(direction or "").strip().lower()
    if d not in DIRECTIONS:
        return False, REASON_NO_DIRECTION
    if not metric_admitted:
        return False, REASON_NOT_IN_TAXONOMY
    if has_numeric:
        return False, REASON_CONTEXT_TO_QUANT
    if not issuer_attributable:
        return False, REASON_NOT_ISSUER_ATTRIBUTABLE
    if not has_period:
        return False, REASON_NO_PERIOD
    return True, None


def resolve_track(
    *,
    has_numeric: bool,
    direction: Optional[str] = None,
    metric_admitted: bool = False,
    discovery: bool = False,
    existing_quant_for_period: bool = False,
    forward_looking: bool = True,
    issuer_attributable: bool = True,
    has_period: bool = True,
) -> Dict[str, Any]:
    """Assign Quant / Qual / Discovery with orthogonality (Quant wins the period).

    Once Quant exists for the same company-parameter-period, direction-only
    commentary is context to Quant — no separate Qual record.
    """
    if discovery:
        return {
            "track": TRACK_DISCOVERY,
            "relevance_reason": REASON_UNMAPPED_PARAMETER,
            "qual_eligible": False,
        }
    if has_numeric and metric_admitted:
        return {"track": TRACK_QUANT, "relevance_reason": None, "qual_eligible": False}
    if existing_quant_for_period:
        return {
            "track": None,
            "relevance_reason": REASON_CONTEXT_TO_QUANT,
            "qual_eligible": False,
        }
    ok, reason = qual_six_tests(
        forward_looking=forward_looking,
        direction=direction,
        metric_admitted=metric_admitted,
        has_numeric=has_numeric,
        issuer_attributable=issuer_attributable,
        has_period=has_period,
    )
    if ok:
        return {"track": TRACK_QUAL, "relevance_reason": None, "qual_eligible": True}
    return {"track": None, "relevance_reason": reason, "qual_eligible": False}


def draft_discovery_candidate(
    *,
    variable_label: str,
    company_id: str = "",
    period: Optional[str] = None,
    quote: str = "",
    direction: Optional[str] = None,
    value: Any = None,
    doc_id: str = "",
    url: str = "",
) -> Dict[str, Any]:
    """Provisional Discovery record. Never scored; never auto-admits to the catalog."""
    return {
        "track": TRACK_DISCOVERY,
        "relevance_class": RELEVANCE_NON_RELEVANT,
        "relevance_reason": REASON_UNMAPPED_PARAMETER,
        "maturity": "detected",
        "variable_label": str(variable_label or "").strip(),
        "company_id": company_id,
        "period": period,
        "quote": quote,
        "direction": direction,
        "value": value,
        "doc_id": doc_id,
        "url": url,
        "formula_link": None,
        "admission": None,
    }


def enqueue_taxonomy_prompt(
    *,
    company_id: str,
    variable_label: str,
    period: Optional[str] = None,
    quote: str = "",
    org_id: str = "demo",
    requested_by: str = "gril:discovery",
) -> Dict[str, Any]:
    """Raise a taxonomy-expansion prompt on the existing labeling queue.

    Models propose; methodology owner admits. Does not write metric_catalog.
    """
    from app.services.labeling_queue import enqueue

    note = f"GRIL Discovery: unmapped variable '{variable_label}'"
    if quote:
        note = f"{note} — {quote[:180]}"
    return enqueue(
        company_id=company_id,
        org_id=org_id,
        priority="normal",
        note=note,
        requested_by=requested_by,
        kind="taxonomy_discovery",
        flag="taxonomy_expansion",
        period=period,
        metric=variable_label or None,
    )


# ── Discovery Tier 1 / Tier 2 counters (no parallel catalogue) ───────────────

MATURITY_DETECTED = "detected"
MATURITY_HELD = "held"
MATURITY_TIER1 = "tier1_company"
MATURITY_TIER2 = "tier2_industry"
MATURITY_REJECTED = "rejected"
MATURITY_ALIAS = "alias_merged"


def _discovery_path():
    import os
    from pathlib import Path

    root = Path(os.environ.get("INTELLENS_DATA_DIR") or Path(__file__).resolve().parents[1] / "data")
    return root / "taxonomy_discovery.json"


def _load_discovery_ledger() -> Dict[str, Any]:
    path = _discovery_path()
    if not path.exists():
        return {"candidates": {}}
    try:
        import json

        return json.loads(path.read_text(encoding="utf-8")) or {"candidates": {}}
    except Exception:
        return {"candidates": {}}


def _save_discovery_ledger(blob: Dict[str, Any]) -> None:
    import json

    path = _discovery_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(blob, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _candidate_key(variable_label: str, company_id: str = "") -> str:
    label = str(variable_label or "").strip().lower().replace(" ", "_")
    cid = str(company_id or "").strip().lower()
    return f"{cid}::{label}" if cid else label


def record_discovery_sighting(
    *,
    company_id: str,
    variable_label: str,
    period: Optional[str] = None,
    quote: str = "",
) -> Dict[str, Any]:
    """Count a distinct issuer-period sighting. Never admits to metric_catalog."""
    from datetime import datetime, timezone

    label = str(variable_label or "").strip()
    if not label:
        return {}
    blob = _load_discovery_ledger()
    cands = blob.setdefault("candidates", {})
    key = _candidate_key(label, company_id)
    row = cands.get(key) or {
        "variable_label": label,
        "company_id": company_id,
        "maturity": MATURITY_DETECTED,
        "periods": [],
        "quotes": [],
        "admission": None,
    }
    period_s = str(period or "").strip()
    periods = list(row.get("periods") or [])
    if period_s and period_s not in periods:
        periods.append(period_s)
    row["periods"] = periods
    row["issuer_period_count"] = len(periods)
    if quote and len(row.get("quotes") or []) < 5:
        row.setdefault("quotes", []).append(quote[:240])
    if row.get("maturity") == MATURITY_DETECTED and periods:
        row["maturity"] = MATURITY_HELD
    # Tier 1: ≥1 eligible issuer-period → provisional company-specific (still not scored until admit).
    if row.get("maturity") in (MATURITY_DETECTED, MATURITY_HELD) and len(periods) >= 1:
        row["tier1_eligible"] = True
    row["updated_at"] = datetime.now(timezone.utc).isoformat()
    cands[key] = row
    _save_discovery_ledger(blob)
    return dict(row)


def discovery_status(variable_label: str, company_id: str = "") -> Optional[Dict[str, Any]]:
    blob = _load_discovery_ledger()
    return (blob.get("candidates") or {}).get(_candidate_key(variable_label, company_id))


def admit_discovery(
    *,
    variable_label: str,
    company_id: str,
    decision: str,
    by: str,
    alias_of: Optional[str] = None,
    note: str = "",
) -> Dict[str, Any]:
    """Methodology-owner decision. Does not mutate METRICS in code — records change control.

    ``decision``: tier1 | tier2 | alias | rejected.
    Alias/new parameter still requires a catalog PR; this ledger is the audit trail.
    """
    from datetime import datetime, timezone

    blob = _load_discovery_ledger()
    cands = blob.setdefault("candidates", {})
    key = _candidate_key(variable_label, company_id)
    row = cands.get(key) or {
        "variable_label": variable_label,
        "company_id": company_id,
        "periods": [],
        "maturity": MATURITY_DETECTED,
    }
    decision_n = str(decision or "").strip().lower()
    if decision_n == "alias":
        row["maturity"] = MATURITY_ALIAS
        row["alias_of"] = alias_of
    elif decision_n == "tier1":
        row["maturity"] = MATURITY_TIER1
    elif decision_n == "tier2":
        row["maturity"] = MATURITY_TIER2
    elif decision_n == "rejected":
        row["maturity"] = MATURITY_REJECTED
    else:
        raise ValueError("decision must be tier1 | tier2 | alias | rejected")
    row["admission"] = {
        "decision": decision_n,
        "by": by,
        "note": note,
        "at": datetime.now(timezone.utc).isoformat(),
        "alias_of": alias_of,
        "issuer_period_count": len(row.get("periods") or []),
    }
    cands[key] = row
    _save_discovery_ledger(blob)
    return dict(row)


def formula_link_for(metric_id: Optional[str]) -> Optional[Dict[str, Any]]:
    """Formula-graph edge for a catalog metric, or None when unknown.

    Optional layer only — callers should check ``gril_extended_enabled``.
    """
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
    extended: Optional[bool] = None,
    direction: Optional[str] = None,
    forward_looking: bool = True,
    issuer_attributable: bool = True,
    variable_label: Optional[str] = None,
    existing_quant_for_period: bool = False,
    trigger_hit: bool = False,
) -> Dict[str, Any]:
    """Map a parsed statement to a relevance class (+ formula link when extended).

    Needed path always tags Non-Relevant / Conditional. Direct/Indirect,
    ``formula_link``, Qual track and Discovery fill when ``extended`` is true.
    """
    from app.services.feature_flags import gril_extended_enabled

    use_extended = gril_extended_enabled() if extended is None else bool(extended)

    def _non(reason: str, *, track: Optional[str] = None) -> Dict[str, Any]:
        return {
            "relevance_class": RELEVANCE_NON_RELEVANT,
            "relevance_reason": reason,
            "formula_link": None,
            "condition_state": None,
            "track": track,
        }

    if not listed:
        return _non(REASON_PRIVATE_ISSUER)
    if personal:
        return _non(REASON_PERSONAL_THREAD)
    if governance:
        return _non(REASON_GOVERNANCE_TRACK)
    if narrative:
        return _non(REASON_NARRATIVE_ONLY)

    has_period = bool(str(period or "").strip())
    has_value = value is not None and str(value).strip() != ""
    direction_norm = str(direction or "").strip().lower() or None
    if direction_norm and direction_norm not in DIRECTIONS:
        direction_norm = None

    # Qual path: direction without a number (spec §6). Needed gate still
    # tags no-number as Non-Relevant when no valid direction is supplied.
    if not has_value:
        if use_extended and direction_norm:
            from app.data.metric_catalog import get_metric

            admitted = get_metric(metric) is not None if metric else False
            track_hit = resolve_track(
                has_numeric=False,
                direction=direction_norm,
                metric_admitted=admitted,
                existing_quant_for_period=existing_quant_for_period,
                forward_looking=forward_looking,
                issuer_attributable=issuer_attributable,
                has_period=has_period,
            )
            if track_hit.get("track") == TRACK_QUAL:
                link = formula_link_for(metric) if admitted else None
                preferred = str((link or {}).get("default_class") or RELEVANCE_DIRECT).lower()
                cls = preferred if preferred in (RELEVANCE_DIRECT, RELEVANCE_INDIRECT) else RELEVANCE_DIRECT
                return {
                    "relevance_class": cls,
                    "relevance_reason": None,
                    "formula_link": link,
                    "condition_state": None,
                    "track": TRACK_QUAL,
                    "direction": direction_norm,
                }
            if track_hit.get("relevance_reason") == REASON_CONTEXT_TO_QUANT:
                return _non(REASON_CONTEXT_TO_QUANT)
            if not admitted and variable_label:
                return {
                    **_non(REASON_UNMAPPED_PARAMETER, track=TRACK_DISCOVERY),
                    "variable_label": str(variable_label).strip(),
                    "direction": direction_norm,
                }
            return _non(str(track_hit.get("relevance_reason") or REASON_NO_DIRECTION))
        return _non(REASON_NO_NUMERIC)

    if not has_period:
        return _non(REASON_NO_PERIOD)

    if not use_extended:
        # Needed only: catalog hit with number+period stays unscored-class blank
        # unless an explicit trigger makes it Conditional. Registry applies when extended.
        if trigger:
            state = resolve_condition_state(condition_state, trigger_hit=trigger_hit)
            return {
                "relevance_class": RELEVANCE_CONDITIONAL,
                "relevance_reason": None,
                "formula_link": None,
                "condition_state": state,
                "track": TRACK_QUANT,
            }
        return {
            "relevance_class": None,
            "relevance_reason": None,
            "formula_link": None,
            "condition_state": None,
            "track": TRACK_QUANT,
        }

    effective_trigger = trigger or trigger_for_metric(metric)
    link = formula_link_for(metric)
    if link is None:
        if variable_label:
            return {
                **_non(REASON_UNMAPPED_PARAMETER, track=TRACK_DISCOVERY),
                "variable_label": str(variable_label).strip(),
            }
        return _non(REASON_NOT_IN_TAXONOMY)

    part = link["part"]
    preferred = str(link.get("default_class") or "").lower()
    if effective_trigger or preferred == RELEVANCE_CONDITIONAL:
        state = resolve_condition_state(condition_state, trigger_hit=trigger_hit)
        return {
            "relevance_class": RELEVANCE_CONDITIONAL,
            "relevance_reason": None,
            "formula_link": link,
            "condition_state": state,
            "track": TRACK_QUANT,
        }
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
        "track": TRACK_QUANT,
    }


def annotate_outcome(row: Dict[str, Any], *, listed: bool = True) -> Dict[str, Any]:
    """Copy of ``row`` with GRIL fields when the extended layer is on.

    Needed gate does not rewrite every row — Core already honours an explicit
    ``relevance_class`` / ``condition_state`` when present. Extended customers
    get Direct/Indirect + formula_link + track filled on reconcile.
    """
    from app.services.feature_flags import gril_core_enabled, gril_extended_enabled

    out = dict(row)
    if not gril_core_enabled():
        return out
    if not gril_extended_enabled():
        return out
    metric = out.get("metric")
    if out.get("relevance_class") in RELEVANCE_CLASSES:
        if out.get("formula_link") is None and metric:
            out["formula_link"] = formula_link_for(str(metric))
        if not out.get("track"):
            out["track"] = TRACK_QUANT
        if out.get("relevance_class") == RELEVANCE_CONDITIONAL and not out.get("condition_state"):
            out["condition_state"] = resolve_condition_state(None)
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
        metric=metric,
        value=value,
        period=out.get("period"),
        trigger=out.get("trigger") or trigger_for_metric(str(metric) if metric else None),
        condition_state=out.get("condition_state"),
        direction=out.get("direction"),
        listed=listed,
        extended=True,
        existing_quant_for_period=bool(out.get("existing_quant_for_period")),
        trigger_hit=bool(out.get("trigger_hit")),
        variable_label=out.get("variable_label"),
    )
    if hit.get("relevance_class"):
        out["relevance_class"] = hit["relevance_class"]
    if hit.get("relevance_reason"):
        out["relevance_reason"] = hit["relevance_reason"]
    if hit.get("formula_link") is not None:
        out["formula_link"] = hit["formula_link"]
    if hit.get("condition_state") and not out.get("condition_state"):
        out["condition_state"] = hit["condition_state"]
    if hit.get("track"):
        out["track"] = hit["track"]
    if hit.get("direction") and not out.get("guidance_direction"):
        out["guidance_direction"] = hit["direction"]
    return out


def narrative_stub(
    *,
    quote: str,
    doc_id: str = "",
    url: str = "",
    date: str = "",
    reason: str = REASON_NARRATIVE_ONLY,
) -> Dict[str, Any]:
    """Tagged Non-Relevant capture — optional extended audit only; never scored."""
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
