"""Razorpay TEST-mode integration via plain REST (no SDK dep needed).

create_payment_link: POST /v1/payment_links with basic auth (test keys).
verify_webhook: HMAC-SHA256 of raw body with the webhook secret.
handle_payment_event: idempotent on payment_link id — safe to re-run.
"""

import hashlib
import hmac
import os

import httpx

from src.agent.state import audit
from src.db.client import get_supabase

API_BASE = "https://api.razorpay.com/v1"


def _auth() -> tuple[str, str]:
    key_id = os.environ["RAZORPAY_KEY_ID"]
    if not key_id.startswith("rzp_test_"):
        raise RuntimeError("refusing non-TEST Razorpay key in dev")  # zero-cost hard rule
    return key_id, os.environ["RAZORPAY_KEY_SECRET"]


def create_payment_link(deal_id: str) -> str:
    """Create a TEST payment link for an approved deal. Returns the short_url."""
    sb = get_supabase()
    deal = sb.table("deals").select("*, leads(name, phone)").eq("id", deal_id).single().execute().data
    resp = httpx.post(
        f"{API_BASE}/payment_links",
        auth=_auth(),
        json={
            "amount": int(float(deal["price"]) * 100),  # paise
            "currency": "INR",
            "description": f"Website package for {deal['leads']['name']}",
            "reference_id": deal_id,  # ties webhook back to the deal
            "notify": {"sms": False, "email": False},
        },
        timeout=30,
    )
    resp.raise_for_status()
    link = resp.json()
    sb.table("payments").insert({
        "deal_id": deal_id,
        "razorpay_order_id": link["id"],
        "amount": deal["price"],
        "status": "created",
    }).execute()
    audit("system", "payment_link_created", "deal", deal_id, {"link_id": link["id"]})
    return link["short_url"]


def verify_webhook(raw_body: bytes, signature: str) -> bool:
    secret = os.environ["RAZORPAY_WEBHOOK_SECRET"]
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature or "")


def handle_payment_event(payload: dict) -> str:
    """Process payment_link.paid. Idempotent on the payment link id."""
    entity = payload["payload"]["payment_link"]["entity"]
    link_id, deal_id = entity["id"], entity["reference_id"]
    sb = get_supabase()

    # idempotency: only flip payments row that isn't already paid
    updated = (
        sb.table("payments").update({"status": "paid"})
        .eq("razorpay_order_id", link_id).neq("status", "paid").execute().data
    )
    if not updated:
        return "already processed"

    sb.table("deals").update({"status": "paid"}).eq("id", deal_id).execute()
    deal = sb.table("deals").select("lead_id").eq("id", deal_id).single().execute().data
    sb.table("events").insert({
        "type": "payment_confirmed",
        "entity_id": deal_id,
        "payload": {"deal_id": deal_id, "lead_id": deal["lead_id"], "link_id": link_id},
    }).execute()
    audit("system", "payment_confirmed", "deal", deal_id, {"link_id": link_id})
    return "ok"
