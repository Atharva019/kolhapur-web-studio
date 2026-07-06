"""LLM copy generation. One JSON call per site (keep free-tier token use low).

generate_copy: legacy preview path (tagline + about, English).
generate_site_copy: task 3.2 — fills a BuildSpec's copy_slots in the lead's
language, with a claims/profanity sanity pass; any bad or missing slot falls
back to safe generic copy.
"""

import json
import re

from src.llm.provider import get_llm

PROMPT = """You write website copy for small local businesses in Kolhapur, India.
Business: {name} ({category}), address: {address}.
Return ONLY a JSON object: {{"tagline": "<max 12 words, warm, specific>", "about": "<2-3 sentences>"}}
Write in English."""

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


def generate_copy(name: str, category: str | None, address: str | None) -> dict:
    """Returns {tagline, about}. Falls back to generic copy if the LLM output is unusable."""
    try:
        raw = get_llm().invoke(
            PROMPT.format(name=name, category=category or "local business", address=address or "Kolhapur")
        ).content
        data = _extract_json(raw)
        if data.get("tagline") and data.get("about"):
            return {"tagline": str(data["tagline"]), "about": str(data["about"])}
    except Exception:
        pass
    return dict(FALLBACK)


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
