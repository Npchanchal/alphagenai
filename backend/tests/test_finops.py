"""CiteAlpha FinOps — connectors, cash, payouts, GST, lender portal."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.data.seed import reset_data
from app.main import app
from app.services import finops

client = TestClient(app)
ONESTOP = {"X-API-Key": "intellens-onestop"}
DEMO = {"X-API-Key": "intellens-demo"}


def setup_function():
    reset_data()
    # Clear any leftover FinOps files for test orgs
    root = finops._root()
    if root.exists():
        for path in root.glob("*.json"):
            path.unlink()


def test_guest_cannot_open_cash_centre():
    assert client.get("/api/finops/cash").status_code in (401, 403)


def test_demo_pilot_lacks_finops_without_grant():
    r = client.get("/api/finops/cash", headers=DEMO)
    assert r.status_code == 403


def test_cash_centre_seeds_sample_books():
    r = client.get("/api/finops/cash", headers=ONESTOP)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["data_quality"] == "sample_books"
    assert body["cash_balance"] > 0
    assert body["currency"] == "INR"
    assert any("sample" in a.lower() for a in body["alerts"])


def test_tally_connector_sync_replaces_sample_quality():
    snap = {
        "banks": [{"id": "b1", "name": "Axis", "balance": 100000, "as_of": "2026-12-01"}],
        "receivables": [{"id": "r1", "party": "Acme", "amount": 50000, "due": "2026-12-20", "aging_bucket": "0-30"}],
        "payables": [],
    }
    # Seed first
    client.get("/api/finops/cash", headers=ONESTOP)
    conn = client.post(
        "/api/finops/connectors/tally",
        headers=ONESTOP,
        json={"company_name": "Real Co", "snapshot": snap},
    )
    assert conn.status_code == 200, conn.text
    assert conn.json()["status"] == "connected"
    assert conn.json()["data_quality"] == "connector_sync"

    cash = client.get("/api/finops/cash", headers=ONESTOP).json()
    assert cash["cash_balance"] == 100000
    assert cash["data_quality"] == "connector_sync"


def test_zoho_connector_and_bank_match_accept():
    client.get("/api/finops/cash", headers=ONESTOP)
    assert client.post(
        "/api/finops/connectors/zoho",
        headers=ONESTOP,
        json={
            "company_name": "Zoho Co",
            "snapshot": {
                "banks": [{"id": "zb", "name": "SBI", "balance": 10, "as_of": "2026-12-01"}],
                "receivables": [{"id": "zar", "party": "Buyer", "amount": 999.0, "due": "2026-12-10", "aging_bucket": "0-30"}],
                "payables": [],
            },
        },
    ).status_code == 200

    stmt = client.post(
        "/api/finops/bank-statements",
        headers=ONESTOP,
        json={
            "bank_id": "zb",
            "lines": [{"id": "line1", "date": "2026-12-02", "amount": 999.0, "narration": "NEFT BUYER"}],
        },
    )
    assert stmt.status_code == 200, stmt.text
    assert stmt.json()["added"] == 1

    ws = client.get("/api/finops/workspace", headers=ONESTOP).json()
    line = next(L for L in ws["bank_lines"] if L["id"] == "line1")
    assert line["match_status"] == "suggested"
    assert line["matched_to"] == "zar"

    ok = client.post("/api/finops/matches/accept", headers=ONESTOP, json={"line_id": "line1"})
    assert ok.status_code == 200
    assert ok.json()["match_status"] == "matched"


def test_payout_requires_different_checker_and_kill_switch_blocks():
    client.get("/api/finops/cash", headers=ONESTOP)
    created = client.post(
        "/api/finops/payouts",
        headers=ONESTOP,
        json={"beneficiary": "Vendor A", "amount": 1000, "require_checker": True},
    )
    assert created.status_code == 200, created.text
    approval_id = created.json()["approval"]["id"]

    # Same API key / actor cannot approve when require_checker
    same = client.post(
        f"/api/finops/approvals/{approval_id}/decision",
        headers=ONESTOP,
        json={"decision": "approve"},
    )
    assert same.status_code == 403

    # Kill switch
    kill = client.post("/api/finops/kill-switch", headers=ONESTOP, json={"enabled": True})
    assert kill.status_code == 200
    blocked = client.post(
        "/api/finops/payouts",
        headers=ONESTOP,
        json={"beneficiary": "Vendor B", "amount": 500, "require_checker": False},
    )
    assert blocked.status_code == 423

    client.post("/api/finops/kill-switch", headers=ONESTOP, json={"enabled": False})
    # New payout without checker can be approved by same actor
    p2 = client.post(
        "/api/finops/payouts",
        headers=ONESTOP,
        json={"beneficiary": "Vendor C", "amount": 200, "require_checker": False},
    )
    aid = p2.json()["approval"]["id"]
    decided = client.post(
        f"/api/finops/approvals/{aid}/decision",
        headers=ONESTOP,
        json={"decision": "approve"},
    )
    assert decided.status_code == 200
    assert decided.json()["status"] == "approved"
    payouts = client.get("/api/finops/payouts", headers=ONESTOP).json()["payouts"]
    sent = next(p for p in payouts if p["beneficiary"] == "Vendor C")
    assert sent["status"] == "sent"


def test_gst_pack_and_lender_portal_flow(tmp_path, monkeypatch):
    monkeypatch.setenv("INTELLENS_DATA_DIR", str(tmp_path))
    # Re-import path root via reset
    reset_data()

    client.get("/api/finops/cash", headers=ONESTOP)
    gst = client.get("/api/finops/gst", headers=ONESTOP)
    assert gst.status_code == 200
    assert gst.json()["mismatches"]

    mid = gst.json()["mismatches"][0]["id"]
    assert client.post(
        f"/api/finops/gst/mismatches/{mid}/resolve",
        headers=ONESTOP,
        json={"note": "Adjusted invoice"},
    ).status_code == 200

    pack = client.post(
        "/api/finops/gst/filing-packs",
        headers=ONESTOP,
        json={"period": "2026-11"},
    )
    assert pack.status_code == 200
    assert "does not auto-file" in pack.json()["pack"]["note"]

    consent = client.post(
        "/api/finops/lender/consents",
        headers=ONESTOP,
        json={"lender_name": "Demo NBFC", "scope": ["cash", "aging", "gst"], "days": 14},
    )
    assert consent.status_code == 200, consent.text
    token = consent.json()["token"]
    consent_id = consent.json()["consent"]["id"]

    # Before share approval, portal refuses
    assert client.get(f"/api/finops/lender/pack/{token}").status_code == 403

    req = client.post(
        "/api/finops/lender/packs",
        headers=ONESTOP,
        json={"consent_id": consent_id},
    )
    assert req.status_code == 200
    aid = req.json()["approval"]["id"]
    # require_checker — approve with require_checker False path: create pack decision
    # Same actor blocked; turn off by deciding after setting require_checker... use reject then new
    # Simpler: decide_approval with require_checker true blocks same maker — patch via service
    from app.services import finops as finops_svc
    from app.services.entitlements import resolve_actor

    # Direct service approve with different actor name
    org_ent = client.get("/api/entitlements/me", headers=ONESTOP).json()
    org_id = org_ent.get("org_id") or ""
    # Find org from workspace
    ws = finops_svc.workspace(org_id) if org_id else None
    if not org_id:
        # discover from files
        files = list(Path(tmp_path, "finops").glob("*.json"))
        assert files
        import json

        org_id = json.loads(files[0].read_text())["org_id"]

    finops_svc.decide_approval(org_id, approval_id=aid, decision="approve", actor="other_reviewer@citealpha.com")

    portal = client.get(f"/api/finops/lender/pack/{token}")
    assert portal.status_code == 200, portal.text
    body = portal.json()
    assert "cash_balance" in body
    assert "underwrite" in body["disclaimer"].lower() or "credit" in body["disclaimer"].lower()
