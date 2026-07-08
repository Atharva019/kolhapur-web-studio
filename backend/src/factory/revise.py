"""Revision flow v1 (task 3.8): consolidated change list → spec edits → redeploy.

The LLM only *maps* operator-consolidated changes onto whitelisted fields —
it never invents prices or scope. Over-allowance requests never build; the
CLI prints an upsell message for the operator instead.
"""

import json
import re

from src.agent.state import audit
from src.db.client import get_supabase
from src.factory.build import assemble
from src.factory.copy import generate_site_copy, _extract_json
from src.factory.deploy import deploy_site
from src.factory.spec import compile_spec
from src.llm.provider import get_llm

REQ_KEYS = {"menu_items", "style", "photo_paths", "pages"}
COPY_KEYS = {"tagline", "about", "menu_descriptions"}

MAP_PROMPT = """You update a small-business website's structured config from a client's change list.
Current data: {current}
Requested changes:
{changes}

Return ONLY a JSON object, keys limited to:
- "requirements": object with any of {req_keys}
- "copy": object with any of {copy_keys}
Include only fields that actually change. If a request is outside these fields
(new pages beyond package, integrations, redesigns), put a short note in "out_of_scope" instead."""

UPSELL = ("Revision allowance used up for this package. Operator: offer a paid revision "
          "or an upgrade — do NOT build for free.")


class RevisionError(Exception):
    pass


def map_changes(current: dict, changes: str) -> dict:
    """LLM call: change list → whitelisted edits. Raises RevisionError on junk output."""
    raw = get_llm().invoke(MAP_PROMPT.format(
        current=json.dumps(current, ensure_ascii=False),
        changes=changes,
        req_keys=sorted(REQ_KEYS),
        copy_keys=sorted(COPY_KEYS),
    )).content
    try:
        data = _extract_json(raw)
    except Exception as exc:
        raise RevisionError(f"unusable LLM mapping: {exc}") from exc
    return {
        "requirements": {k: v for k, v in (data.get("requirements") or {}).items() if k in REQ_KEYS},
        "copy": {k: v for k, v in (data.get("copy") or {}).items() if k in COPY_KEYS},
        "out_of_scope": data.get("out_of_scope") or "",
    }


def allowance(deal: dict) -> int:
    base = int(deal["packages"]["features"].get("revisions", 0))
    return base + int((deal.get("flex") or {}).get("revisions", 0))


def revise(deal_id: str, changes: str) -> str:
    """Apply one revision to a delivered site. Returns the redeployed URL."""
    sb = get_supabase()
    deal = (sb.table("deals").select("*, packages(name, features), leads(*)")
            .eq("id", deal_id).single().execute().data)
    if deal["revisions_used"] >= allowance(deal):
        raise RevisionError(UPSELL)

    lead = deal["leads"]
    req_rows = sb.table("requirements").select("id,data").eq("lead_id", lead["id"]).limit(1).execute().data
    requirements = req_rows[0]["data"] if req_rows else {}

    edits = map_changes(requirements, changes)
    if edits["out_of_scope"]:
        audit("ops", "revision_out_of_scope", "deal", deal_id, {"note": edits["out_of_scope"]})
    if not edits["requirements"] and not edits["copy"]:
        raise RevisionError("no applicable edits mapped — revision not counted")

    requirements = {**requirements, **edits["requirements"]}
    if req_rows:
        sb.table("requirements").update({"data": requirements}).eq("id", req_rows[0]["id"]).execute()
    else:
        sb.table("requirements").insert({"lead_id": lead["id"], "data": requirements}).execute()

    spec = compile_spec(lead, requirements, deal["packages"]["name"])
    site_rows = sb.table("sites").select("id, config").eq("deal_id", deal_id).limit(1).execute().data
    stored = ((site_rows[0].get("config") or {}).get("copy")) if site_rows else None
    # ponytail: one-time generate_site_copy backfill for sites delivered before copy storage
    base_copy = stored if stored else generate_site_copy(spec)
    copy = {**base_copy, **edits["copy"]}
    out_dir = assemble(spec, copy)
    url = deploy_site(out_dir, spec.slug, deal_id)
    if site_rows:  # persist merged copy so the next revision reuses it too
        sb.table("sites").update({"config": {**spec.model_dump(), "copy": copy}}).eq("id", site_rows[0]["id"]).execute()

    sb.table("deals").update({"revisions_used": deal["revisions_used"] + 1}).eq("id", deal_id).execute()
    audit("ops", "revision_applied", "deal", deal_id,
          {"used": deal["revisions_used"] + 1, "of": allowance(deal), "edits": list(edits["requirements"]) + list(edits["copy"])})
    return url
