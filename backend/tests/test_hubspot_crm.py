"""HubSpot CRM sync is optional and never blocks pilot intake."""

from __future__ import annotations

import app.services.hubspot_crm as hubspot_crm
from app.services import pilot_request


def test_hubspot_sync_skipped_without_token(monkeypatch):
    monkeypatch.delenv("HUBSPOT_PRIVATE_APP_TOKEN", raising=False)
    monkeypatch.delenv("HUBSPOT_ACCESS_TOKEN", raising=False)
    assert hubspot_crm.configured() is False
    out = hubspot_crm.sync_pilot_request(
        {
            "name": "Ada Analyst",
            "email": "ada@example.com",
            "firm": "Example PMS",
            "role": "Analyst",
            "message": "Sensex coverage",
        }
    )
    assert out["status"] == "skipped"
    assert out["reason"] == "no_token"


def test_pilot_create_records_hubspot_skip(monkeypatch):
    monkeypatch.delenv("HUBSPOT_PRIVATE_APP_TOKEN", raising=False)
    monkeypatch.delenv("HUBSPOT_ACCESS_TOKEN", raising=False)
    monkeypatch.setattr(pilot_request, "_notify", lambda _row: None)
    row = pilot_request.create_request(
        name="Ada Analyst",
        email="ada@example-pms.com",
        firm="Example PMS",
        role="Analyst",
        team_size="1–5",
        message="Nifty banks",
    )
    assert row["hubspot"]["status"] == "skipped"
    assert row["hubspot"]["reason"] == "no_token"


def test_upsert_uses_bearer_when_token_set(monkeypatch):
    monkeypatch.setenv("HUBSPOT_PRIVATE_APP_TOKEN", "pat-test-token")
    calls: list[tuple[str, str]] = []

    def fake_request(method: str, path: str, body=None):
        calls.append((method, path))
        if path.endswith("/search"):
            return {"status": "ok", "http": 200, "body": {"results": []}}
        return {"status": "ok", "http": 201, "body": {"id": "99"}}

    monkeypatch.setattr(hubspot_crm, "_request", fake_request)
    out = hubspot_crm.upsert_pilot_contact(
        {
            "name": "Ada Analyst",
            "email": "ada@example.com",
            "firm": "Example PMS",
            "role": "Head of Research",
            "team_size": "6–15",
            "message": "Coverage ask",
        }
    )
    assert out["status"] == "ok"
    assert out["action"] == "create"
    assert out["contact_id"] == "99"
    assert any(p.endswith("/search") for _, p in calls)
    assert any(p.endswith("/contacts") for m, p in calls if m == "POST")


def test_trust_lists_hubspot_subprocessor():
    from fastapi.testclient import TestClient

    from app.main import app

    body = TestClient(app).get("/api/trust").json()
    names = [p["name"] for p in body["subprocessors"]]
    assert "HubSpot" in names
    csp = body["security"]["csp"]
    assert "js-na2.hsforms.net" in csp
    assert "forms.hsforms.com" in csp
