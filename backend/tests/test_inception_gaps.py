"""Closes the inception-note gaps: host split, public numbers, quotes, silence."""

from fastapi.testclient import TestClient

from app.data.seed import reset_data
from app.main import app
from app.services import billing, orgs

client = TestClient(app)


def setup_function():
    reset_data()


def test_gci_plans_do_not_include_finops():
    demo = orgs.org_snapshot("demo")
    assert "finops" not in demo["features"]
    sister = orgs.org_snapshot("onestop-demo")
    assert "finops" in sister["features"]
    assert sister.get("finops_granted") is True


def test_public_dossier_keeps_hand_labeled_and_names_a_batch_stamp():
    body = client.get("/api/companies/infy/gci").json()
    assert body["gci_score"] is not None
    assert body["data_quality"] == "hand_labeled"
    assert body["review_stamp"] in ("batch_default", "named")
    assert body.get("reviewed_at")


def test_quote_refuses_an_unlabeled_name_and_a_missing_clause():
    blocked = billing.create_quote(
        org_id="demo",
        plan="desk",
        seats=5,
        amount_inr=225000,
        company_ids=["nse_20microns"],
        redistribution_accepted=True,
    )
    assert blocked["signable"] is False
    assert "hand-labeled" in blocked["block_reason"].lower() or "Established" in blocked["block_reason"]

    no_clause = billing.create_quote(
        org_id="demo",
        plan="desk",
        seats=5,
        amount_inr=225000,
        company_ids=["infy"],
        redistribution_accepted=False,
    )
    assert no_clause["signable"] is False
    assert "not advice" in no_clause["block_reason"]


def test_desk_quote_for_infosys_is_signable_and_records_a_payment_reference():
    quote = billing.create_quote(
        org_id="demo",
        plan="desk",
        seats=5,
        amount_inr=225000,
        company_ids=["infy"],
        redistribution_accepted=True,
        buyer_gstin="24AAAAA0000A1Z5",
    )
    assert quote["companies"][0]["labeled"] is True
    assert quote["signable"] is True
    assert quote["redistribution_clause"]
    assert quote["tax_inr"] == round(225000 * 0.18, 2)
    paid = billing.record_payment(quote["id"], org_id="demo", payment_reference="UTR123456")
    assert paid["payment_status"] == "recorded"
    assert paid["payment_reference"] == "UTR123456"


def test_ending_a_subscription_requires_a_reason():
    from fastapi import HTTPException
    import pytest

    with pytest.raises(HTTPException):
        billing.end_subscription("demo", reason="bored")
    ended = billing.end_subscription("demo", reason="coverage", note="Names we hold are not scored")
    assert ended["end_reason"] == "coverage"
    assert ended["status"] == "ended"


def test_workshop_is_two_hours():
    from app.services.pilot_checklist import WORKSHOP_SCRIPT, get_pilot_checklist

    assert sum(step["minutes"] for step in WORKSHOP_SCRIPT) == 120
    body = get_pilot_checklist("demo")
    assert body["workshop"][0]["minute"] == 0
