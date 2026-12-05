"""AI disclosure candidates → label draft promote (workbench matrix)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.data.seed import reset_data
from app.main import app
from app.services import labeling as lbl

client = TestClient(app)


def setup_function():
    reset_data()


def test_list_ai_candidates_flattens_disclosure_blob(monkeypatch, tmp_path):
    blob = {
        "docs": {
            "doc1": {
                "url": "https://example.com/ir.pdf",
                "title": "Q4 IR",
                "date": "2025-04-15",
                "chunks": {
                    "ck1": {
                        "guidance": [
                            {
                                "metric": "revenue_growth_pct",
                                "period": "FY26",
                                "low": 2,
                                "high": 5,
                                "quote": "We guide revenue growth of 2% to 5% YoY CC.",
                            }
                        ],
                        "results": [
                            {
                                "metric": "revenue_growth_pct",
                                "period": "FY25",
                                "value": 4.7,
                                "quote": "Revenue growth of 4.7% in constant currency.",
                            }
                        ],
                    }
                },
            }
        }
    }
    monkeypatch.setattr(lbl, "_covered_period_metrics", lambda *_a, **_k: set())
    from app.services import disclosures

    monkeypatch.setattr(disclosures, "load_extracts", lambda _cid: blob)

    rows = lbl.list_ai_candidates("demo_cand", limit=50)
    assert len(rows) == 1
    row = rows[0]
    assert row["period"] == "FY26"
    assert row["metric"] == "revenue_growth_pct"
    assert row["guided_low"] == 2
    assert row["guided_high"] == 5
    assert "2% to 5%" in (row["guided_text"] or "")
    assert row["guidance_source_url"] == "https://example.com/ir.pdf"
    assert row["candidate_id"].startswith("doc1:ck1:revenue_growth_pct:FY26")


def test_list_ai_candidates_skips_when_draft_covers(monkeypatch):
    blob = {
        "docs": {
            "doc1": {
                "url": "https://example.com/a.pdf",
                "title": "IR",
                "date": "2025-01-01",
                "chunks": {
                    "ck": {
                        "guidance": [
                            {
                                "metric": "revenue_growth_pct",
                                "period": "FY26",
                                "low": 3,
                                "high": 4,
                                "quote": "Guidance of 3% to 4%.",
                            }
                        ],
                        "results": [],
                    }
                },
            }
        }
    }
    from app.services import disclosures

    monkeypatch.setattr(disclosures, "load_extracts", lambda _cid: blob)
    monkeypatch.setattr(
        lbl,
        "_covered_period_metrics",
        lambda *_a, **_k: {("FY26", "revenue_growth_pct")},
    )
    assert lbl.list_ai_candidates("demo_cand") == []


def test_promote_candidate_creates_draft(monkeypatch):
    blob = {
        "docs": {
            "doc1": {
                "url": "https://example.com/b.pdf",
                "title": "Results",
                "date": "2025-05-01",
                "chunks": {
                    "ck": {
                        "guidance": [
                            {
                                "metric": "revenue_growth_pct",
                                "period": "FY26",
                                "low": 2,
                                "high": 5,
                                "quote": "guidance of 2%-5% revenue growth YoY (CC)",
                            }
                        ],
                        "results": [],
                    }
                },
            }
        }
    }
    from app.services import disclosures

    monkeypatch.setattr(disclosures, "load_extracts", lambda _cid: blob)
    monkeypatch.setattr(lbl, "_covered_period_metrics", lambda *_a, **_k: set())

    headers = {"X-API-Key": "intellens-onestop-labeler"}
    listed = client.get("/api/labeling/candidates?company_id=infy", headers=headers)
    assert listed.status_code == 200
    cands = listed.json()["candidates"]
    assert cands
    cid = cands[0]["candidate_id"]
    promoted = client.post(
        "/api/labeling/candidates/promote",
        headers=headers,
        json={"company_id": "infy", "candidate_id": cid},
    )
    assert promoted.status_code == 200
    draft = promoted.json()["draft"]
    assert draft["status"] == "draft"
    assert draft["period"] == "FY26"
    assert draft["metric"] == "revenue_growth_pct"
    assert draft["guided_low"] == 2
    assert draft["source_url"] == "https://example.com/b.pdf"
    drafts = client.get(
        "/api/labeling/drafts?company_id=infy", headers=headers
    ).json()["drafts"]
    assert any(d["id"] == draft["id"] for d in drafts)
