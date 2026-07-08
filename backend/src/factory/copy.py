"""Site copy: zero-token bank for previews, one LLM JSON call for paid builds.

bank_copy: previews — per-category templates with the business details
substituted. No LLM call; LLM copy is reserved for sites someone paid for.
generate_site_copy: task 3.2 — fills a BuildSpec's copy_slots in the lead's
language, with a claims/profanity sanity pass; any bad or missing slot falls
back to safe generic copy.
"""

import json
import re

from src.llm.provider import get_llm

LANG_NAMES = {"mr": "Marathi (Devanagari script)", "hi": "Hindi (Devanagari script)", "en": "English"}

SITE_PROMPT = """You write website copy for small local businesses in Kolhapur, India.
Business: {name} ({category}), address: {address}.
Write in {lang}. Warm and specific, no exaggerated claims.
Return ONLY a JSON object with exactly these keys:
{keys}"""

SLOT_SPECS = {
    "tagline": '"tagline": "<max 12 words>"',
    "about": '"about": "<2-3 sentences>"',
    "menu_descriptions": '"menu_descriptions": {{<item name>: "<one short appetising line>"}}',
}

FALLBACK = {
    "tagline": "Good food, warm welcome — right in your neighbourhood.",
    "about": "A local favourite serving the community with quality and care. Visit us or message on WhatsApp to know more.",
}
FALLBACK_LANG = {
    "mr": {
        "tagline": "चवदार पदार्थ, आपुलकीची सेवा — तुमच्याच शेजारी.",
        "about": "आमच्या स्थानिक व्यवसायात दर्जा आणि आपुलकीने सेवा दिली जाते. भेट द्या किंवा WhatsApp वर संपर्क करा.",
    },
    "hi": {
        "tagline": "स्वादिष्ट खाना, अपनेपन की सेवा — आपके पड़ोस में।",
        "about": "हम गुणवत्ता और अपनेपन के साथ सेवा देते हैं। आइए या WhatsApp पर संपर्क करें।",
    },
    "en": FALLBACK,
}

# ponytail: deny-list sanity pass; a moderation-API pass if this ever misses in practice
_BANNED = re.compile(
    r"best in (india|the world)|guaranteed|100%|no\.?\s*1|free forever|award.winning",
    re.IGNORECASE,
)


def _sane(text: str) -> bool:
    return bool(text and text.strip()) and not _BANNED.search(text)


def _extract_json(raw: str) -> dict:
    match = re.search(r"\{.*\}", raw, re.DOTALL)  # strip markdown fences if present
    return json.loads(match.group(0) if match else raw)


# ponytail: one English template per category; hash-picked variants if previews look samey
COPY_BANK = {
    "cafe": {
        "tagline": "Fresh brews and homely bites at {name}.",
        "about": "{name} is a neighbourhood cafe at {address}. Drop in for a coffee and a bite, or message us on WhatsApp.",
    },
    "restaurant": {
        "tagline": "Authentic Kolhapuri flavours, served fresh at {name}.",
        "about": "{name} serves hearty, home-style food at {address}. Walk in any time or message us on WhatsApp to book a table.",
    },
    "resort": {
        "tagline": "Your peaceful getaway — stay at {name}.",
        "about": "{name} offers comfortable rooms and warm hospitality at {address}. Message us on WhatsApp to check availability.",
    },
}


def bank_copy(name: str, category: str | None, address: str | None) -> dict:
    """Zero-token preview copy: category template with the business details filled in."""
    template = COPY_BANK.get((category or "").strip().lower())
    if not template:
        return {"tagline": f"{name} — quality and care, right in your neighbourhood.", "about": FALLBACK["about"]}
    return {k: v.format(name=name, address=address or "Kolhapur") for k, v in template.items()}


def generate_site_copy(spec) -> dict:
    """Fill spec.copy_slots in spec.language. One LLM call; per-slot fallback on bad output."""
    lang = spec.language if spec.language in FALLBACK_LANG else "en"
    fallback = FALLBACK_LANG[lang]
    out: dict = {}
    try:
        keys = ",\n".join(SLOT_SPECS[s] for s in spec.copy_slots if s in SLOT_SPECS)
        raw = get_llm().invoke(SITE_PROMPT.format(
            name=spec.slots["business_name"],
            category=spec.template,
            address=spec.slots.get("address", "Kolhapur"),
            lang=LANG_NAMES.get(lang, "English"),
            keys=keys,
        )).content
        data = _extract_json(raw)
    except Exception:
        data = {}

    for slot in spec.copy_slots:
        val = data.get(slot)
        if slot == "menu_descriptions":
            out[slot] = {k: str(v) for k, v in (val or {}).items() if _sane(str(v))}
        else:
            out[slot] = str(val) if val and _sane(str(val)) else fallback.get(slot, "")
    return out
