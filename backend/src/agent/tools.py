"""Agent tools. Pure functions (wrapped as LangChain tools in runner.py).

Every call writes audit_log. All price/feature facts come from the packages
table — the LLM never invents numbers, and propose_deal re-validates
server-side so a jailbroken model still can't create an out-of-bounds deal.
"""

from src.agent.state import audit, transition
from src.db.client import get_supabase

ALLOWED_FLEX_KEYS = {"pages", "revisions"}
ALLOWED_FLEX_VALUES = {-1, 0, 1}


def get_packages(lead_id: str) -> list[dict]:
    """Active package tiers available for this lead's region."""
    sb = get_supabase()
    lead = sb.table("leads").select("city,region").eq("id", lead_id).single().execute().data
    q = sb.table("packages").select("name,price_min,price_max,features").eq("active", True)
    rows = q.execute().data
    # packages with city/region null are available everywhere
    rows = [
        p for p in rows
        if not p.get("city") or p["city"] == lead["city"]
    ]
    audit("agent", "get_packages", "lead", lead_id, {"returned": [p["name"] for p in rows]})
    return rows


def save_requirement(lead_id: str, field: str, value: str) -> str:
    """Upsert one field into the lead's requirements record."""
    sb = get_supabase()
    existing = sb.table("requirements").select("id,data").eq("lead_id", lead_id).limit(1).execute().data
    if existing:
        data = {**existing[0]["data"], field: value}
        sb.table("requirements").update({"data": data}).eq("id", existing[0]["id"]).execute()
    else:
        sb.table("requirements").insert({"lead_id": lead_id, "data": {field: value}}).execute()
    audit("agent", "save_requirement", "lead", lead_id, {"field": field, "value": value})
    return f"saved {field}"


def flag_human(lead_id: str, reason: str) -> str:
    """Escalate this lead to a human operator. Idempotent: re-flagging is a no-op."""
    sb = get_supabase()
    current = sb.table("leads").select("status").eq("id", lead_id).single().execute().data["status"]
    if current == "NEEDS_HUMAN":
        audit("agent", "flag_human_repeat", "lead", lead_id, {"reason": reason})
        return "already flagged for human review"
    transition(lead_id, "NEEDS_HUMAN", actor="agent", reason=reason)
    return "flagged for human review"


def propose_deal(lead_id: str, tier: str, price: float, flex: dict | None = None) -> str:
    """Create a deal proposal. Rejects anything outside tier bounds or allowed flex."""
    sb = get_supabase()
    flex = flex or {}

    def reject(why: str) -> str:
        audit("agent", "propose_deal_rejected", "lead", lead_id,
              {"tier": tier, "price": price, "flex": flex, "why": why})
        flag_human(lead_id, f"invalid proposal: {why}")
        return f"REJECTED: {why}. The lead was flagged for human review."

    pkg_rows = sb.table("packages").select("*").eq("name", tier).eq("active", True).execute().data
    if not pkg_rows:
        return reject(f"unknown tier '{tier}'")
    pkg = pkg_rows[0]

    if not (float(pkg["price_min"]) <= float(price) <= float(pkg["price_max"])):
        return reject(f"price {price} outside {tier} bounds {pkg['price_min']}-{pkg['price_max']}")

    bad_flex = {
        k: v for k, v in flex.items()
        if k not in ALLOWED_FLEX_KEYS or v not in ALLOWED_FLEX_VALUES
    }
    if bad_flex:
        return reject(f"flex not allowed: {bad_flex}")

    lead = sb.table("leads").select("city,region,language").eq("id", lead_id).single().execute().data
    sb.table("deals").insert({
        "lead_id": lead_id,
        "package_id": pkg["id"],
        "price": price,
        "flex": flex,
        "status": "proposed",
        "city": lead["city"],
        "region": lead.get("region"),
        "language": lead["language"],
    }).execute()
    audit("agent", "propose_deal", "lead", lead_id, {"tier": tier, "price": price, "flex": flex})
    return f"Deal proposed: {tier} at ₹{price:g}" + (f" with flex {flex}" if flex else "")
