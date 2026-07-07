import hashlib
import hmac
import json
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

import src.billing.razorpay as billing
from src.main import app

client = TestClient(app)


def _sign(body: bytes, secret: str = "whsec") -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def _paid_event(link_id="plink_1", deal_id="deal-1") -> dict:
    return {"event": "payment_link.paid",
            "payload": {"payment_link": {"entity": {"id": link_id, "reference_id": deal_id}}}}


def test_verify_webhook_roundtrip(monkeypatch):
    monkeypatch.setenv("RAZORPAY_WEBHOOK_SECRET", "whsec")
    body = json.dumps(_paid_event()).encode()
    assert billing.verify_webhook(body, _sign(body))
    assert not billing.verify_webhook(body, "wrong")
    assert not billing.verify_webhook(body, "")


def test_webhook_rejects_bad_signature(monkeypatch):
    monkeypatch.setenv("RAZORPAY_WEBHOOK_SECRET", "whsec")
    r = client.post("/webhooks/razorpay", json=_paid_event(),
                    headers={"X-Razorpay-Signature": "forged"})
    assert r.status_code == 400


def test_webhook_ignores_other_events(monkeypatch):
    monkeypatch.setenv("RAZORPAY_WEBHOOK_SECRET", "whsec")
    body = json.dumps({"event": "payment.captured"}).encode()
    r = client.post("/webhooks/razorpay", content=body,
                    headers={"X-Razorpay-Signature": _sign(body), "Content-Type": "application/json"})
    assert r.json() == {"status": "ignored"}


def test_handle_payment_event_idempotent():
    sb = MagicMock()
    # first call: update matches a row; second: nothing left to update
    sb.table.return_value.update.return_value.eq.return_value.neq.return_value.execute.side_effect = [
        MagicMock(data=[{"id": "pay-1"}]),
        MagicMock(data=[]),
    ]
    sb.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value.data = {
        "lead_id": "lead-1"
    }
    with patch.object(billing, "get_supabase", return_value=sb), patch.object(billing, "audit"):
        assert billing.handle_payment_event(_paid_event()) == "ok"
        assert billing.handle_payment_event(_paid_event()) == "already processed"


def test_create_payment_link_refuses_live_keys(monkeypatch):
    monkeypatch.setenv("RAZORPAY_KEY_ID", "rzp_live_XXX")
    monkeypatch.setenv("RAZORPAY_KEY_SECRET", "s")
    sb = MagicMock()
    sb.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value.data = {
        "price": 5000, "leads": {"name": "X", "phone": ""}}
    with patch.object(billing, "get_supabase", return_value=sb):
        try:
            billing.create_payment_link("deal-1")
            assert False, "should refuse live keys"
        except RuntimeError as e:
            assert "TEST" in str(e)


def test_admin_requires_password(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "pw")
    assert client.get("/admin/deals").status_code == 401
    assert client.get("/admin/deals", headers={"X-Admin-Password": "wrong"}).status_code == 401


def test_admin_rejects_when_password_unset(monkeypatch):
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    assert client.get("/admin/deals", headers={"X-Admin-Password": ""}).status_code == 401


def test_overview_and_transition_require_password(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "pw")
    assert client.get("/admin/overview").status_code == 401
    assert client.post("/admin/leads/x/transition", json={"to": "CONTACTED"}).status_code == 401

