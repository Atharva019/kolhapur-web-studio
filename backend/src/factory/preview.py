"""Preview pipeline: watermarked, zero-LLM sites for leads who haven't paid.

build_preview: lead row → static site in sites/output/<slug> (bank copy, no LLM).
deploy_preview: upload to CF Pages previews-<slug>, track in sites (30-day expiry).
run_preview: worker entrypoint for preview_requested events (queued by the
dashboard's Make-preview button); tracks pending → building → deployed/failed
in the sites row so the dashboard can show honest status.
"""

import json
import re
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

from src.agent.state import audit
from src.db.client import get_supabase
from src.factory.build import PLACEHOLDER_REVIEWS, SITES
from src.factory.copy import bank_copy
from src.factory.spec import slugify
from src.factory.themes import pick_theme

# ponytail: generic per-category menus; real menus come from the requirements flow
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


# Premium pitch previews: heirloom theme + explicit block sequence (hero-premium is
# premium-tier; booking-form excluded — its copy says "Book Your Stay", wrong for dining).
PREMIUM_BLOCKS = ["hero-premium", "menu-grid", "gallery-strip", "testimonials-spotlight", "contact-map", "contact-footer"]


def build_config(lead: dict, premium: bool = False, theme: str | None = None) -> dict:
    category = (lead.get("category") or "cafe").strip().lower()
    if category not in DEFAULT_MENUS:
        category = "cafe"
    copy = bank_copy(lead["name"], category, lead.get("address"))
    phone = lead.get("phone") or ""
    digits = re.sub(r"\D", "", phone)
    address = lead.get("address") or f"{lead.get('city', 'Kolhapur')}"
    config = {
        "category": category,
        "theme": (theme or "premium-heirloom") if premium else pick_theme(category, lead["name"]),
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
    if premium:
        config["blocks"] = PREMIUM_BLOCKS
    return config


def build_preview(lead_id: str, premium: bool = False, theme: str | None = None) -> Path:
    lead = get_supabase().table("leads").select("*").eq("id", lead_id).single().execute().data
    config = build_config(lead, premium=premium, theme=theme)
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


def upsert_preview_site(lead_id: str, row: dict) -> None:
    """One sites row per (lead, preview): update it if it exists, insert otherwise."""
    sb = get_supabase()
    row = {**row, "kind": "preview", "lead_id": lead_id}
    existing = sb.table("sites").select("id").eq("lead_id", lead_id).eq("kind", "preview").limit(1).execute().data
    if existing:
        sb.table("sites").update(row).eq("id", existing[0]["id"]).execute()
    else:
        sb.table("sites").insert(row).execute()


def deploy_preview(lead_id: str, out_dir: Path) -> str:
    """Deploy a watermarked preview to CF Pages, tracked with a 30-day expiry."""
    from src.factory.deploy import deploy_site

    slug = out_dir.name
    url = deploy_site(out_dir, f"previews-{slug}")
    expires = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
    upsert_preview_site(lead_id, {"url": url, "status": "deployed", "expires_at": expires})
    return url


def queue_preview(lead_id: str, actor: str = "operator") -> bool:
    """Queue a preview_requested event for the worker. Returns False if one is already pending."""
    sb = get_supabase()
    pending = (sb.table("events").select("id").eq("type", "preview_requested")
               .eq("entity_id", lead_id).is_("processed_at", "null").limit(1).execute().data)
    if pending:  # ponytail: check-then-insert; double-tap worst case = one wasted idempotent rebuild
        return False
    upsert_preview_site(lead_id, {"status": "pending"})
    sb.table("events").insert({
        "type": "preview_requested", "entity_id": lead_id, "payload": {"lead_id": lead_id},
    }).execute()
    audit(actor, "preview_requested", "lead", lead_id, {})
    return True


def run_preview(lead_id: str) -> str:
    """Worker entrypoint: build + deploy, keeping sites.status honest throughout."""
    upsert_preview_site(lead_id, {"status": "building"})
    try:
        out_dir = build_preview(lead_id)
        return deploy_preview(lead_id, out_dir)
    except Exception as exc:
        upsert_preview_site(lead_id, {"status": "failed"})
        audit("factory", "preview_failed", "lead", lead_id, {"error": f"{type(exc).__name__}: {exc}"[:300]})
        raise
