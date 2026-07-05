import json
from unittest.mock import MagicMock, patch

from src.factory.copy import FALLBACK, generate_copy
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


def _mock_llm(content: str) -> MagicMock:
    llm = MagicMock()
    llm.invoke.return_value.content = content
    return llm


def test_generate_copy_parses_json():
    raw = json.dumps({"tagline": "Best misal in town", "about": "We serve misal."})
    with patch("src.factory.copy.get_llm", return_value=_mock_llm(raw)):
        copy = generate_copy("Cafe X", "cafe", "Kolhapur")
    assert copy == {"tagline": "Best misal in town", "about": "We serve misal."}


def test_generate_copy_strips_markdown_fences():
    raw = '```json\n{"tagline": "T", "about": "A"}\n```'
    with patch("src.factory.copy.get_llm", return_value=_mock_llm(raw)):
        assert generate_copy("Cafe X", "cafe", None) == {"tagline": "T", "about": "A"}


def test_generate_copy_falls_back_on_garbage():
    with patch("src.factory.copy.get_llm", return_value=_mock_llm("not json at all")):
        assert generate_copy("Cafe X", "cafe", None) == FALLBACK


def test_generate_copy_falls_back_on_llm_error():
    llm = MagicMock()
    llm.invoke.side_effect = RuntimeError("rate limited")
    with patch("src.factory.copy.get_llm", return_value=llm):
        assert generate_copy("Cafe X", "cafe", None) == FALLBACK
