"""Lead pipeline state machine. State lives on leads.status — never in process memory.

Linear sales pipeline + two escapes (NEEDS_HUMAN, DEAD) reachable from any state.
A human can route NEEDS_HUMAN back into any pipeline state after review.
Illegal transitions raise and are recorded in audit_log.
"""

from src.db.client import get_supabase

PIPELINE = [
    "COLD",
    "CONTACTED",
    "REPLIED",
    "QUALIFYING",
    "GATHERING_REQUIREMENTS",
    "BUDGET_DISCOVERY",
    "PACKAGE_PROPOSED",
    "NEGOTIATING",
    "PENDING_APPROVAL",
    "APPROVED",
    "PAYMENT_SENT",
    "PAID",
    "IN_PRODUCTION",
    "REVIEW",
    "DELIVERED",
    "CLOSED",
]
ESCAPES = ["NEEDS_HUMAN", "DEAD", "OPTED_OUT"]
STATES = set(PIPELINE) | set(ESCAPES)

TRANSITIONS: dict[str, set[str]] = {
    state: ({PIPELINE[i + 1]} if i + 1 < len(PIPELINE) else set()) | set(ESCAPES)
    for i, state in enumerate(PIPELINE)
}
# NEGOTIATING can loop back to a fresh proposal
TRANSITIONS["NEGOTIATING"].add("PACKAGE_PROPOSED")
# human reviews a flag and routes the lead anywhere in the pipeline (or kills it)
TRANSITIONS["NEEDS_HUMAN"] = set(PIPELINE) | {"DEAD", "OPTED_OUT"}
TRANSITIONS["DEAD"] = set()  # terminal
TRANSITIONS["OPTED_OUT"] = set()  # terminal: legal suppression, never re-contact


class IllegalTransition(Exception):
    pass


def audit(actor: str, action: str, entity_type: str, entity_id: str, detail: dict) -> None:
    get_supabase().table("audit_log").insert(
        {"actor": actor, "action": action, "entity_type": entity_type, "entity_id": entity_id, "detail": detail}
    ).execute()


def transition(lead_id: str, to_state: str, actor: str = "agent", reason: str = "") -> str:
    """Move a lead to to_state, validating against TRANSITIONS. Returns the new state."""
    sb = get_supabase()
    lead = sb.table("leads").select("status").eq("id", lead_id).single().execute().data
    from_state = lead["status"]

    if to_state not in STATES or to_state not in TRANSITIONS.get(from_state, set()):
        audit(actor, "illegal_transition_rejected", "lead", lead_id,
              {"from": from_state, "to": to_state, "reason": reason})
        raise IllegalTransition(f"{from_state} -> {to_state}")

    # compare-and-swap: guard on the status we validated, so a concurrent
    # transition (agent worker vs dashboard operator) can't sneak past validation
    updated = (
        sb.table("leads")
        .update({"status": to_state})
        .eq("id", lead_id)
        .eq("status", from_state)
        .execute()
        .data
    )
    if not updated:
        audit(actor, "transition_conflict", "lead", lead_id,
              {"from": from_state, "to": to_state, "reason": reason})
        raise IllegalTransition(f"{from_state} -> {to_state}: state changed concurrently")
    audit(actor, "state_transition", "lead", lead_id,
          {"from": from_state, "to": to_state, "reason": reason})
    return to_state
