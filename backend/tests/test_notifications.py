"""Event-driven delivery alerts: match, three channels, hooks, and the seat gate."""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.data import audit_log, doc_store
from app.main import app
from app.services import notifications as n
from app.services import score_ledger

client = TestClient(app)
ADMIN = {"X-API-Key": "intellens-admin"}
VIEWER = {"X-API-Key": "intellens-viewer"}
ADVICE = re.compile(r"\b(buy|sell|hold)\b", re.I)


@pytest.fixture
def isolated(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("INTELLENS_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("INTELLENS_NOTIFY_ASYNC", "0")
    return tmp_path


def _ent(**extra):
    row = {
        "user_id": "user-1",
        "org_id": "desk",
        "email": "desk@example.com",
        "coverage": {"grants": ["*"]},
    }
    row.update(extra)
    return row


def _sub(ent=None, **body):
    payload = {"scope": "company", "company_id": "infy", "channels": ["email", "sms", "push"], "phone": "+919876543210"}
    payload.update(body)
    return n.subscribe(ent or _ent(), payload)


def _gci_event(source: str, company: str = "infy", gci: float = 80.0):
    return {
        "kind": "gci.published",
        "company_id": company,
        "item_ref": f"gci:{company}",
        "source_id": source,
        "as_of": "2026-12-09",
        "gci": gci,
        "tier": "established",
        "reason": "methodology",
    }


def test_three_channels_quote_the_ledger_level_and_give_no_advice(isolated):
    _sub()
    n.add_push(_ent(), endpoint="https://push.example/browser", p256dh="aa", auth="bb")
    ids = n.emit(_gci_event("once"))
    assert n.emit(_gci_event("once")) == []
    sent = {"email": [], "sms": [], "push": []}

    def mail(*, to, subject, body, **_k):
        sent["email"].append((to, subject, body))
        return {"status": "sent"}

    def sms(*, to, body, **_k):
        sent["sms"].append((to, body))
        return {"status": "sent"}

    def push(*, endpoint, payload, **_k):
        sent["push"].append((endpoint, payload))
        return {"status": "sent"}

    report = n.dispatch(only=ids, mail=mail, sms=sms, push=push)
    assert report["sent"] == 3
    assert sent["email"][0][0] == "desk@example.com"
    assert "Infosys" in sent["email"][0][2]
    assert "80.0" in sent["email"][0][2]
    assert "gci_scoring" not in sent["email"][0][2]
    assert "not investment advice" in sent["email"][0][2].lower()
    assert ADVICE.search(sent["email"][0][2]) is None
    assert sent["sms"][0][0] == "+919876543210"
    assert "not investment advice" in sent["sms"][0][1].lower()
    assert sent["push"][0][0] == "https://push.example/browser"
    assert "80.0" in sent["push"][0][1]["body"]


def test_snapshot_reason_and_duplicate_ledger_key_do_not_notify(isolated, monkeypatch):
    _sub(channels=["email"])
    snap = score_ledger.LedgerRow(
        company_id="infy", as_of="2026-12-01", algorithm_id="gci_scoring_v4",
        dataset_version="notify", gci=80.0, prior_gci=80.0, confidence_tier="established",
        reason="snapshot", note="nightly", by="test",
    )
    assert score_ledger.append(snap) is True
    assert n.snapshot(_ent())["deliveries"] == []
    row = score_ledger.LedgerRow(
        company_id="infy", as_of="2026-12-09", algorithm_id="gci_scoring_v4",
        dataset_version="notify", gci=81.0, prior_gci=80.0, confidence_tier="established",
        reason="new_filing", note="t", by="test",
    )
    assert score_ledger.append(row) is True
    assert score_ledger.append(row) is False
    deliveries = n.snapshot(_ent())["deliveries"]
    assert len(deliveries) == 1
    assert "81.0" in deliveries[0]["body"]
    assert deliveries[0]["status"] == "queued"


def test_new_filing_notifies_once_and_coalesces_a_second_title(isolated, monkeypatch):
    monkeypatch.setattr(doc_store, "_DOCS", {"documents": [], "versions": []})
    monkeypatch.setattr(doc_store, "_INDEX", {"of": None, "len": -1})
    _sub(channels=["email"], events=["filing.stored"])
    text = "Revenue grew. The board kept the revenue-growth range."
    doc_store.upsert_document(
        company_id="infy", doc_type="concall", title="Q2 call", text=text,
        url="https://example.invalid/q2", date="2026-10-16", review_status="accepted",
    )
    doc_store.upsert_document(
        company_id="infy", doc_type="concall", title="Q2 call", text=text,
        url="https://example.invalid/q2", date="2026-10-16", review_status="accepted",
    )
    doc_store.upsert_document(
        company_id="infy", doc_type="presentation", title="Q2 slides", text=text + " Slides.",
        url="https://example.invalid/slides", date="2026-10-16", review_status="pending",
    )
    rows = [d for d in n.snapshot(_ent())["deliveries"] if d["channel"] == "email"]
    assert len(rows) == 1
    assert "Q2 call" in rows[0]["body"] and "Q2 slides" in rows[0]["body"]
    assert rows[0]["status"] == "queued"


def test_item_subscription_ignores_a_different_row(isolated):
    _sub(
        scope="item", item_kind="guidance", company_id="infy", period="FY26",
        metric="revenue_growth_pct", channels=["email"], events=["guidance.accepted"],
    )
    n.note_guidance(company_id="infy", period="FY26", metric="revenue_growth_pct", source_id="a")
    n.note_guidance(company_id="infy", period="FY25", metric="revenue_growth_pct", source_id="b")
    rows = n.snapshot(_ent())["deliveries"]
    assert len(rows) == 1
    assert "FY26" in rows[0]["body"]
    assert ADVICE.search(rows[0]["body"]) is None


def test_watchlist_scope_uses_the_seat_list(isolated, monkeypatch):
    monkeypatch.setattr(
        "app.services.session_auth.user_watchlist",
        lambda uid: ["infy"] if uid == "user-1" else [],
    )
    _sub(scope="watchlist", channels=["email"], company_id=None)
    n.emit(_gci_event("on-list", "infy"))
    n.emit(_gci_event("off-list", "tcs"))
    rows = n.snapshot(_ent())["deliveries"]
    assert len(rows) == 1
    assert rows[0]["company_id"] == "infy"


def test_hourly_cap_keeps_the_overflow_on_the_account(isolated):
    _sub(channels=["email"])
    for i in range(n.HOURLY_CAP + 1):
        n.emit(_gci_event(f"cap-{i}"))
    rows = n.snapshot(_ent(), limit=50)["deliveries"]
    assert sum(1 for r in rows if r["status"] == "queued") == n.HOURLY_CAP
    assert sum(1 for r in rows if r["status"] == "inbox") == 1


def test_label_accept_and_commitment_review_emit(isolated, monkeypatch):
    monkeypatch.setattr(audit_log, "_PATH", isolated / "audit.json")
    monkeypatch.setattr(audit_log, "_LOG", [])
    _sub(channels=["email"], events=["guidance.accepted", "commitment.updated"])
    wrote = audit_log.record_label_accept(
        company_id="infy", period="FY26", metric="revenue_growth_pct",
        submitter_id="s", reviewer_id="r",
    )
    assert wrote
    assert audit_log.record_label_accept(
        company_id="infy", period="FY26", metric="revenue_growth_pct",
        submitter_id="s", reviewer_id="r",
    ) is None
    from app.services import commitment_store

    added = commitment_store.propose(
        [{
            "company_id": "infy",
            "type": "capacity",
            "subject": "Stub plant commissioning",
            "outcome": "Stub plant is commissioned",
            "due_period": "Q3 FY26",
            "quote": "We expect the stub plant to be commissioned in Q3 FY26.",
            "source_url": "https://example.invalid/stub-concall.pdf",
            "as_of": "2025-05-01",
        }],
        proposed_by="reviewer:test",
    )
    commitment_store.review(added["added"][0], decision="accepted", reviewer="reviewer:test")
    bodies = [d["body"] for d in n.snapshot(_ent())["deliveries"]]
    assert any("FY26" in b for b in bodies)
    assert any("accepted" in b and "Stub plant" in b for b in bodies)


def test_web_push_roundtrip():
    crypto = pytest.importorskip("cryptography")
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    from app.services.web_push import encrypt, open_message

    del crypto
    private = ec.generate_private_key(ec.SECP256R1())
    public = private.public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint,
    )
    pem = private.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption(),
    )
    auth = b"0123456789abcdef"
    payload = b'{"title":"INFY","body":"A filing was stored."}'
    opened = open_message(encrypt(payload, public, auth), pem, auth)
    assert opened == payload


def test_seat_gate_check_does_not_change_a_record_and_openapi_hides_the_routes(isolated):
    ledger = Path(score_ledger._path())
    before = ledger.read_bytes() if ledger.exists() else b""
    assert client.get("/api/notifications").status_code == 401
    denied = client.post(
        "/api/notifications/subscriptions",
        json={"scope": "company", "company_id": "infy", "channels": ["email"]},
        headers=VIEWER,
    )
    assert denied.status_code == 403
    made = client.post(
        "/api/notifications/subscriptions",
        json={
            "scope": "company",
            "company_id": "infy",
            "channels": ["email"],
            "email": "desk@example.com",
        },
        headers=ADMIN,
    )
    assert made.status_code == 200, made.text
    check = client.post("/api/notifications/check", json={"channels": ["email"]}, headers=ADMIN)
    assert check.status_code == 200, check.text
    body = check.json()
    assert body["record_changed"] is False
    assert body["deliveries"][0]["status"] == "stubbed"
    assert "No company record changed" in body["deliveries"][0]["body"]
    assert (ledger.read_bytes() if ledger.exists() else b"") == before
    paths = client.get("/openapi.json").json()["paths"]
    assert "/api/notifications" not in paths
    assert client.get("/api/alerts").status_code == 200


def test_dispatch_job_drains_a_queued_row(isolated):
    from app.jobs.dispatch_notifications import main

    _sub(channels=["email"])
    n.emit(_gci_event("job"))
    assert main([]) == 0
    assert n.snapshot(_ent())["deliveries"][0]["status"] == "stubbed"


def test_preferences_send_daily_and_weekly_without_inventing_a_level(isolated):
    ent = _ent()
    snap = n.save_preferences(
        ent,
        {
            "email": "desk@example.com",
            "phone": "+919876543210",
            "ios_token": "ios-token-0123456789",
            "android_token": None,
            "stocks": [
                {"company_id": "infy", "cadence": "daily"},
                {"company_id": "tcs", "cadence": "weekly"},
            ],
        },
    )
    assert snap["ios_registered"] is True
    assert snap["android_registered"] is False
    assert snap["ios_tail"] == "6789"
    assert "ios-token-0123456789" not in json.dumps(snap)
    assert {(row["company_id"], row["cadence"]) for row in snap["schedules"]} == {
        ("infy", "daily"),
        ("tcs", "weekly"),
    }
    assert n.emit(_gci_event("digest-infy")) == []
    assert n.snapshot(ent)["deliveries"] == []

    held = json.loads((isolated / "notifications.json").read_text(encoding="utf-8"))
    at = datetime.strptime(held["events"][0]["at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    day = at + timedelta(hours=1)
    sent = []

    def mail(*, to, subject, body, **_k):
        sent.append(("email", to, subject, body))
        return {"status": "sent"}

    def sms(*, to, body, **_k):
        sent.append(("sms", to, "", body))
        return {"status": "sent"}

    def device(*, platform, token, title, body, **_k):
        sent.append((platform, token, title, body))
        return {"status": "sent"}

    ids = n.queue_due_digests(now=day)
    report = n.dispatch(only=ids, mail=mail, sms=sms, device=device)
    assert report["failed"] == 0
    emails = [row for row in sent if row[0] == "email"]
    daily = next(row for row in emails if "Daily" in row[2])
    assert "80.0" in daily[3]
    assert "no change in the delivery record" not in daily[3]
    assert not any("Weekly" in row[2] for row in emails)
    assert n.DISCLAIMER in daily[3]
    assert ADVICE.search(daily[3]) is None
    assert any(row[0] == "ios" and row[1] == "ios-token-0123456789" for row in sent)
    assert n.queue_due_digests(now=day) == []

    n.save_preferences(
        ent,
        {
            "email": "desk@example.com",
            "phone": "+919876543210",
            "stocks": [
                {"company_id": "infy", "cadence": "daily"},
                {"company_id": "tcs", "cadence": "weekly"},
            ],
        },
    )
    assert n.queue_due_digests(now=day) == []

    sent.clear()
    later = day + timedelta(days=1)
    ids_next = n.queue_due_digests(now=later)
    assert ids_next == []
    n.dispatch(only=ids_next, mail=mail, sms=sms, device=device)
    subjects = [row[2] for row in sent if row[0] == "email"]
    assert subjects == []

    with pytest.raises(ValueError, match="Unknown company"):
        n.save_preferences(ent, {"email": "desk@example.com", "stocks": [{"company_id": "not-a-company", "cadence": "daily"}]})
    with pytest.raises(ValueError, match="email"):
        n.save_preferences(
            {"user_id": "bare", "org_id": "desk", "coverage": {"grants": ["*"]}},
            {"phone": None, "stocks": [{"company_id": "infy", "cadence": "daily"}]},
        )


def test_preferences_route_is_open_to_a_signed_in_seat_and_hidden_from_guests(isolated):
    assert client.put("/api/notifications/preferences", json={"stocks": []}).status_code == 401
    saved = client.put(
        "/api/notifications/preferences",
        headers=VIEWER,
        json={
            "email": "view@example.com",
            "phone": "+919876543210",
            "ios_token": "abcdef0123456789token",
            "stocks": [{"company_id": "infy", "cadence": "weekly"}],
        },
    )
    assert saved.status_code == 200, saved.text
    body = saved.json()
    assert body["email"] == "view@example.com"
    assert body["schedules"][0]["cadence"] == "weekly"
    assert body["ios_registered"] is True
    assert "abcdef0123456789token" not in saved.text
    denied = client.post(
        "/api/notifications/subscriptions",
        json={"scope": "company", "company_id": "infy", "channels": ["email"]},
        headers=VIEWER,
    )
    assert denied.status_code == 403
    unknown = client.put(
        "/api/notifications/preferences",
        headers=VIEWER,
        json={"email": "view@example.com", "stocks": [{"company_id": "not-a-company", "cadence": "daily"}]},
    )
    assert unknown.status_code == 400
    paths = client.get("/openapi.json").json()["paths"]
    assert "/api/notifications/preferences" not in paths
