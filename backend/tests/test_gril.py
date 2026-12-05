"""GRIL — needed core gate vs optional extended layer."""

import pytest

from app.data.metric_catalog import get_metric, metrics_for_market, normalize_metric
from app.services import commitments, gril
from app.services.feature_flags import gril_core_enabled, gril_extended_enabled
from app.services.gci_scoring import GuidanceOutcome
from app.services.score_policy import (
    ROUTE_COMMITMENT_RECORD,
    ROUTE_QUANT,
    ROUTE_UNSCORABLE,
    core_route,
)


# ── Needed (always): Non-Relevant / Conditional gate ─────────────────────────


def test_ai_first_narrative_is_non_relevant():
    hit = gril.classify(narrative=True, extended=False)
    assert hit["relevance_class"] == gril.RELEVANCE_NON_RELEVANT
    assert hit["relevance_reason"] == gril.REASON_NARRATIVE_ONLY
    assert hit["formula_link"] is None


def test_no_number_or_period_tagged_not_dropped_silently():
    assert gril.classify(metric="revenue_growth_pct", value=None, period="FY26", extended=False)[
        "relevance_reason"
    ] == gril.REASON_NO_NUMERIC
    assert gril.classify(metric="revenue_growth_pct", value=10, period="", extended=False)[
        "relevance_reason"
    ] == gril.REASON_NO_PERIOD


def test_private_issuer_and_threads_needed():
    assert gril.classify(listed=False, extended=False)["relevance_reason"] == gril.REASON_PRIVATE_ISSUER
    assert gril.classify(personal=True, extended=False)["relevance_reason"] == gril.REASON_PERSONAL_THREAD
    assert gril.classify(governance=True, extended=False)["relevance_reason"] == gril.REASON_GOVERNANCE_TRACK


def test_needed_path_does_not_attach_formula_or_direct_indirect():
    hit = gril.classify(metric="revenue_growth_pct", value=12.0, period="FY26", extended=False)
    assert hit["relevance_class"] is None
    assert hit["formula_link"] is None


def test_needed_trigger_still_marks_conditional():
    hit = gril.classify(
        metric="shares_change_pct",
        value=5.0,
        period="FY26",
        trigger="new_issue_vs_transfer",
        extended=False,
    )
    assert hit["relevance_class"] == gril.RELEVANCE_CONDITIONAL
    assert hit["formula_link"] is None
    assert hit["condition_state"] == "unknown"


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


def test_gril_off_ignores_relevance_class(monkeypatch):
    monkeypatch.setenv("INTELLENS_GRIL", "0")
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
        guidance_quote="narrative",
        guidance_as_of="2025-01-01",
        source_url="https://example.invalid/a",
        quote_span="actual",
        as_of="2025-04-01",
    )
    assert core_route(o)[0] == ROUTE_QUANT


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


# ── Optional extended (customer flag) ────────────────────────────────────────


def test_flags_default_core_on_extended_off():
    assert gril_core_enabled() is True
    assert gril_extended_enabled() is False


def test_extended_classifies_direct_indirect_with_formula():
    growth = gril.classify(metric="revenue_growth_pct", value=12.0, period="FY26", extended=True)
    assert growth["relevance_class"] == gril.RELEVANCE_INDIRECT
    assert growth["formula_link"]["part"] == gril.PART_MULTIPLIER

    nim = gril.classify(metric="nim_pct", value=3.8, period="FY25", extended=True)
    assert nim["relevance_class"] == gril.RELEVANCE_DIRECT

    capex = gril.classify(metric="capex_guidance", value=5000, period="FY26", extended=True)
    assert capex["relevance_class"] == gril.RELEVANCE_INDIRECT
    assert any("ROC" in f for f in capex["formula_link"]["formulas"])

    payout = gril.classify(metric="dividend_payout_pct", value=40.0, period="FY26", extended=True)
    assert payout["relevance_class"] == gril.RELEVANCE_DIRECT
    assert payout["formula_link"]["part"] == gril.PART_DIVIDER


def test_annotate_noop_unless_extended(monkeypatch):
    row = {"metric": "operating_margin_pct", "period": "FY25", "guided_low": 20, "guided_high": 22}
    monkeypatch.delenv("INTELLENS_GRIL_EXTENDED", raising=False)
    assert "relevance_class" not in gril.annotate_outcome(row)

    monkeypatch.setenv("INTELLENS_GRIL_EXTENDED", "1")
    annotated = gril.annotate_outcome(row)
    assert annotated["relevance_class"] == gril.RELEVANCE_DIRECT
    assert annotated["formula_link"]["metric"] == "operating_margin_pct"


def test_extended_metrics_hidden_from_extract_until_flag():
    ids_default = {m["id"] for m in metrics_for_market("IN")}
    assert "tax_rate_pct" not in ids_default
    assert "shares_change_pct" not in ids_default
    assert "order_inflow_guidance" not in ids_default
    assert "revenue_growth_pct" in ids_default

    ids_ext = {m["id"] for m in metrics_for_market("IN", include_gril_extended=True)}
    assert "tax_rate_pct" in ids_ext
    assert "order_inflow_guidance" in ids_ext
    assert normalize_metric("dilution_pct") == "shares_change_pct"
    assert get_metric("roce_pct") is not None


# ── Spec v3.1: triggers, Qual track, Discovery (extended) ─────────────────────


def test_trigger_registry_marks_order_inflow_conditional():
    assert gril.trigger_for_metric("order_inflow_guidance") == "revenue_recognition"
    hit = gril.classify(
        metric="order_inflow_guidance",
        value=50000,
        period="FY26",
        extended=True,
    )
    assert hit["relevance_class"] == gril.RELEVANCE_CONDITIONAL
    assert hit["condition_state"] == gril.CONDITION_UNKNOWN
    assert hit["track"] == gril.TRACK_QUANT


def test_resolve_condition_state_on_trigger_hit():
    assert gril.resolve_condition_state("unknown", trigger_hit=True) == gril.CONDITION_SATISFIED
    assert gril.resolve_condition_state("not_activated") == gril.CONDITION_NOT_ACTIVATED


def test_qual_six_tests_and_orthogonality():
    ok, reason = gril.qual_six_tests(
        forward_looking=True,
        direction="up",
        metric_admitted=True,
        has_numeric=False,
        issuer_attributable=True,
        has_period=True,
    )
    assert ok and reason is None

    track = gril.resolve_track(
        has_numeric=False,
        direction="up",
        metric_admitted=True,
        has_period=True,
    )
    assert track["track"] == gril.TRACK_QUAL

    blocked = gril.resolve_track(
        has_numeric=False,
        direction="up",
        metric_admitted=True,
        has_period=True,
        existing_quant_for_period=True,
    )
    assert blocked["relevance_reason"] == gril.REASON_CONTEXT_TO_QUANT


def test_extended_qual_classify_direction_only():
    hit = gril.classify(
        metric="operating_margin_pct",
        value=None,
        period="FY26",
        direction="up",
        extended=True,
    )
    assert hit["track"] == gril.TRACK_QUAL
    assert hit["relevance_class"] == gril.RELEVANCE_DIRECT
    assert hit["direction"] == "up"


def test_discovery_draft_unmapped_variable():
    hit = gril.classify(
        metric=None,
        value=12.0,
        period="FY26",
        variable_label="blended_ARR_growth",
        extended=True,
    )
    assert hit["track"] == gril.TRACK_DISCOVERY
    assert hit["relevance_reason"] == gril.REASON_UNMAPPED_PARAMETER
    draft = gril.draft_discovery_candidate(
        variable_label="blended_ARR_growth",
        company_id="infy",
        period="FY26",
        quote="blended ARR growth of 12%",
        value=12.0,
    )
    assert draft["maturity"] == "detected"
    assert draft["admission"] is None


def test_discovery_tier_counters_and_admit(tmp_path, monkeypatch):
    monkeypatch.setenv("INTELLENS_DATA_DIR", str(tmp_path))
    seen = gril.record_discovery_sighting(
        company_id="lt",
        variable_label="order_book_cover",
        period="FY25",
        quote="cover of 3.2 years",
    )
    assert seen["tier1_eligible"] is True
    assert seen["issuer_period_count"] == 1
    again = gril.record_discovery_sighting(
        company_id="lt",
        variable_label="order_book_cover",
        period="FY26",
    )
    assert again["issuer_period_count"] == 2
    admitted = gril.admit_discovery(
        variable_label="order_book_cover",
        company_id="lt",
        decision="tier1",
        by="methodology:owner",
        note="Company-specific provisional",
    )
    assert admitted["maturity"] == gril.MATURITY_TIER1
    assert admitted["admission"]["by"] == "methodology:owner"


def test_industry_extended_metrics_hidden_until_flag():
    ids = {m["id"] for m in metrics_for_market("IN")}
    assert "credit_cost_pct" not in ids
    assert "gnpa_pct" not in ids
    assert "load_factor_pct" not in ids
    assert "pre_sales_guidance" not in ids
    ext = {m["id"] for m in metrics_for_market("IN", include_gril_extended=True)}
    assert "credit_cost_pct" in ext
    assert "pre_sales_guidance" in ext


def test_outcome_persists_track_and_guidance_direction():
    from app.data.seed import outcome_from_dict

    o = outcome_from_dict(
        {
            "period": "FY26",
            "metric": "operating_margin_pct",
            "guided_value": 21.0,
            "actual_value": None,
            "guided_text": "margins to expand",
            "track": "qual",
            "guidance_direction": "up",
            "relevance_class": "direct",
            "condition_state": None,
        }
    )
    assert o.track == "qual"
    assert o.guidance_direction == "up"


def test_h1_h2_same_reviewer_blocked(monkeypatch):
    from fastapi import HTTPException

    from app.services import labeling_queue as lq

    store = {
        "labeling_queue": [
            {
                "id": "lq_test_h1h2",
                "company_id": "infy",
                "org_id": "demo",
                "status": "queued",
                "kind": "taxonomy_discovery",
                "period": "FY26",
                "metric": "blended_ARR",
            }
        ]
    }
    monkeypatch.setattr(lq, "get_data", lambda: store)
    monkeypatch.setattr(lq, "save_data", lambda: None)
    lq.confirm_gril_review("lq_test_h1h2", stage="h1", reviewer_id="alice")
    with pytest.raises(HTTPException):
        lq.confirm_gril_review("lq_test_h1h2", stage="h2", reviewer_id="alice")
    done = lq.confirm_gril_review("lq_test_h1h2", stage="h2", reviewer_id="bob")
    assert done["gril_review"] == "complete"
    assert done["status"] == "done"


def test_core_qual_stays_shadow_not_published_gci():
    """N11: Core Qual / 80-20 is not a GRIL rename and is not the published scorer."""
    from app.services.gci_scoring import CORE_QUANT_WEIGHT, scorer_version

    assert float(CORE_QUANT_WEIGHT) == 0.8
    assert scorer_version() in ("v2", "v3", "v4")
    assert scorer_version() != "gci_core_v2_4"
