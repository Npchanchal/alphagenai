"""Public method compare catalogue + guest method_comment feedback."""

import re

from fastapi.testclient import TestClient

from app.data.seed import reset_data
from app.main import app

client = TestClient(app)
ADMIN = {"X-API-Key": "intellens-admin"}


def setup_function() -> None:
    reset_data()


def _challenge_answer(ch: dict) -> str:
    m = re.search(r"What is (\d+) \+ (\d+)\?", ch["prompt"])
    assert m
    return str(int(m.group(1)) + int(m.group(2)))


def test_index_methods_catalogue_and_lab():
    body = client.get("/api/v1/index/methods").json()
    assert body["published"]["algorithm_id"]
    assert body["published"]["method_label"]
    assert body["note"]
    codes = {m["code"] for m in body["catalogue"]}
    assert "integrity" in codes
    assert "classic" in codes
    assert "delivery" in codes
    lab_codes = {m["code"] for m in body["lab"]["methods"]}
    assert "classic" in lab_codes
    assert body["lab"]["checks"]
    assert body["lab_cta"] == "/desk?tab=lab"
    assert "never stored" in body["note"].lower() or "never" in body["note"].lower()
    matrix = body["matrix"]
    assert len(matrix["years"]) == 5
    assert matrix["years"][0].startswith("FY")
    method_codes = [m["code"] for m in matrix["methods"]]
    assert method_codes == ["integrity", "classic", "delivery", "core", "range", "draft"]
    infy = next(c for c in matrix["companies"] if c["company_id"] == "infy")
    assert infy["by_method"]["integrity"][matrix["years"][-1]] is not None
    assert "comparison" in matrix["note"].lower()


def test_method_feedback_catalogue_and_admin_list(monkeypatch):
    monkeypatch.setattr(
        "app.services.mailer.send_mail",
        lambda **kwargs: {"status": "sent", "to": kwargs["to"]},
    )
    ch = client.get("/api/auth/abuse-challenge").json()
    res = client.post(
        "/api/public/method-feedback",
        json={
            "name": "Desk Analyst",
            "email": "desk@example.test",
            "firm": "Example Capital",
            "comment": "Integrity width charge looks right for our names.",
            "method_code": "integrity",
            "challenge_id": ch["challenge_id"],
            "challenge_answer": _challenge_answer(ch),
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["ok"] is True
    assert body["item_id"].startswith("fb_")

    listed = client.get("/api/admin/portal/feedback", headers=ADMIN)
    assert listed.status_code == 200
    items = listed.json()["items"]
    hit = next(i for i in items if i["id"] == body["item_id"])
    assert hit["kind"] == "method_comment"
    assert hit["method_code"] == "integrity"
    assert hit["email"] == "desk@example.test"
    assert hit["algorithm_id"]


def test_method_feedback_lab_code():
    ch = client.get("/api/auth/abuse-challenge").json()
    res = client.post(
        "/api/public/method-feedback",
        json={
            "name": "Quant",
            "email": "quant@example.test",
            "comment": "Lab classic beat floor of 60 matches our memo.",
            "lab_code": "classic",
            "challenge_id": ch["challenge_id"],
            "challenge_answer": _challenge_answer(ch),
        },
    )
    assert res.status_code == 200, res.text
    item_id = res.json()["item_id"]
    items = client.get("/api/admin/portal/feedback", headers=ADMIN).json()["items"]
    hit = next(i for i in items if i["id"] == item_id)
    assert hit["lab_code"] == "classic"
    assert hit["method_code"] is None


def test_method_feedback_rejects_both_or_neither_or_bad_code():
    ch = client.get("/api/auth/abuse-challenge").json()
    ans = _challenge_answer(ch)
    both = client.post(
        "/api/public/method-feedback",
        json={
            "name": "A",
            "email": "a@example.test",
            "comment": "x",
            "method_code": "integrity",
            "lab_code": "classic",
            "challenge_id": ch["challenge_id"],
            "challenge_answer": ans,
        },
    )
    assert both.status_code == 422

    ch2 = client.get("/api/auth/abuse-challenge").json()
    neither = client.post(
        "/api/public/method-feedback",
        json={
            "name": "A",
            "email": "a@example.test",
            "comment": "x",
            "challenge_id": ch2["challenge_id"],
            "challenge_answer": _challenge_answer(ch2),
        },
    )
    assert neither.status_code == 422

    ch3 = client.get("/api/auth/abuse-challenge").json()
    bad = client.post(
        "/api/public/method-feedback",
        json={
            "name": "A",
            "email": "a@example.test",
            "comment": "x",
            "method_code": "not_a_method",
            "challenge_id": ch3["challenge_id"],
            "challenge_answer": _challenge_answer(ch3),
        },
    )
    assert bad.status_code == 422


def test_methods_and_method_feedback_in_public_openapi():
    paths = client.get("/openapi.json").json()["paths"]
    assert "/api/v1/index/methods" in paths
    assert "/api/public/method-feedback" in paths
    assert "/api/v1/index/lab" not in paths
    assert "/api/v1/index/lab/run" not in paths
    assert len(paths) <= 40, len(paths)
