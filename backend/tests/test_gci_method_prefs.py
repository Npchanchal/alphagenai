"""Global GCI method preview preference — desk seat only; never promotes a published level."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.data.seed import reset_data
from app.main import app
from app.services.session_auth import DEFAULT_PREFS, GCI_METHOD_CODES

client = TestClient(app)
DEMO = {"X-API-Key": "intellens-demo"}


def setup_function():
    reset_data()


def _guest_token() -> str:
    return client.post("/api/auth/guest", json={"accept_terms": True}).json()["token"]


def test_default_prefs_include_gci_method():
    assert DEFAULT_PREFS["gci_method"] == "integrity"
    assert DEFAULT_PREFS["preferred_gci_method"] is None
    assert GCI_METHOD_CODES == frozenset(
        {"integrity", "classic", "delivery", "core", "range", "draft"}
    )


def test_guest_can_set_any_catalogue_method():
    token = _guest_token()
    prefs = client.put(
        "/api/auth/preferences",
        headers={"Authorization": f"Bearer {token}"},
        json={"gci_method": "core", "preferred_gci_method": "draft"},
    ).json()["preferences"]
    assert prefs["gci_method"] == "core"
    assert prefs["preferred_gci_method"] == "draft"


def test_unknown_gci_method_rejected():
    token = _guest_token()
    bad = client.put(
        "/api/auth/preferences",
        headers={"Authorization": f"Bearer {token}"},
        json={"gci_method": "not-a-method"},
    )
    assert bad.status_code == 422
    assert "gci_method" in str(bad.json())


def test_unknown_preferred_gci_method_rejected():
    token = _guest_token()
    bad = client.put(
        "/api/auth/preferences",
        headers={"Authorization": f"Bearer {token}"},
        json={"preferred_gci_method": "alpha"},
    )
    assert bad.status_code == 422


def test_core_bulk_accepts_desk_and_method_code():
    assert client.post("/api/v1/index/core/bulk", json={"company_ids": ["infy"]}).status_code in (
        401,
        403,
    )
    body = client.post(
        "/api/v1/index/core/bulk",
        headers=DEMO,
        json={"company_ids": ["infy"], "ruleset": "core"},
    ).json()
    assert body["count"] == 1
    row = body["rows"][0]
    assert row["company_id"] == "infy"
    assert row["algorithm_id"] == "gci_core_v2_4"
    assert (row.get("method") or {}).get("code") == "core"
    assert "headline_gci" in row


def test_methodology_catalogue_exposes_customer_allowlist_and_guides():
    body = client.get("/api/v1/index/methodology").json()
    codes = {m["code"] for m in body["methods"]}
    assert codes == set(GCI_METHOD_CODES)
    assert set(body["customer_method_codes"]) == set(GCI_METHOD_CODES)
    by_code = {m["code"]: m for m in body["methods"]}
    assert by_code["integrity"]["name"] == "GCI Verity"
    assert by_code["classic"]["name"] == "GCI Canon"
    assert by_code["delivery"]["name"] == "GCI Outturn"
    assert by_code["core"]["name"] == "GCI Keystone"
    assert by_code["range"]["name"] == "GCI Contour"
    assert by_code["draft"]["name"] == "GCI Prospect"
    assert by_code["integrity"]["when_to_use"]
    assert by_code["draft"]["when_to_use"]
