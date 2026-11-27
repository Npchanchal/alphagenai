"""GRIL relevance layer — classify, formula link, Core route, commitment threads."""

from app.data.metric_catalog import get_metric, normalize_metric
from app.services import commitments, gril
from app.services.gci_scoring import GuidanceOutcome
from app.services.score_policy import (
    ROUTE_COMMITMENT_RECORD,
    ROUTE_QUANT,
    ROUTE_UNSCORABLE,
    core_route,
)


def test_ai_first_narrative_is_non_relevant():
    hit = gril.classify(narrative=True)
    assert hit["relevance_class"] == gril.RELEVANCE_NON_RELEVANT
    assert hit["relevance_reason"] == gril.REASON_NARRATIVE_ONLY
    assert hit["formula_link"] is None


def test_no_number_or_period_tagged_not_dropped_silently():
    assert gril.classify(metric="revenue_growth_pct", value=None, period="FY26")[
        "relevance_reason"
    ] == gril.REASON_NO_NUMERIC
    assert gril.classify(metric="revenue_growth_pct", value=10, period="")[
        "relevance_reason"
    ] == gril.REASON_NO_PERIOD


def test_private_issuer_excluded():
    hit = gril.classify(metric="revenue_growth_pct", value=10, period="FY26", listed=False)
    assert hit["relevance_reason"] == gril.REASON_PRIVATE_ISSUER


def test_revenue_growth_is_indirect_multiplier():
    hit = gril.classify(metric="revenue_growth_pct", value=12.0, period="FY26")
    assert hit["relevance_class"] == gril.RELEVANCE_INDIRECT
    assert hit["formula_link"]["part"] == gril.PART_MULTIPLIER


def test_nim_and_eps_are_direct():
    nim = gril.classify(metric="nim_pct", value=3.8, period="FY25")
    assert nim["relevance_class"] == gril.RELEVANCE_DIRECT
    eps = gril.classify(metric="eps_diluted_usd", value=1.2, period="FY2025")
    assert eps["relevance_class"] == gril.RELEVANCE_DIRECT
    assert "Shares Outstanding" in eps["formula_link"]["formulas"][0]


def test_capex_is_indirect_roc_lag():
    hit = gril.classify(metric="capex_guidance", value=5000, period="FY26")
    assert hit["relevance_class"] == gril.RELEVANCE_INDIRECT
    assert hit["formula_link"]["part"] == gril.PART_DENOMINATOR
    assert any("ROC" in f for f in hit["formula_link"]["formulas"])


def test_shares_change_moves_eps_denominator():
    hit = gril.classify(metric="shares_change_pct", value=5.0, period="FY26")
    assert hit["relevance_class"] == gril.RELEVANCE_DIRECT
    assert hit["formula_link"]["part"] == gril.PART_DENOMINATOR


def test_dividend_payout_is_direct_divider_not_eps():
    hit = gril.classify(metric="dividend_payout_pct", value=40.0, period="FY26")
    assert hit["relevance_class"] == gril.RELEVANCE_DIRECT
    assert hit["formula_link"]["part"] == gril.PART_DIVIDER
    assert any("not EPS" in f for f in hit["formula_link"]["formulas"])


def test_personal_and_governance_threads():
    personal = gril.classify(personal=True)
    assert personal["relevance_reason"] == gril.REASON_PERSONAL_THREAD
    gov = gril.classify(governance=True)
    assert gov["relevance_reason"] == gril.REASON_GOVERNANCE_TRACK


def test_conditional_pending_until_trigger():
    hit = gril.classify(
        metric="shares_change_pct",
        value=5.0,
        period="FY26",
        trigger="new_issue_vs_transfer",
    )
    assert hit["relevance_class"] == gril.RELEVANCE_CONDITIONAL
    assert hit["condition_state"] == "unknown"


def test_annotate_outcome_fills_formula_link():
    row = gril.annotate_outcome(
        {"metric": "operating_margin_pct", "period": "FY25", "guided_low": 20, "guided_high": 22}
    )
    assert row["relevance_class"] == gril.RELEVANCE_DIRECT
    assert row["formula_link"]["metric"] == "operating_margin_pct"


def test_core_route_non_relevant_never_quant():
    o = GuidanceOutcome(
        "FY25",
        "operating_margin_pct",
        21.0,
        21.0,
        "t",
        guided_low=20.0,
        guided_high=22.0,
        relevance_class="non_relevant",
        relevance_reason="narrative_only",
        reviewed_by="analyst:t",
        reviewed_at="2026-01-01",
        guidance_source_url="https://example.invalid/g",
        guidance_quote="we will be AI-first",
        guidance_as_of="2025-01-01",
        source_url="https://example.invalid/a",
        quote_span="actual",
        as_of="2025-04-01",
    )
    route, reason = core_route(o)
    assert route == ROUTE_COMMITMENT_RECORD
    assert reason == "NARRATIVE_ONLY"


def test_core_route_conditional_blocks_until_satisfied():
    base = dict(
        period="FY25",
        metric="shares_change_pct",
        guided_value=5.0,
        actual_value=5.0,
        guided_text="t",
        guided_low=5.0,
        guided_high=5.0,
        relevance_class="conditional",
        reviewed_by="analyst:t",
        reviewed_at="2026-01-01",
        guidance_source_url="https://example.invalid/g",
        guidance_quote="up to 5% new shares",
        guidance_as_of="2025-01-01",
        source_url="https://example.invalid/a",
        quote_span="actual",
        as_of="2025-04-01",
    )
    pending = GuidanceOutcome(**base, condition_state="unknown")
    assert core_route(pending) == (ROUTE_UNSCORABLE, "CONDITION_UNKNOWN")
    ok = GuidanceOutcome(**{**base, "condition_state": "satisfied"})
    assert core_route(ok)[0] == ROUTE_QUANT


def test_blank_relevance_does_not_change_quant_route():
    """Existing rows without GRIL fields keep prior Core behaviour."""
    o = GuidanceOutcome(
        "FY25",
        "operating_margin_pct",
        21.0,
        21.0,
        "t",
        guided_low=20.0,
        guided_high=22.0,
        reviewed_by="analyst:t",
        reviewed_at="2026-01-01",
        guidance_source_url="https://example.invalid/g",
        guidance_quote="guided 20-22",
        guidance_as_of="2025-01-01",
        source_url="https://example.invalid/a",
        quote_span="actual 21",
        as_of="2025-04-01",
    )
    assert core_route(o) == (ROUTE_QUANT, None)


def test_new_gril_metrics_in_catalog():
    for mid in (
        "tax_rate_pct",
        "roce_pct",
        "roe_pct",
        "shares_change_pct",
        "dividend_payout_pct",
        "asp_growth_pct",
        "headcount_growth_pct",
    ):
        assert get_metric(mid) is not None
    assert normalize_metric("dilution_pct") == "shares_change_pct"


def test_personal_governance_commitments_valid_but_out_of_qual():
    personal = {
        "company_id": "infy",
        "type": "personal",
        "subject": "Founder gift of shares",
        "outcome": "Shares transferred from personal holding",
        "due_period": "FY26",
        "quote": "Founders will gift shares from personal holdings.",
        "source_url": "https://example.invalid/stub",
        "as_of": "2025-06-01",
        "review_status": "accepted",
        "state": "delivered",
        "id": "p1",
        "proof": {
            "quote": "Transfer completed.",
            "source_url": "https://example.invalid/stub2",
            "as_of": "2026-01-01",
        },
    }
    assert commitments.validate_commitment(personal) == []
    assert commitments.qual_family(personal, as_of="2026-04-01") is None
    gov = {**personal, "id": "g1", "type": "governance", "subject": "Voting control"}
    assert commitments.validate_commitment(gov) == []
    assert commitments.qual_family(gov, as_of="2026-04-01") is None
