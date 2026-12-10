"""Pipeline observability ledger shared by worker and Admin System."""

from __future__ import annotations

from pathlib import Path

from app.services import pipeline_runs


def test_pipeline_runs_progress_and_history(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("INTELLENS_DATA_DIR", str(tmp_path))
    pipeline_runs.set_progress(
        "india_coverage",
        {"running": True, "label": "India coverage walk", "done": 2, "total": 10},
        force=True,
    )
    live = pipeline_runs.live_progress()
    assert live["jobs"]["india_coverage"]["done"] == 2
    assert live["jobs"]["india_coverage"]["running"] is True

    row = pipeline_runs.record_run(
        "india_coverage",
        {
            "ok": True,
            "processed": 2,
            "new_filings": 1,
            "stopped": "max_companies",
            "label": "India coverage walk",
        },
    )
    assert row["job_id"] == "india_coverage"
    assert row["processed"] == 2
    assert pipeline_runs.live_progress()["jobs"].get("india_coverage") is None
    recent = pipeline_runs.recent_runs(limit=5)
    assert recent[0]["processed"] == 2
    obs = pipeline_runs.observability()
    assert obs["recent_runs"][0]["job_id"] == "india_coverage"
    assert "india_coverage" in obs["job_ids"]


def test_system_status_includes_pipeline(tmp_path: Path, monkeypatch):
    from fastapi.testclient import TestClient

    from app.data.seed import reset_data
    from app.main import app
    from app.services import session_auth

    monkeypatch.setenv("INTELLENS_DATA_DIR", str(tmp_path))
    reset_data()
    session_auth.reset_auth_store()
    pipeline_runs.record_run(
        "gci_refresh",
        {"ok": True, "pending_new": 3, "extract_batches": 1, "label": "GCI refresh"},
    )
    client = TestClient(app)
    system = client.get("/api/admin/portal/system", headers={"X-API-Key": "intellens-admin"})
    assert system.status_code == 200, system.text
    body = system.json()
    assert "pipeline" in body
    assert body["pipeline"]["recent_runs"][0]["job_id"] == "gci_refresh"
    assert "filing_archive" in body
    assert "gci_refresh" in body
