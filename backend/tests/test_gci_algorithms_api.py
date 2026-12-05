"""Workbench GCI algorithm picker: all six named methods (Canon v4 among Classics)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.services.gci_scoring import (
    CUSTOMER_CLASSIC_COMPARE_VERSIONS,
    CUSTOMER_METHOD_CODES,
    GCI_METHODS,
    algorithm_id,
    scorer_version,
)


client = TestClient(app)


def test_algorithms_requires_seat():
    r = client.get("/api/v1/companies/infy/gci/algorithms")
    assert r.status_code in (401, 403)


def test_algorithms_returns_all_six_named_methods(monkeypatch):
    monkeypatch.setenv("INTELLENS_API_KEY", "intellens-demo")
    r = client.get(
        "/api/v1/companies/infy/gci/algorithms",
        headers={"X-API-Key": "intellens-demo"},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["company_id"] == "infy"
    assert body["published"]["version"] == scorer_version()
    assert body["published"]["algorithm_id"] == algorithm_id()
    ids = [o["id"] for o in body["options"]]
    codes = {o["code"] for o in body["options"]}
    assert codes == set(CUSTOMER_METHOD_CODES) == {m["code"] for m in GCI_METHODS}
    for ver in CUSTOMER_CLASSIC_COMPARE_VERSIONS:
        assert f"classic:{ver}" in ids
    assert "classic:v3" not in ids
    assert "classic:v2" not in ids
    assert "integrity:v1" in ids
    assert "delivery:v1" in ids
    assert "core:v2.4" in ids
    assert "range:v2.4-R2" in ids
    assert "draft:v2.5" in ids
    by_code = {o["code"]: o for o in body["options"]}
    assert by_code["integrity"]["name"] == "GCI Verity"
    assert by_code["integrity"]["when_to_use"]
    assert by_code["classic"]["name"] == "GCI Canon"
    published_rows = [o for o in body["options"] if o["is_published"]]
    assert len(published_rows) == 1
    assert published_rows[0]["code"] == "integrity"
    assert "GCI Verity" in body["note"]


def test_algorithms_unknown_company_404(monkeypatch):
    monkeypatch.setenv("INTELLENS_API_KEY", "intellens-demo")
    r = client.get(
        "/api/v1/companies/no_such_company_xyz/gci/algorithms",
        headers={"X-API-Key": "intellens-demo"},
    )
    assert r.status_code == 404
