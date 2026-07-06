#!/usr/bin/env python3
"""Draft WhatsApp first-touch + follow-up messages for a lead (task 4.1).

Usage: python ops/draft-outreach.py --lead-id <uuid>
Prints mr/hi/en first-touch variants and day-3 / day-7 follow-ups to copy-paste
into WhatsApp Business. Sending stays manual (zero-cost constraint).
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from src.db.client import get_supabase  # noqa: E402
from src.factory.copy import _extract_json  # noqa: E402
from src.llm.provider import get_llm  # noqa: E402

OPT_OUT_LINE = "Reply STOP / नको असल्यास STOP"

PROMPT = """You draft WhatsApp outreach for {sender}, an independent web developer in {city} who builds
websites for local businesses. A free preview website is already live for this lead.

Lead: {name} ({category}, {area}). Google rating {rating} from {reviews} reviews.
Preview link: {preview_url}

Return ONLY a JSON object:
{{"first_touch": {{"mr": "...", "hi": "...", "en": "..."}}, "day3": "...", "day7": "..."}}

Rules for every message:
- at most 4 sentences, warm, specific to this business (mention the rating or the area naturally)
- first sentence identifies the sender by name
- include the preview link
- no ALL-CAPS words, no urgency tricks, no invented discounts or prices
- "day3" and "day7" are short polite follow-ups in {lang_name}, referencing the first message"""

LANG_NAMES = {"mr": "Marathi (Devanagari script)", "hi": "Hindi (Devanagari script)", "en": "English"}


def enforce_rules(text: str) -> str:
    """Programmatic guarantees the prompt alone can't give: opt-out line always present."""
    text = text.strip()
    if "STOP" not in text:
        text += f"\n{OPT_OUT_LINE}"
    return text


def draft(lead: dict, preview_url: str, sender: str) -> dict:
    raw = get_llm().invoke(PROMPT.format(
        sender=sender, city=lead.get("city", "Kolhapur"), name=lead["name"],
        category=lead.get("category") or "business", area=lead.get("region") or lead.get("address") or lead.get("city", ""),
        rating=lead.get("rating") or "?", reviews=lead.get("reviews_count") or "?",
        preview_url=preview_url, lang_name=LANG_NAMES.get(lead.get("language", "mr"), "Marathi"),
    )).content
    data = _extract_json(raw)
    return {
        "first_touch": {k: enforce_rules(v) for k, v in data["first_touch"].items()},
        "day3": enforce_rules(data["day3"]),
        "day7": enforce_rules(data["day7"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lead-id", required=True)
    args = parser.parse_args()

    sb = get_supabase()
    lead = sb.table("leads").select("*").eq("id", args.lead_id).single().execute().data
    if lead["status"] == "OPTED_OUT":
        sys.exit(f"{lead['name']} has OPTED OUT — no drafts, no contact.")
    previews = (sb.table("sites").select("url").eq("lead_id", args.lead_id)
                .eq("kind", "preview").eq("status", "deployed").limit(1).execute().data)
    if not previews:
        sys.exit(f"No live preview for {lead['name']} — run ops/generate-preview.py --lead-id {args.lead_id} --deploy first.")

    out = draft(lead, previews[0]["url"], os.getenv("OPERATOR_NAME", "Atharva"))
    for lang, label in (("mr", "मराठी"), ("hi", "हिंदी"), ("en", "English")):
        print(f"\n=== FIRST TOUCH ({label}) ===\n{out['first_touch'][lang]}")
    print(f"\n=== DAY 3 FOLLOW-UP ===\n{out['day3']}")
    print(f"\n=== DAY 7 FOLLOW-UP ===\n{out['day7']}")
    # sentence-count is a style rule, not a hard guarantee — flag, don't block
    for lang, msg in out["first_touch"].items():
        if len(re.findall(r"[.!?।]\s", msg + " ")) > 5:
            print(f"\n(note: {lang} first touch looks longer than 4 sentences — trim before sending)")
