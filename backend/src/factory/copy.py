"""LLM copy for previews: tagline + about only (keep free-tier token use low)."""

import json
import re

from src.llm.provider import get_llm

PROMPT = """You write website copy for small local businesses in Kolhapur, India.
Business: {name} ({category}), address: {address}.
Return ONLY a JSON object: {{"tagline": "<max 12 words, warm, specific>", "about": "<2-3 sentences>"}}
Write in English."""

FALLBACK = {
    "tagline": "Good food, warm welcome — right in your neighbourhood.",
    "about": "A local favourite serving the community with quality and care. Visit us or message on WhatsApp to know more.",
}


def generate_copy(name: str, category: str | None, address: str | None) -> dict:
    """Returns {tagline, about}. Falls back to generic copy if the LLM output is unusable."""
    try:
        raw = get_llm().invoke(
            PROMPT.format(name=name, category=category or "local business", address=address or "Kolhapur")
        ).content
        match = re.search(r"\{.*\}", raw, re.DOTALL)  # strip markdown fences if present
        data = json.loads(match.group(0) if match else raw)
        if data.get("tagline") and data.get("about"):
            return {"tagline": str(data["tagline"]), "about": str(data["about"])}
    except Exception:
        pass
    return dict(FALLBACK)
