"""Agent loop: history from DB, tool-calling agent, token budget kill switch.

Stateless: conversation history lives in conversations.messages (jsonb list of
{role, content}). Each run rebuilds the agent from scratch.
"""

import os

from langchain.agents import create_agent
from langchain_core.tools import tool

import src.agent.tools as t
from src.agent.state import audit
from src.db.client import get_supabase
from src.llm.provider import get_llm
from src.agent.prompts import system_prompt

BRAND = "Kolhapur Web Studio"
HANDOFF_MESSAGE = "Thanks! Let me connect you with my teammate who can take this forward. They'll message you here shortly."


def estimate_tokens(messages: list[dict]) -> int:
    # ponytail: chars/4 heuristic, good enough for a kill switch; swap for real usage metadata if it misfires
    return sum(len(m.get("content") or "") for m in messages) // 4


def make_tools(lead_id: str) -> list:
    @tool
    def get_packages() -> list[dict]:
        """List package tiers (name, price range, features) available for this client. The ONLY source of price/feature facts."""
        return t.get_packages(lead_id)

    @tool
    def save_requirement(field: str, value: str) -> str:
        """Save one website requirement you learned (e.g. field='pages', value='4')."""
        return t.save_requirement(lead_id, field, value)

    @tool
    def propose_deal(tier: str, price: float, flex: dict | None = None) -> str:
        """Propose a deal: tier name from get_packages, price within its bounds.

        flex is NOT the page count — it is a small ADJUSTMENT relative to the package:
        {"pages": 1} = one EXTRA page, {"revisions": -1} = one FEWER revision.
        Allowed values are only -1, 0, 1. Omit flex entirely unless the client asked
        for a small tweak beyond the standard package."""
        return t.propose_deal(lead_id, tier, price, flex)

    @tool
    def flag_human(reason: str) -> str:
        """Escalate to a human teammate: unusual requests, budget below all tiers, complaints, anything off-script."""
        return t.flag_human(lead_id, reason)

    return [get_packages, save_requirement, propose_deal, flag_human]


def llm_chain() -> list[str | None]:
    """Model specs to try in order: primary (env defaults), then LLM_FALLBACKS entries."""
    fallbacks = os.environ.get("LLM_FALLBACKS", "")
    return [None] + [s.strip() for s in fallbacks.split(",") if s.strip()]


def _text(msg) -> str:
    c = msg.content
    if not isinstance(c, str):  # some providers return content blocks
        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
    return c


def _turn(agent, history: list[dict]) -> str:
    """One agent turn; raises if the model errors or won't produce text."""
    result = agent.invoke({"messages": [{"role": m["role"], "content": m["content"]} for m in history]})
    reply = _text(result["messages"][-1])
    if not reply.strip():
        # gemini quirk: occasional empty final message after tool calls — nudge once
        result = agent.invoke({"messages": result["messages"]
                               + [{"role": "user", "content": "Please write your reply to the client now."}]})
        reply = _text(result["messages"][-1])
    if not reply.strip():
        raise RuntimeError("model returned empty reply")  # let the next pool in the chain try
    return reply


def get_conversation(lead_id: str) -> dict:
    sb = get_supabase()
    rows = sb.table("conversations").select("*").eq("lead_id", lead_id).limit(1).execute().data
    if rows:
        return rows[0]
    return sb.table("conversations").insert({"lead_id": lead_id, "messages": []}).execute().data[0]


def run_agent(lead_id: str, incoming_text: str) -> str:
    """Process one inbound client message, return the agent's reply."""
    sb = get_supabase()
    lead = sb.table("leads").select("status,city,language").eq("id", lead_id).single().execute().data
    if lead["status"] == "OPTED_OUT":
        # suppressed: no LLM call, nothing stored — the conversation is over
        return "This contact has opted out. No further messages will be sent. / आपण नको म्हटले आहे, आम्ही पुन्हा संपर्क करणार नाही."
    conv = get_conversation(lead_id)
    history: list[dict] = conv["messages"] or []
    history.append({"role": "user", "content": incoming_text})

    budget = int(os.environ.get("MAX_TOKENS_PER_CONV", "30000"))
    if estimate_tokens(history) > budget:
        t.flag_human(lead_id, f"token budget exceeded ({budget})")
        reply = HANDOFF_MESSAGE
    else:
        reply, last_exc = "", None
        for spec in llm_chain():
            agent = create_agent(
                model=get_llm(spec),
                tools=make_tools(lead_id),
                system_prompt=system_prompt(BRAND, lead["city"], lead["language"]),
            )
            try:
                reply = _turn(agent, history)
                if spec:  # a fallback pool answered — ops signal for quota monitoring
                    audit("agent", "llm_fallback", "lead", lead_id, {"spec": spec})
                break
            except Exception as exc:
                last_exc = exc
        if not str(reply).strip():
            # fail safe: a broken agent turn becomes a human handoff, never a crash mid-sale
            t.flag_human(lead_id, f"agent error: {type(last_exc).__name__ if last_exc else 'empty reply'}")
            reply = HANDOFF_MESSAGE

    history.append({"role": "assistant", "content": reply})
    sb.table("conversations").update({"messages": history}).eq("id", conv["id"]).execute()
    audit("agent", "message_processed", "conversation", conv["id"], {"lead_id": lead_id})
    return reply
