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
