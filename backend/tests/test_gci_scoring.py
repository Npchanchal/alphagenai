from app.services.gci_scoring import (
    GuidanceOutcome,
    OutcomeLabel,
    classify_outcome,
    compute_company_gci,
    delta_pct,
    gci_trend_series,
    metric_breakdown,
    outcome_score,
)

# Legacy heuristic fixtures — pin v2 so golden values stay stable under default v3.
_V2 = "v2"


def test_us004_exact_match_scores_high():
    o = GuidanceOutcome("FY24", "revenue_growth_pct", 10.0, 10.0, "exact", 1.0)
    assert classify_outcome(o) == OutcomeLabel.MET
    assert outcome_score(o, version=_V2) == 100.0


def test_us004_large_miss_scores_near_zero():
    o = GuidanceOutcome("FY24", "revenue_growth_pct", 10.0, 0.0, "miss", 1.0)
    assert classify_outcome(o) == OutcomeLabel.MISSED
    assert outcome_score(o, version=_V2) == 0.0


def test_beat_scores_high_not_like_miss():
    beat = GuidanceOutcome("FY24", "revenue_growth_pct", 10.0, 12.0, "beat", 1.0)
    miss = GuidanceOutcome("FY24", "revenue_growth_pct", 10.0, 8.0, "miss", 1.0)
    assert outcome_score(beat, version=_V2) >= 85.0
    assert outcome_score(miss, version=_V2) < outcome_score(beat, version=_V2)


def test_range_guidance_in_band_is_met():
    o = GuidanceOutcome(
        "FY25",
        "revenue_growth_pct",
        6.0,
        5.5,
        "5-7%",
        1.0,
        guided_low=5.0,
        guided_high=7.0,
    )
    assert classify_outcome(o) == OutcomeLabel.MET
    assert outcome_score(o, version=_V2) == 100.0


def test_dropped_not_full_miss():
    o = GuidanceOutcome(
        "FY25",
        "capex_inr_cr",
        100.0,
        None,
        "dropped",
        1.0,
        dropped=True,
    )
    assert classify_outcome(o) == OutcomeLabel.DROPPED
    assert outcome_score(o, version=_V2) == 35.0


def test_us004_empty_outcomes_return_none():
    assert compute_company_gci([], version=_V2) is None


def test_us004_mixed_outcomes_deterministic():
    outcomes = [
        GuidanceOutcome("FY24", "revenue_growth_pct", 10.0, 10.0, "a", 1.0),
        GuidanceOutcome("FY25", "revenue_growth_pct", 10.0, 5.0, "b", 1.0),
    ]
    score = compute_company_gci(outcomes, version=_V2)
    assert score == 50.0


def test_metric_breakdown_splits():
    outcomes = [
        GuidanceOutcome("FY24", "revenue_growth_pct", 10.0, 10.0, "a", 1.0),
        GuidanceOutcome("FY24", "ebitda_margin_pct", 20.0, 10.0, "b", 1.0),
    ]
    breakdown = metric_breakdown(outcomes, version=_V2)
    assert breakdown["revenue_growth_pct"] == 100.0
    assert breakdown["ebitda_margin_pct"] == 0.0


def test_delta_pct():
    assert delta_pct(10.0, 12.0) == 20.0
    assert delta_pct(10.0, 8.0) == -20.0
    assert delta_pct(10.0, None) is None


def test_trend_series():
    outcomes = [
        GuidanceOutcome("FY24", "revenue_growth_pct", 10.0, 10.0, "a", 1.0, as_of="2024-01-01"),
        GuidanceOutcome("FY25", "revenue_growth_pct", 10.0, 5.0, "b", 1.0, as_of="2025-01-01"),
    ]
    series = gci_trend_series(outcomes, ["FY24", "FY25"], version=_V2)
    assert series[0]["gci_score"] == 100.0
    assert series[1]["gci_score"] == 50.0


def test_trend_series_matches_integrity_headline_when_approved():
    """Dossier trend must use Integrity when it is the published headline (no version override)."""
    from app.data.seed import get_outcomes, reset_data
    from app.services.gci_scoring import INTEGRITY_ENGINE_APPROVED, compute_integrity_detail
    from app.services.guidance_flags import audited_company_gci

    if not INTEGRITY_ENGINE_APPROVED:
        return
    reset_data()
    outs = get_outcomes("infy")
    headline = audited_company_gci(outs, company_id="infy")
    series = gci_trend_series(outs)
    assert series[-1]["gci_score"] == headline == compute_integrity_detail(outs).get("gci")
