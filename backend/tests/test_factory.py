from unittest.mock import patch

from src.factory.copy import COPY_BANK, FALLBACK, bank_copy
from src.factory.themes import THEME_POOLS, pick_theme


def test_pick_theme_deterministic():
    assert pick_theme("cafe", "Hotel Sagar") == pick_theme("cafe", "Hotel Sagar")


def test_pick_theme_same_category_can_differ():
    # F16: two same-category clients should not all get the identical theme
    names = [f"Cafe Number {i}" for i in range(30)]
    themes = {pick_theme("cafe", n) for n in names}
    assert len(themes) > 1


def test_pick_theme_stays_in_category_pool():
    for cat, pool in THEME_POOLS.items():
        assert pick_theme(cat, "Anything") in pool


def test_pick_theme_unknown_category_falls_back():
    assert pick_theme(None, "X") in ("modern-minimal", "vibrant", "cafe-warm")


def test_bank_copy_substitutes_business_details():
    copy = bank_copy("Cafe Sagar", "cafe", "Rankala Road")
    assert "Cafe Sagar" in copy["tagline"]
    assert "Rankala Road" in copy["about"]


def test_bank_copy_covers_every_category():
    for category in COPY_BANK:
        copy = bank_copy("Test Biz", category, None)
        assert "Test Biz" in copy["tagline"] and copy["about"]


def test_bank_copy_unknown_category_falls_back():
    copy = bank_copy("Odd Shop", "gym", None)
    assert "Odd Shop" in copy["tagline"]
    assert copy["about"] == FALLBACK["about"]


def test_bank_copy_never_touches_llm():
    with patch("src.factory.copy.get_llm", side_effect=AssertionError("LLM called for a preview")):
        bank_copy("Cafe X", "cafe", "Kolhapur")
