#!/usr/bin/env python3
"""Generate a watermarked preview site for a lead.

Usage: python ops/generate-preview.py --lead-id <uuid>
Output: sites/output/<slug>/  (serve with: python -m http.server -d sites/output/<slug>)
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITES = ROOT / "sites"
sys.path.insert(0, str(ROOT / "backend"))

from src.db.client import get_supabase  # noqa: E402
from src.factory.copy import generate_copy  # noqa: E402
from src.factory.themes import pick_theme  # noqa: E402

# ponytail: generic per-category menus; real menus come from the requirements flow in Phase 2
DEFAULT_MENUS = {
    "cafe": [
        {"name": "Filter Coffee", "price": "₹60"},
        {"name": "Misal Pav", "price": "₹90"},
        {"name": "Grilled Sandwich", "price": "₹80"},
        {"name": "Cold Coffee", "price": "₹110"},
    ],
    "restaurant": [
        {"name": "Kolhapuri Thali", "price": "₹180"},
        {"name": "Chicken Sukka", "price": "₹240"},
        {"name": "Veg Kolhapuri", "price": "₹160"},
        {"name": "Solkadhi", "price": "₹40"},
    ],
    "resort": [
        {"name": "Deluxe Room", "price": "₹2,500/night"},
        {"name": "Family Suite", "price": "₹4,000/night"},
        {"name": "Bonfire & Dinner", "price": "₹500/person"},
        {"name": "Pool Access", "description": "Included for guests"},
    ],
}

PLACEHOLDER_REVIEWS = [
    {"quote": "Lovely place, will definitely visit again.", "author": "A happy customer"},
    {"quote": "Great service and even better food.", "author": "A regular guest"},
]


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "site"


def build_config(lead: dict) -> dict:
    category = (lead.get("category") or "cafe").strip().lower()
    if category not in DEFAULT_MENUS:
        category = "cafe"
    copy = generate_copy(lead["name"], category, lead.get("address"))
    phone = lead.get("phone") or ""
    digits = re.sub(r"\D", "", phone)
    address = lead.get("address") or f"{lead.get('city', 'Kolhapur')}"
    return {
        "category": category,
        "theme": pick_theme(category, lead["name"]),
        "preview": True,
        "slots": {
            "business_name": lead["name"],
            "tagline": copy["tagline"],
            "about": copy["about"],
            "menu_items": DEFAULT_MENUS[category],
            "gallery_images": [],
            "review_quotes": PLACEHOLDER_REVIEWS,
            "phone": phone,
            "address": address,
            "map_embed": f"https://maps.google.com/maps?q={address.replace(' ', '%20')}&output=embed",
            "whatsapp_link": f"https://wa.me/{digits}" if digits else "https://wa.me/",
        },
    }


def generate(lead_id: str) -> Path:
    lead = get_supabase().table("leads").select("*").eq("id", lead_id).single().execute().data
    config = build_config(lead)
    slug = slugify(lead["name"])

    config_path = SITES / "site.config.json"
    original = config_path.read_text()
    try:
        config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
        subprocess.run(["npx", "next", "build"], cwd=SITES, check=True)
        out_dir = SITES / "output" / slug
        if out_dir.exists():
            shutil.rmtree(out_dir)
        shutil.copytree(SITES / "out", out_dir)
    finally:
        config_path.write_text(original)  # keep the committed sample config pristine
    return out_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lead-id", required=True)
    args = parser.parse_args()
    out = generate(args.lead_id)
    rel = out.relative_to(ROOT)
    print(f"\nPreview built: {rel}")
    print(f"Serve it: python -m http.server 8080 -d {rel}")
