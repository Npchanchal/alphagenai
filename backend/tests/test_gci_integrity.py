"""GCI Integrity shadow headline + Integrity Stack diagnosis."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.data.seed import get_outcomes, reset_data
from app.main import app
from app.services import gci_scoring as g
from app.services.guidance_profile import (
    companion_indexes,
    guidance_continuity,
    integrity_diagnosis,
    revision_discipline,
)
from app.services.gci_scoring import GuidanceOutcome

client = TestClient(app)
DEMO = {"X-API-Key": "intellens-demo"}
GROWTH = "revenue_growth_cc_pct"


def setup_function():
    reset_data()


def _row(period: str, low: float, high: float, actual: float, **kw) -> GuidanceOutcome:
    mid = (low + high) / 2.0
    return GuidanceOutcome(
        period=period,
        metric=GROWTH,
        guided_value=mid,
        actual_value=actual,
        guided_text=f"{low}-{high}",
        guided_low=low,
        guided_high=high,
        guidance_source_url=kw.get("guidance_source_url", "https://example.com/g"),
        guidance_quote=kw.get("guidance_quote", "guided"),
        guidance_as_of=kw.get("guidance_as_of", "2020-04-01"),
        source_url=kw.get("source_url", "https://example.com/a"),
        quote_span=kw.get("quote_span", "actual"),
        as_of=kw.get("as_of", "2021-04-01"),
        reviewed_by=kw.get("reviewed_by", "analyst:test"),
        reviewed_at=kw.get("reviewed_at", "2021-04-02"),
        revisions=kw.get("revisions", ()),
    )


def test_integrity_engine_approved_as_published():
    assert g.INTEGRITY_ENGINE_APPROVED is True
    assert g.INTEGRITY_ALGORITHM_ID == "gci_integrity_v1"
    assert g.algorithm_id() == g.INTEGRITY_ALGORITHM_ID


def test_integrity_matches_range_p_on_opening_band():
    o = _row("FY24", 4.0, 7.0, 1.4)
    low, high = g._integrity_width_floor(*g._band(o), o.metric)
    integ = g.integrity_row_score(o.metric, low, high, float(o.actual_value))
    lab = g.lab_row_score(
        "integrity",
        g.lab_resolve({"method": "integrity"})["params"],
        o.metric,
        low,
        high,
        float(o.actual_value),
    )
    assert integ["score"] == pytest.approx(lab["score"], abs=0.01)


def test_no_sandbag_reward_when_guide_lowered():
    """Lowering the guide with the same actual must not raise expected Integrity score."""
    actual = 10.0
    honest = g.integrity_row_score(GROWTH, 8.0, 12.0, actual)["score"]
    sandbag = g.integrity_row_score(GROWTH, 2.0, 6.0, actual)["score"]
    assert sandbag is not None and honest is not None
    assert sandbag <= honest + 1e-6


def test_no_empty_range_reward_when_width_doubles():
    """Wider band that still contains the actual must not score higher (width charge)."""
    actual = 5.0
    tight = g.integrity_row_score(GROWTH, 4.0, 6.0, actual)["score"]
    wide = g.integrity_row_score(GROWTH, 0.0, 10.0, actual)["score"]
    assert tight is not None and wide is not None
    assert wide <= tight + 1e-6


def test_opening_vintage_not_final_for_walk_down():
    """Final band near the actual must not replace opening as the Integrity row."""
    o = _row(
        "FY22",
        12.0,
        14.0,
        19.7,
        revisions=(
            {"as_of": "2022-01-01", "guided_low": 19.5, "guided_high": 20.0},
        ),
    )
    detail = g.compute_integrity_detail([o])
    assert detail["rows"]
    assert detail["rows"][0]["low"] == pytest.approx(12.0, abs=0.2)  # may widen via floor
    # Final band would score ~100; opening large beat scores well below
    assert detail["rows"][0]["score"] is not None
    assert detail["rows"][0]["score"] < 95.0


def test_integrity_deterministic_and_ignores_companions():
    rows = get_outcomes("infy")
    a = g.compute_integrity_detail(rows, audit_flags=())
    b = g.compute_integrity_detail(rows, audit_flags=())
    assert a["gci"] == b["gci"]
    assert a["algorithm_id"] == g.INTEGRITY_ALGORITHM_ID
    # Companions not in payload inputs — only discrete audit flags
    flagged = g.compute_integrity_detail(rows, audit_flags=("guidance_withdrawal",))
    if a["gci"] is not None:
        assert flagged["gci"] is not None
        assert flagged["gci"] <= a["gci"]


def test_integrity_in_algorithm_picker():
    body = client.get("/api/v1/companies/infy/gci/algorithms", headers=DEMO).json()
    codes = [o["code"] for o in body["options"]]
    assert "integrity" in codes
    opt = next(o for o in body["options"] if o["code"] == "integrity")
    assert opt["is_published"] is True
    assert opt["algorithm_id"] == g.INTEGRITY_ALGORITHM_ID
    assert body["published"]["algorithm_id"] == g.INTEGRITY_ALGORITHM_ID


def test_integrity_route_published():
    assert client.get("/api/v1/index/integrity/infy").status_code in (401, 403)
    body = client.get("/api/v1/index/integrity/infy", headers=DEMO).json()
    assert body["approved"] is True
    assert body["integrity"]["algorithm_id"] == g.INTEGRITY_ALGORITHM_ID
    assert body["integrity"]["gci"] == 80.0
    assert body["integrity_diagnosis"]["part_of_gci"] is False


def test_continuity_companion_in_indexes():
    rows = get_outcomes("infy")
    body = companion_indexes(rows, as_of="2026-01-01")
    ids = [i["id"] for i in body["indexes"]]
    assert "guidance_continuity" in ids
    cont = guidance_continuity(rows)
    assert cont["part_of_gci"] is False


def test_revision_discipline_counts_left_prior_range():
    o = _row(
        "FY22",
        12.0,
        14.0,
        19.7,
        guidance_as_of="2021-04-15",
        as_of="2022-04-15",
        revisions=(
            {"as_of": "2021-10-01", "guided_low": 16.0, "guided_high": 18.0},
            {"as_of": "2022-01-01", "guided_low": 19.5, "guided_high": 20.0},
        ),
    )
    rev = revision_discipline([o])
    assert rev["left_prior_range_count"] >= 1


def test_diagnosis_coverage_not_miss():
    d = integrity_diagnosis([], coverage_status="no_quantified_guidance", coverage_reason="No numeric guide")
    assert d["status"] == "coverage"
    assert d["patterns"][0]["id"] == "F9"
    assert d["patterns"][0]["label"] == "No scored delivery record"


def _pattern_ids(d: dict) -> set[str]:
    return {p["id"] for p in d["patterns"]}


def test_diagnosis_a1_sandbag_requires_compound_tell():
    """High GCI + many exceeds + Bias high + Setting clearance → A1; Bias alone does not."""
    # Three large clears above a tight band → exceeded + Bias high + cleared_by_wide_margin
    rows = [
        _row("FY22", 8.0, 10.0, 16.0),
        _row("FY23", 8.0, 10.0, 17.0),
        _row("FY24", 8.0, 10.0, 15.0),
    ]
    fire = integrity_diagnosis(rows, gci=82.0)
    assert "A1" in _pattern_ids(fire)

    # Same record, mid GCI — do not fire sandbag theatre
    no_gci = integrity_diagnosis(rows, gci=50.0)
    assert "A1" not in _pattern_ids(no_gci)

    # High Bias path without clearance and without enough rows for usually_above: mostly small beats inside-ish
    mild = [
        _row("FY22", 8.0, 12.0, 12.5),
        _row("FY23", 8.0, 12.0, 12.2),
        _row("FY24", 8.0, 12.0, 11.5),
    ]
    bias_alone = integrity_diagnosis(mild, gci=85.0)
    # May or may not clear; must not fire A1 without clearance or usually_above
    setting_cleared = (bias_alone.get("companions") or {}).get("guidance_setting", {}).get(
        "beaten_by_wide_margin", 0
    )
    if not setting_cleared:
        assert "A1" not in _pattern_ids(bias_alone)


def test_diagnosis_a3_empty_ranges_requires_high_gci_and_met_share():
    ref = {GROWTH: 2.0}  # typical width 2 pp → guide 0–10 is wide
    met_wide = [
        _row("FY22", 0.0, 10.0, 5.0),
        _row("FY23", 0.0, 10.0, 4.0),
        _row("FY24", 0.0, 10.0, 6.0),
    ]
    fire = integrity_diagnosis(met_wide, gci=88.0, setting_ref=ref)
    assert "A3" in _pattern_ids(fire)

    no_gci = integrity_diagnosis(met_wide, gci=40.0, setting_ref=ref)
    assert "A3" not in _pattern_ids(no_gci)


def test_diagnosis_a2_over_promise_requires_low_gci():
    misses = [
        _row("FY22", 12.0, 14.0, 4.0),
        _row("FY23", 12.0, 14.0, 3.0),
        _row("FY24", 12.0, 14.0, 5.0),
    ]
    fire = integrity_diagnosis(misses, gci=40.0)
    assert "A2" in _pattern_ids(fire)

    high = integrity_diagnosis(misses, gci=75.0)
    assert "A2" not in _pattern_ids(high)

    no_level = integrity_diagnosis(misses, gci=None)
    assert "A2" not in _pattern_ids(no_level)


def test_diagnosis_b1_walk_down():
    # Opening 12–14, then walk down to 8–10 (leaves prior range; dated before result)
    o = _row(
        "FY22",
        12.0,
        14.0,
        9.0,
        guidance_as_of="2021-04-15",
        as_of="2022-04-15",
        revisions=({"as_of": "2022-01-01", "guided_low": 8.0, "guided_high": 10.0},),
    )
    d = integrity_diagnosis([o], gci=70.0)
    assert "B1" in _pattern_ids(d)
    assert (d["companions"]["revision_discipline"]["left_prior_range_count"] or 0) >= 1


def test_diagnosis_b3_withdrawal_flag():
    rows = [
        _row("FY22", 8.0, 10.0, 9.0),
        _row("FY23", 8.0, 10.0, 9.5),
        _row("FY24", 8.0, 10.0, 9.2),
    ]
    d = integrity_diagnosis(rows, gci=70.0, audit_flags=("guidance_withdrawal",))
    assert "B3" in _pattern_ids(d)


def test_diagnosis_c2_unscored_basis():
    rows = [
        _row("FY22", 8.0, 10.0, 9.0),
        _row("FY23", 8.0, 10.0, 9.5),
        _row("FY24", 8.0, 10.0, 9.2),
    ]
    d = integrity_diagnosis(rows, gci=70.0, unscored_basis_n=2)
    assert "C2" in _pattern_ids(d)
    assert d["unscored_basis_n"] == 2


def test_integrity_route_passes_gci_into_diagnosis():
    body = client.get("/api/v1/index/integrity/infy", headers=DEMO).json()
    assert body["integrity_diagnosis"]["gci"] == body["integrity"]["gci"]
    assert body["integrity_diagnosis"]["part_of_gci"] is False
