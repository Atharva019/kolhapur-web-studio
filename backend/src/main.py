import hmac
import json
import logging
import os
import urllib.request

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.agent.state import PIPELINE, IllegalTransition, transition
from src.db.client import get_supabase
from src.metrics import funnel_counts

app = FastAPI(title="ai-website-agent")
log = logging.getLogger(__name__)

app.add_middleware(  # dashboard origins: dev server by default, Pages URL in prod via env
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    try:
        get_supabase().table("packages").select("id").limit(1).execute()
    except Exception:
        log.exception("health check: db unreachable")  # details stay server-side
        raise HTTPException(status_code=503, detail="db unreachable")
    return {"status": "ok", "db": True}


# ---------- chat ----------

class ChatIn(BaseModel):
    text: str


@app.post("/chat/{lead_id}")
def chat(lead_id: str, body: ChatIn):
    from src.agent.runner import run_agent  # lazy: keeps /health fast to import

    try:
        return {"reply": run_agent(lead_id, body.text)}
    except Exception:
        log.exception("agent failed")
        raise HTTPException(status_code=500, detail="agent error")


# ---------- public website intake (brand page form) ----------

class IntakeIn(BaseModel):
    name: str
    email: str
    message: str
    services: list[str] = []


def validate_intake(body: IntakeIn) -> tuple[str, str, str]:
    """Trust-boundary checks for the public form. Returns stripped (name, email, message)."""
    name, email, message = body.name.strip(), body.email.strip(), body.message.strip()
    if not (name and email and message):
        raise HTTPException(status_code=422, detail="name, email and message are required")
    if len(name) > 120 or len(email) > 254 or len(message) > 2000:
        raise HTTPException(status_code=422, detail="field too long")
    if "@" not in email or " " in email:
        raise HTTPException(status_code=422, detail="invalid email")
    if len(body.services) > 12 or any(len(s) > 40 for s in body.services):
        raise HTTPException(status_code=422, detail="bad services list")
    return name, email, message


@app.post("/leads/intake")
def leads_intake(body: IntakeIn):
    """Public: webcraft.in contact form -> lead + first agent turn. Returns lead_id for /chat."""
    name, email, message = validate_intake(body)
    from src.agent.runner import run_agent
    from src.agent.tools import save_requirement

    sb = get_supabase()
    # ponytail: dedupe by (name, source) — no email column on leads; resubmits resume the same conversation
    existing = sb.table("leads").select("id").eq("name", name).eq("source", "website").limit(1).execute().data
    if existing:
        lead_id = existing[0]["id"]
    else:
        lead_id = sb.table("leads").insert({
            "name": name, "source": "website", "status": "COLD",
            "language": "en", "score": 90, "has_website": False,
        }).execute().data[0]["id"]
        save_requirement(lead_id, "contact_email", email)
        if body.services:
            save_requirement(lead_id, "interested_in", ", ".join(body.services))
        advance_to(lead_id, "QUALIFYING", actor="system")  # inbound: skip the outreach states

    first = message + (f"\n\n(Selected on the website: {', '.join(body.services)})" if body.services else "")
    try:
        reply = run_agent(lead_id, first)
    except Exception:
        log.exception("intake agent failed")
        reply = "Thanks! Your details are with our team — expect a reply within 24 hours."
    return {"lead_id": lead_id, "reply": reply}


# ---------- admin (basic env-password auth for now) ----------

def check_admin(password: str | None) -> None:
    expected = os.environ.get("ADMIN_PASSWORD", "")
    if not expected or not hmac.compare_digest(password or "", expected):
        raise HTTPException(status_code=401, detail="bad admin password")


def advance_to(lead_id: str, target: str, actor: str) -> None:
    """Walk the linear pipeline one legal step at a time until target."""
    sb = get_supabase()
    for _ in PIPELINE:
        current = sb.table("leads").select("status").eq("id", lead_id).single().execute().data["status"]
        if current == target or current not in PIPELINE:
            return
        if PIPELINE.index(current) > PIPELINE.index(target):
            return
        transition(lead_id, PIPELINE[PIPELINE.index(current) + 1], actor=actor, reason=f"advance to {target}")


@app.get("/admin/deals")
def admin_deals(x_admin_password: str | None = Header(default=None)):
    check_admin(x_admin_password)
    deals = (
        get_supabase().table("deals")
        .select("*, packages(name, price_min, price_max, features), leads(id, name, phone, status)")
        .in_("status", ["proposed", "pending_approval"])
        .order("created_at", desc=True)
        .execute()
        .data
    )
    return deals


@app.get("/admin/overview")
def admin_overview(x_admin_password: str | None = Header(default=None)):
    """Everything the Today tab needs in one call: funnel, escalations, outreach queue."""
    check_admin(x_admin_password)
    sb = get_supabase()
    leads = sb.table("leads").select("id, name, phone, status, score, category, language").execute().data
    previews = {p["lead_id"]: p for p in
                sb.table("sites").select("lead_id, url, status").eq("kind", "preview").execute().data}

    def preview_fields(lead_id):
        p = previews.get(lead_id)
        return {"preview_url": p["url"] if p and p["status"] == "deployed" else None,
                "preview_status": p["status"] if p else None}

    statuses = [l["status"] for l in leads]
    queue = sorted((l for l in leads if l["status"] == "COLD"), key=lambda l: l["score"] or 0, reverse=True)[:10]
    return {
        "funnel": dict(funnel_counts(statuses)),
        "escaped": {s: statuses.count(s) for s in ("NEEDS_HUMAN", "DEAD", "OPTED_OUT") if s in statuses},
        "total": len(leads),
        "needs_human": [l for l in leads if l["status"] == "NEEDS_HUMAN"],
        "queue": [{**l, **preview_fields(l["id"])} for l in queue],
    }


@app.get("/admin/leads")
def admin_leads(x_admin_password: str | None = Header(default=None)):
    """Every non-COLD lead with its preview site + deal/payment state. 3 queries, merged here."""
    check_admin(x_admin_password)
    sb = get_supabase()
    leads = (sb.table("leads").select("id, name, phone, status, score, category")
             .neq("status", "COLD").order("updated_at", desc=True).execute().data)
    previews = {s["lead_id"]: {"status": s["status"], "url": s["url"]}
                for s in sb.table("sites").select("lead_id, status, url").eq("kind", "preview").execute().data}
    deals = {}
    for d in (sb.table("deals").select("id, lead_id, price, status, payments(status)")
              .neq("status", "rejected").execute().data):
        pay_statuses = [p["status"] for p in d.get("payments") or []]
        deals[d["lead_id"]] = {
            "id": d["id"], "price": d["price"], "status": d["status"],
            "payment_status": "paid" if "paid" in pay_statuses else (pay_statuses[0] if pay_statuses else None),
        }
    return [{**l, "preview": previews.get(l["id"]), "deal": deals.get(l["id"])} for l in leads]


def dispatch_cloud_worker() -> None:
    """Fire-and-forget wake of the GitHub Actions builder; its hourly schedule is the fallback."""
    repo = os.environ.get("GITHUB_REPO", "")
    token = os.environ.get("GITHUB_DISPATCH_TOKEN", "")
    if not (repo and token):
        return
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/dispatches",
        data=json.dumps({"event_type": "preview-worker"}).encode(),
        headers={"Authorization": f"Bearer {token}",
                 "Accept": "application/vnd.github+json",
                 "User-Agent": "kws-backend"},
        method="POST",
    )
    try:
        urllib.request.urlopen(req, timeout=5)
    except Exception:
        log.warning("cloud worker dispatch failed — hourly schedule will catch up")


@app.post("/admin/leads/{lead_id}/preview")
def request_preview(lead_id: str, x_admin_password: str | None = Header(default=None)):
    """Queue a preview build and wake a builder (cloud Action, or local worker if running)."""
    check_admin(x_admin_password)
    from src.factory.preview import queue_preview

    queue_preview(lead_id)
    dispatch_cloud_worker()
    return {"status": "queued"}


@app.get("/admin/autopilot")
def admin_autopilot(x_admin_password: str | None = Header(default=None)):
    """Daily preview counter + buffer state for the dashboard card."""
    check_admin(x_admin_password)
    from src.factory.autopilot import autopilot_status

    s = autopilot_status()
    s["remaining_cold"] = len(s.pop("candidates"))
    return s


@app.post("/admin/autopilot/tick")
def admin_autopilot_tick(x_admin_password: str | None = Header(default=None)):
    """Queue the next batch now instead of waiting for the worker's ~60s tick."""
    check_admin(x_admin_password)
    from src.factory.autopilot import autopilot_tick

    queued = autopilot_tick()
    if queued:
        dispatch_cloud_worker()
    return {"queued": queued}


class TransitionIn(BaseModel):
    to: str
    reason: str = "operator via dashboard"


@app.post("/admin/leads/{lead_id}/transition")
def admin_transition(lead_id: str, body: TransitionIn, x_admin_password: str | None = Header(default=None)):
    check_admin(x_admin_password)
    try:
        transition(lead_id, body.to, actor="operator", reason=body.reason)
    except IllegalTransition as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return {"status": body.to}


@app.get("/admin/transcript/{lead_id}")
def admin_transcript(lead_id: str, x_admin_password: str | None = Header(default=None)):
    check_admin(x_admin_password)
    rows = get_supabase().table("conversations").select("messages").eq("lead_id", lead_id).limit(1).execute().data
    return {"messages": rows[0]["messages"] if rows else []}


class ApproveIn(BaseModel):
    price: float | None = None  # operator may edit price before approving


@app.post("/admin/deals/{deal_id}/approve")
def approve_deal(deal_id: str, body: ApproveIn, x_admin_password: str | None = Header(default=None)):
    check_admin(x_admin_password)
    from src.billing.razorpay import create_payment_link

    sb = get_supabase()
    deal = sb.table("deals").select("*").eq("id", deal_id).single().execute().data
    update = {"status": "approved", "approved_by": "operator"}
    if body.price is not None:
        update["price"] = body.price
    sb.table("deals").update(update).eq("id", deal_id).execute()

    link = create_payment_link(deal_id)
    sb.table("events").insert({
        "type": "message_send",
        "entity_id": deal["lead_id"],
        "payload": {"lead_id": deal["lead_id"],
                    "text": f"Great news — you're approved! Complete the payment here to get started: {link}"},
    }).execute()
    try:
        advance_to(deal["lead_id"], "PAYMENT_SENT", actor="operator")
    except IllegalTransition:
        log.warning("could not advance lead %s to PAYMENT_SENT", deal["lead_id"])
    return {"status": "approved", "payment_link": link}


@app.post("/admin/deals/{deal_id}/reject")
def reject_deal(deal_id: str, x_admin_password: str | None = Header(default=None)):
    check_admin(x_admin_password)
    sb = get_supabase()
    deal = sb.table("deals").select("lead_id").eq("id", deal_id).single().execute().data
    sb.table("deals").update({"status": "rejected"}).eq("id", deal_id).execute()
    transition(deal["lead_id"], "NEEDS_HUMAN", actor="operator", reason="deal rejected")
    return {"status": "rejected"}


# ---------- razorpay webhook ----------

@app.post("/webhooks/razorpay")
async def razorpay_webhook(request: Request, x_razorpay_signature: str | None = Header(default=None)):
    from src.billing.razorpay import handle_payment_event, verify_webhook

    raw = await request.body()
    if not verify_webhook(raw, x_razorpay_signature or ""):
        raise HTTPException(status_code=400, detail="bad signature")
    payload = await request.json()
    if payload.get("event") != "payment_link.paid":
        return {"status": "ignored"}
    result = handle_payment_event(payload)
    if result == "ok":
        entity = payload["payload"]["payment_link"]["entity"]
        deal = get_supabase().table("deals").select("lead_id").eq("id", entity["reference_id"]).single().execute().data
        try:
            advance_to(deal["lead_id"], "PAID", actor="system")
        except IllegalTransition:
            log.warning("could not advance lead %s to PAID", deal["lead_id"])
    return {"status": result}
