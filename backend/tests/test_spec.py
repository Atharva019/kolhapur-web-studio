"""BuildSpec compiler (3.1): tier filtering, template fallback, no transcript access."""

import pytest
from pydantic import ValidationError

from src.factory.spec import BuildSpec, compile_spec, _library_tiers, slugify

LEAD = {
    "id": "00000000-0000-0000-0000-000000000001",
    "name": "Cafe Mitra",
    "category": "cafe",
    "phone": "+91 90000 11111",
    "address": "Rankala Road, Kolhapur",
    "city": "Kolhapur",
    "language": "mr",
}


def test_starter_excludes_growth_blocks():
    spec = compile_spec(LEAD, {}, "Starter")
    tiers = _library_tiers()
    assert spec.blocks, "starter must still have blocks"
    assert all(tiers[b] == "starter" for b in spec.blocks)
    assert "gallery-grid" not in spec.blocks  # growth-only
    assert "contact-map" not in spec.blocks   # growth-only


def test_growth_includes_gallery_and_map():
    spec = compile_spec(LEAD, {}, "Growth")
    assert "gallery-grid" in spec.blocks
    assert "contact-map" in spec.blocks


def test_unknown_category_falls_back_to_cafe():
    spec = compile_spec({**LEAD, "category": "gym"}, {}, "Growth")
    assert spec.template == "cafe"


def test_unknown_tier_rejected():
    with pytest.raises(ValueError, match="unknown package tier"):
        compile_spec(LEAD, {}, "Platinum")


def test_menu_items_add_copy_slot():
    plain = compile_spec(LEAD, {}, "Growth")
    with_menu = compile_spec(LEAD, {"menu_items": [{"name": "Misal", "price": "₹90"}]}, "Growth")
    assert "menu_descriptions" not in plain.copy_slots
    assert "menu_descriptions" in with_menu.copy_slots


def test_slots_are_structured_facts():
    spec = compile_spec(LEAD, {"style": "simple", "photo_paths": ["leads/x/1.jpg"]}, "Growth")
    assert spec.slots["business_name"] == "Cafe Mitra"
    assert spec.slots["whatsapp_link"] == "https://wa.me/919000011111"
    assert spec.assets == ["leads/x/1.jpg"]
    assert spec.language == "mr"
    assert spec.slug == "cafe-mitra"


def test_empty_blocks_rejected_by_model():
    with pytest.raises(ValidationError):
        BuildSpec(lead_id="x", slug="s", template="cafe", theme="cafe-warm",
                  tier="starter", blocks=[], copy_slots=[], slots={}, assets=[])


def test_slugify():
    assert slugify("Hotel Panhala Resort!") == "hotel-panhala-resort"
    assert slugify("###") == "site"
