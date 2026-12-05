"""Admin GRIL ops catalog and runners."""

from __future__ import annotations

import pytest

from app.services import gril_jobs


@pytest.fixture(autouse=True)
def _isolate(tmp_path, monkeypatch):
    monkeypatch.setenv("INTELLENS_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTH_SQLITE_PATH", str(tmp_path / "auth.db"))
    monkeypatch.delenv("INTELLENS_GRIL_EXTENDED", raising=False)
    from app.data.seed import reset_data

    reset_data()
    yield
    reset_data()


def test_catalog_lists_cli_commands():
    cat = gril_jobs.catalog()
    ids = {j["id"] for j in cat["jobs"]}
    assert ids == {
        "gril_eval",
        "taxonomy_status",
        "gril_sweep",
        "gril_baseline",
        "extract_compare_ready",
    }
    cmds = {j["command"] for j in cat["jobs"]}
    assert "python -m app.jobs.gril_eval" in cmds
    assert "python -m app.jobs.taxonomy_governance status" in cmds
    assert "python -m app.jobs.gril_ops sweep --sample 0.05" in cmds
    assert "python -m app.jobs.gril_ops baseline --record" in cmds
    assert "python -m app.jobs.extract_model_compare ready" in cmds


def test_run_eval_and_taxonomy_status():
    eval_out = gril_jobs.run_job("gril_eval")
    assert eval_out["ok"] is True
    assert eval_out["result"]["case_count"] >= 1

    status = gril_jobs.run_job("taxonomy_status")
    assert status["ok"] is True
    assert "taxonomy_version" in status["result"]


def test_unknown_job():
    with pytest.raises(ValueError):
        gril_jobs.run_job("nope")
