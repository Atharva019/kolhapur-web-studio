"""Delivery pipeline (task 3.6): paid deal → live site → REVIEW state.

Safe to re-run (idempotent): sites row is upserted, CF Pages redeploys the
same project, already-advanced lead states are skipped. Failures mark the
site failed and alert the operator; the client only ever sees "finalizing".
"""

from src.agent.state import IllegalTransition, audit, transition
from src.db.client import get_supabase
from src.factory.build import assemble
from src.factory.copy import generate_site_copy
from src.factory.deploy import deploy_site
from src.factory.spec import compile_spec

FINALIZING_MESSAGE = (
    "आम्ही तुमची वेबसाईट अंतिम करत आहोत — लवकरच लिंक पाठवतो! / "
    "We're finalizing your website — link coming shortly!"
)


def _queue_message(lead_id: str, text: str) -> None:
    get_supabase().table("events").insert({
        "type": "message_send",
        "entity_id": lead_id,
        "payload": {"lead_id": lead_id, "text": text},
    }).execute()


def _advance(lead_id: str, to_state: str) -> None:
    try:
        transition(lead_id, to_state, actor="factory", reason="delivery pipeline")
    except IllegalTransition:
        pass  # re-run or already advanced


def deliver(deal_id: str) -> str:
    """Build and deploy the site for a paid deal. Returns the live URL."""
    sb = get_supabase()
    deal = sb.table("deals").select("*, packages(name), leads(*)").eq("id", deal_id).single().execute().data
    lead = deal["leads"]
    req_rows = sb.table("requirements").select("data").eq("lead_id", lead["id"]).limit(1).execute().data
    requirements = req_rows[0]["data"] if req_rows else {}

    spec = compile_spec(lead, requirements, deal["packages"]["name"])
    copy = generate_site_copy(spec)  # falls back to safe generic copy on LLM failure
    existing = sb.table("sites").select("id").eq("deal_id", deal_id).limit(1).execute().data
    # copy stored alongside the spec so revisions can reuse it (no regeneration)
    site_row = {"template": spec.template, "config": {**spec.model_dump(), "copy": copy}, "status": "building"}
    if existing:
        sb.table("sites").update(site_row).eq("id", existing[0]["id"]).execute()
    else:
        sb.table("sites").insert({**site_row, "deal_id": deal_id}).execute()

    _advance(lead["id"], "IN_PRODUCTION")
    try:
        out_dir = assemble(spec, copy)
        url = deploy_site(out_dir, spec.slug, deal_id)
    except Exception as exc:
        sb.table("sites").update({"status": "failed"}).eq("deal_id", deal_id).execute()
        audit("factory", "build_failed", "deal", deal_id, {"error": f"{type(exc).__name__}: {exc}"[:300]})
        _queue_message(lead["id"], FINALIZING_MESSAGE)
        transition(lead["id"], "NEEDS_HUMAN", actor="factory", reason=f"build failed: {type(exc).__name__}")
        raise

    _advance(lead["id"], "REVIEW")
    _queue_message(
        lead["id"],
        f"तुमची वेबसाईट तयार आहे! / Your website is live: {url} — पाहून सांगा, बदल हवे असल्यास कळवा.",
    )
    return url
