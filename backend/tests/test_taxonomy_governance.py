"""GRIL §5 taxonomy fill, formalisation, ops governance, eval — published GCI unchanged."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.data.metric_catalog import (
    TAXONOMY_VERSION,
    formalisation_complete,
    get_metric,
    metrics_for_market,
    with_formalisation,
)
from app.jobs import gril_eval
from app.services import gril, taxonomy_governance as tg
from app.services.feature_flags import gril_extended_enabled
from app.services.gci_scoring import QUAL_COMPOSITE_PUBLISH_APPROVED, algorithm_id


@pytest.fixture(autouse=True)
def _isolate(tmp_path, monkeypatch):
    monkeypatch.setenv("INTELLENS_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTH_SQLITE_PATH", str(tmp_path / "auth.db"))
    monkeypatch.delenv("INTELLENS_GRIL_EXTENDED", raising=False)
    from app.data.seed import reset_data

    reset_data()
    yield
    reset_data()


def test_section5_metrics_exist_but_hidden_until_extended():
    for mid in (
        "gross_sales",
        "gross_profit",
        "net_sales",
        "pat_guidance",
        "capital_employed",
        "operating_cash_flow",
        "dividends_paid",
    ):
        row = get_metric(mid)
        assert row is not None
        assert row.get("gril_extended") is True
        assert formalisation_complete(row) is True

    ids = {m["id"] for m in metrics_for_market("IN")}
    assert "gross_profit" not in ids
    assert "revenue_growth_pct" in ids

    ext = {m["id"] for m in metrics_for_market("IN", include_gril_extended=True)}
    assert "gross_profit" in ext
    assert "net_sales" in ext


def test_formalisation_payload_on_catalog_row():
    row = with_formalisation(get_metric("gross_profit"))
    assert row["taxonomy_version"] == TAXONOMY_VERSION
    assert row["formalisation"]["complete"] is True
    assert row["formalisation"]["definition"]
    assert row["formalisation"]["reconciliation"]


def test_qual_composite_approved_integrity_still_published(monkeypatch):
    assert QUAL_COMPOSITE_PUBLISH_APPROVED is True
    monkeypatch.delenv("INTELLENS_GRIL_EXTENDED", raising=False)
    assert gril_extended_enabled() is False
    guard = tg.publish_path_gril_safe()
    assert guard["ok"] is True
    assert guard["qual_composite_publish_approved"] is True
    assert guard["qual_composite_is_shadow"] is False
    # Published customer headline stays Integrity until CORE_ENGINE_APPROVED.
    assert algorithm_id() == "gci_integrity_v1"

    monkeypatch.setenv("INTELLENS_GRIL_EXTENDED", "1")
    guard_on = tg.publish_path_gril_safe()
    assert guard_on["ok"] is True
    assert guard_on["gril_extended_on_publish_path"] is True


def test_formula_signoff_and_quarterly_review(tmp_path):
    entry = tg.record_formula_signoff("gross_profit", by="accounting:rk", note="OK")
    assert entry["metric_id"] == "gross_profit"
    assert tg.formula_link_signed_off("gross_profit") is True
    unsigned = {r["metric_id"] for r in tg.unsigned_formula_metrics()}
    assert "gross_profit" not in unsigned

    review = tg.record_quarterly_review(by="methodology:owner", note="Q lookback", lookback_quarters=4)
    assert review["lookback_quarters"] == 4
    status = tg.taxonomy_status()
    assert status["last_review"]["by"] == "methodology:owner"
    assert status["formula_signoff_count"] >= 1


def test_retro_identify_refuses_publish_flag():
    with pytest.raises(ValueError, match="change control"):
        tg.retro_identify(
            metric_id="gross_profit",
            statement_keys=[{"company_id": "infy", "period": "FY24"}],
            by="methodology:owner",
            publish=True,
        )
    hit = tg.retro_identify(
        metric_id="gross_profit",
        statement_keys=[{"company_id": "infy", "period": "FY24", "source_url": "https://example.invalid/x"}],
        by="methodology:owner",
    )
    assert hit["in_published_gci"] is False
    assert hit["count"] == 1


def test_classify_new_section5_levels():
    gp = gril.classify(metric="gross_profit", value=12000, period="FY26", extended=True)
    assert gp["relevance_class"] == gril.RELEVANCE_DIRECT
    assert gp["formula_link"]["part"] == gril.PART_NUMERATOR

    ce = gril.classify(metric="capital_employed", value=50000, period="FY26", extended=True)
    assert ce["relevance_class"] == gril.RELEVANCE_DIRECT
    assert ce["formula_link"]["part"] == gril.PART_DENOMINATOR


def test_gril_eval_golden_meets_targets():
    cases_path = Path(__file__).parent / "golden" / "gril_cases.json"
    report = gril_eval.evaluate_cases(json.loads(cases_path.read_text())["cases"])
    assert report["pass"]["recall"] is True
    assert report["pass"]["precision"] is True
    assert report["pass"]["field_accuracy"] is True
    assert report["recall_direct"] >= 0.95
    assert report["precision_direct"] >= 0.90


def test_gril_ops_baseline_and_sweep(tmp_path):
    from app.jobs import gril_ops

    base = gril_ops.cost_latency_baseline(record=True, docs=0, note="unit")
    assert base["recorded"] is True
    assert "compare_job" in base

    sweep = gril_ops.no_detection_sweep(sample_frac=1.0, seed=1)
    assert "pool_size" in sweep
    assert sweep["sample_frac"] == 1.0


def test_extract_model_compare_ready():
    from app.jobs import extract_model_compare as emc

    status = emc.readiness()
    assert "runnable" in status
    assert "blocked_reason" in status or status["runnable"] is True
