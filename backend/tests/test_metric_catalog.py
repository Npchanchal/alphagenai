"""Metric catalog + source policy tests."""

import pytest
from fastapi.testclient import TestClient

from app.data.metric_catalog import (
    METRICS,
    build_metric_relevance,
    metric_relevance_for_company,
    normalize_metric,
    require_metric,
    suggest_metrics,
)
from app.data.source_policy import is_allowed_for_gci, require_gci_source
from app.main import app
from app.services.extraction import extract_guidance


client = TestClient(app)


def test_catalog_size():
    assert len(METRICS) >= 12


def test_normalize_aliases():
    assert normalize_metric("capex_inr_cr") == "capex_guidance"
    assert normalize_metric("yoy_revenue_pct") == "revenue_growth_pct"
    assert normalize_metric("pat_margin_pct") == "net_margin_pct"
    assert normalize_metric("wc_days") == "wc_days"
    assert normalize_metric("working_capital_days") == "wc_days"
    assert normalize_metric("totally_fake_metric_xyz") is None


def test_seed_and_provisional_metrics_in_catalog():
    from app.data.metric_catalog import get_metric
    from app.data.seed import get_data
    from app.services.provisional_gci import make_provisional_outcomes

    data = get_data()
    for rows in data["outcomes"].values():
        for r in rows:
            assert get_metric(r["metric"]) is not None, r["metric"]
    for o in make_provisional_outcomes("nse_abdl", "ABDL"):
        assert get_metric(o.metric) is not None, o.metric


def test_listing_pit_history_not_404():
    res = client.get("/api/companies/nse_abdl/gci/history")
    assert res.status_code == 200
    assert res.json() == []


def test_require_metric_rejects():
    with pytest.raises(ValueError):
        require_metric("not_a_real_metric")
    assert "revenue" in ",".join(suggest_metrics("revenue growth"))


def test_extract_normalizes_capex():
    text = "Management guided capex 2000 – 2500 for the year"
    rows = extract_guidance(text, company_id="infy", period="FY26")
    assert rows
    assert all(r["metric"] in {m["id"] for m in METRICS} for r in rows)


def test_source_policy():
    assert is_allowed_for_gci("transcript")
    assert not is_allowed_for_gci("technical")
    assert not is_allowed_for_gci("audio_raw")
    with pytest.raises(ValueError):
        require_gci_source("shenanigan")


def test_api_metrics():
    res = client.get("/api/metrics")
    assert res.status_code == 200
    body = res.json()
    assert body["count"] >= 12
    assert any(m["id"] == "revenue_growth_pct" for m in body["metrics"])


def test_api_metric_detail():
    res = client.get("/api/metrics/revenue_growth_pct")
    assert res.status_code == 200
    assert res.json()["unit"] == "pct"


def test_alphahunter_rejects_unknown_metric():
    res = client.post(
        "/api/import/alphahunter",
        headers={"X-API-Key": "intellens-demo"},
        json={
            "merge_into_company": "infy",
            "facts": [
                {
                    "period": "FY25",
                    "metric": "made_up_kpi_zzz",
                    "guided_value": 5,
                    "actual_value": 4,
                    "guidance_change": "bad metric",
                }
            ],
        },
    )
    assert res.status_code == 400


def test_media_stub():
    res = client.post(
        "/api/ingest/media",
        headers={"X-API-Key": "intellens-demo"},
        json={"company_id": "infy", "media_type": "audio", "note": "Q2 concall"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "accepted_stub"
    assert body["scored_from"] == "transcript_only"


def test_meta_has_policy():
    res = client.get("/api/meta")
    assert res.status_code == 200
    body = res.json()
    assert body["gci_metric_count"] >= 12
    assert "transcript" in body["gci_source_policy"].lower()


def test_metric_relevance_infosys_it():
    """IT Services: revenue CC drives the level; thin margin is context; R&D is a sector gap."""
    from app.data.seed import get_outcomes, list_companies
    from app.services.guidance_flags import score_meta

    company = next(c for c in list_companies() if c["id"] == "infy")
    outcomes = get_outcomes("infy")
    meta = score_meta(outcomes, company_id="infy", data_quality=company.get("data_quality"))
    rel = metric_relevance_for_company(
        "infy",
        sector=company.get("sector"),
        by_metric=meta.get("by_metric"),
        context_metrics=meta.get("context_metrics"),
        periods_by_metric=meta.get("periods_by_metric"),
        outcomes=outcomes,
    )
    assert rel["sector"] == "IT Services"
    assert rel["primary_metric"] == "revenue_growth_cc_pct"
    assert rel["primary_metric_gci"] == pytest.approx(80.0, abs=0.1)
    assert any(g["metric"] == "rd_spend_pct_of_revenue" for g in rel["gaps"])
    assert any(c["metric"] == "operating_margin_pct" for c in rel["context"])
    # Gaps are coverage, not invented misses — no score attached.
    for g in rel["gaps"]:
        if g["metric"] == "rd_spend_pct_of_revenue":
            assert g.get("gap_reason") == "unscored_sector_metric"
            assert g.get("gci") is None


def test_metric_relevance_bank_nim_fixture():
    rel = build_metric_relevance(
        "Banks",
        by_metric={"nim_pct": 70.0},
        periods_by_metric={"nim_pct": 3},
        context_metrics={},
    )
    assert rel["primary_metric"] == "nim_pct"
    assert rel["primary_metric_gci"] == 70.0
    assert any(e["metric"] == "nim_pct" for e in rel["expected"])
    assert rel["metric_gap_count"] >= 1  # loan_growth / other sector tags still open


def test_api_dossier_includes_metric_relevance():
    res = client.get("/api/companies/infy/gci")
    assert res.status_code == 200
    body = res.json()
    assert "metric_relevance" in body
    mr = body["metric_relevance"]
    assert mr["primary_metric"] == "revenue_growth_cc_pct"
    assert mr["primary_metric_gci"] == pytest.approx(80.0, abs=0.1)
    assert isinstance(mr.get("gaps"), list)
    rows = client.get("/api/companies?market=IN&index=SENSEX&limit=50").json()
    infy = next(r for r in rows if r["id"] == "infy")
    assert infy.get("primary_metric") == "revenue_growth_cc_pct"
    assert infy.get("primary_metric_gci") == pytest.approx(80.0, abs=0.1)
    assert "metric_gap_count" in infy
