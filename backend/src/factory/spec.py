"""Requirements + package tier → BuildSpec (task 3.1).

Reads ONLY structured data (lead columns, requirements.data, package name) —
never raw transcript text (flaw F4). Block metadata is regex-parsed from
sites/library/index.ts and sites/templates/*/index.ts so the TS files stay
the single source of truth.
"""

import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, field_validator

from src.factory.themes import pick_theme

SITES = Path(__file__).resolve().parents[3] / "sites"
TIER_ORDER = {"starter": 0, "growth": 1, "premium": 2}
TEMPLATES = ("cafe", "restaurant", "resort")


class BuildSpec(BaseModel):
    lead_id: str
    slug: str
    template: Literal["cafe", "restaurant", "resort"]
    theme: str
    tier: Literal["starter", "growth", "premium"]
    blocks: list[str]
    copy_slots: list[str]
    slots: dict  # structured facts only: business_name, phone, address, menu_items, ...
    assets: list[str]  # supabase storage paths; empty → bundled stock fallback (flaw F7)
    language: str = "mr"

    @field_validator("blocks")
    @classmethod
    def blocks_nonempty(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("spec compiled to zero blocks")
        return v


def _library_tiers() -> dict[str, str]:
    """{block_id: tier_min} parsed from sites/library/index.ts."""
    src = (SITES / "library" / "index.ts").read_text()
    return dict(re.findall(r'id:\s*"([^"]+)".*?tier_min:\s*"([^"]+)"', src))


def _template_blocks(template: str) -> list[str]:
    src = (SITES / "templates" / template / "index.ts").read_text()
    return re.findall(r'"([a-z0-9-]+)"', src)


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "site"


def compile_spec(lead: dict, requirements: dict, package_name: str) -> BuildSpec:
    """lead row + requirements.data + package tier name → validated BuildSpec."""
    tier = package_name.strip().lower()
    if tier not in TIER_ORDER:
        raise ValueError(f"unknown package tier {package_name!r}")

    category = (lead.get("category") or "cafe").strip().lower()
    template = category if category in TEMPLATES else "cafe"

    tiers = _library_tiers()
    blocks = [
        b for b in _template_blocks(template)
        if TIER_ORDER[tiers[b]] <= TIER_ORDER[tier]
    ]

    menu_items = requirements.get("menu_items") or []
    copy_slots = ["tagline", "about"] + (["menu_descriptions"] if menu_items else [])

    phone = lead.get("phone") or ""
    digits = re.sub(r"\D", "", phone)
    address = lead.get("address") or lead.get("city") or "Kolhapur"
    return BuildSpec(
        lead_id=lead["id"],
        slug=slugify(lead["name"]),
        template=template,
        theme=pick_theme(category, lead["name"]),
        tier=tier,
        blocks=blocks,
        copy_slots=copy_slots,
        slots={
            "business_name": lead["name"],
            "phone": phone,
            "address": address,
            "menu_items": menu_items,
            "style": requirements.get("style", ""),
            "map_embed": f"https://maps.google.com/maps?q={address.replace(' ', '%20')}&output=embed",
            "whatsapp_link": f"https://wa.me/{digits}" if digits else "https://wa.me/",
        },
        assets=requirements.get("photo_paths") or [],
        language=lead.get("language") or "mr",
    )
