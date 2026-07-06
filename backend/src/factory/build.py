"""Assembler (task 3.3): BuildSpec + generated copy → static site in sites/output/{slug}.

Writes site.config.json (restored afterwards so the committed sample stays
pristine), runs `next build` (static export), copies the result out.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

from src.factory.spec import BuildSpec

ROOT = Path(__file__).resolve().parents[3]
SITES = ROOT / "sites"

PLACEHOLDER_REVIEWS = [
    {"quote": "Lovely place, will definitely visit again.", "author": "A happy customer"},
    {"quote": "Great service and even better food.", "author": "A regular guest"},
]


def _asset_url(path: str) -> str:
    """Supabase storage path → public URL. Absolute URLs pass through."""
    if path.startswith("http"):
        return path
    base = os.environ["SUPABASE_URL"].rstrip("/")
    return f"{base}/storage/v1/object/public/{path.lstrip('/')}"


def site_config(spec: BuildSpec, copy: dict, preview: bool = False) -> dict:
    menu_items = [dict(m) for m in spec.slots.get("menu_items") or []]
    for item in menu_items:
        desc = (copy.get("menu_descriptions") or {}).get(item.get("name", ""))
        if desc and not item.get("description"):
            item["description"] = desc
    return {
        "category": spec.template,
        "theme": spec.theme,
        "preview": preview,
        "blocks": spec.blocks,
        "slots": {
            **spec.slots,
            "tagline": copy.get("tagline", ""),
            "about": copy.get("about", ""),
            "menu_items": menu_items,
            "gallery_images": [_asset_url(a) for a in spec.assets],
            "review_quotes": PLACEHOLDER_REVIEWS,
        },
    }


def assemble(spec: BuildSpec, copy: dict, preview: bool = False) -> Path:
    """Build the static site, return its output directory. Raises on build failure."""
    # ponytail: site.config.json swap means one build at a time; worker is
    # single-process — per-build temp workspaces if we ever parallelise
    config_path = SITES / "site.config.json"
    original = config_path.read_text()
    try:
        config_path.write_text(
            json.dumps(site_config(spec, copy, preview), ensure_ascii=False, indent=2) + "\n"
        )
        subprocess.run(["npx", "next", "build"], cwd=SITES, check=True)
        out_dir = SITES / "output" / spec.slug
        if out_dir.exists():
            shutil.rmtree(out_dir)
        shutil.copytree(SITES / "out", out_dir)
    finally:
        config_path.write_text(original)
    return out_dir
