"""Assembler config composition (3.3). The actual `next build` is exercised
by the Phase 3 dry run, not unit tests."""

from src.factory.build import site_config
from src.factory.spec import compile_spec

LEAD = {
    "id": "00000000-0000-0000-0000-000000000001",
    "name": "Cafe Mitra",
    "category": "cafe",
    "phone": "+91 90000 11111",
    "address": "Rankala Road, Kolhapur",
    "city": "Kolhapur",
    "language": "mr",
}


def test_config_merges_copy_and_filters_blocks(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://x.supabase.co")
    spec = compile_spec(
        LEAD,
        {"menu_items": [{"name": "Misal", "price": "₹90"}], "photo_paths": ["leads/1/a.jpg"]},
        "Starter",
    )
    cfg = site_config(spec, {"tagline": "T", "about": "A", "menu_descriptions": {"Misal": "झणझणीत"}})
    assert cfg["blocks"] == spec.blocks and "gallery-grid" not in cfg["blocks"]
    assert cfg["slots"]["tagline"] == "T"
    assert cfg["slots"]["menu_items"][0]["description"] == "झणझणीत"
    assert cfg["slots"]["gallery_images"] == ["https://x.supabase.co/storage/v1/object/public/leads/1/a.jpg"]
    assert cfg["preview"] is False


def test_existing_description_not_overwritten(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://x.supabase.co")
    spec = compile_spec(LEAD, {"menu_items": [{"name": "Misal", "description": "client wrote this"}]}, "Growth")
    cfg = site_config(spec, {"tagline": "T", "about": "A", "menu_descriptions": {"Misal": "llm text"}})
    assert cfg["slots"]["menu_items"][0]["description"] == "client wrote this"
