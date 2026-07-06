"""Site copy generator (3.2): language, sanity pass, fallbacks. LLM mocked."""

from unittest.mock import MagicMock, patch

from src.factory.copy import generate_site_copy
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


def _llm_returning(text: str):
    llm = MagicMock()
    llm.invoke.return_value.content = text
    return llm


def test_fills_slots_in_language():
    spec = compile_spec(LEAD, {"menu_items": [{"name": "Misal", "price": "₹90"}]}, "Growth")
    reply = '{"tagline": "रंकाळ्याजवळचा आपला कॅफे", "about": "ताजे पदार्थ, आपुलकीची सेवा.", "menu_descriptions": {"Misal": "झणझणीत कोल्हापुरी मिसळ"}}'
    with patch("src.factory.copy.get_llm", return_value=_llm_returning(reply)) as m:
        out = generate_site_copy(spec)
    assert out["tagline"] == "रंकाळ्याजवळचा आपला कॅफे"
    assert out["menu_descriptions"] == {"Misal": "झणझणीत कोल्हापुरी मिसळ"}
    prompt = m.return_value.invoke.call_args[0][0]
    assert "Marathi" in prompt


def test_banned_claims_fall_back():
    spec = compile_spec(LEAD, {}, "Starter")
    reply = '{"tagline": "The best in India, guaranteed!", "about": "Fine local cafe."}'
    with patch("src.factory.copy.get_llm", return_value=_llm_returning(reply)):
        out = generate_site_copy(spec)
    assert "guaranteed" not in out["tagline"].lower()  # replaced by fallback
    assert out["about"] == "Fine local cafe."


def test_llm_failure_falls_back_entirely():
    spec = compile_spec(LEAD, {}, "Starter")
    llm = MagicMock()
    llm.invoke.side_effect = RuntimeError("quota")
    with patch("src.factory.copy.get_llm", return_value=llm):
        out = generate_site_copy(spec)
    assert out["tagline"] and out["about"]  # marathi fallbacks
    assert "ऀ" <= out["tagline"][0] <= "ॿ"  # devanagari


def test_unknown_language_uses_english_fallback():
    spec = compile_spec({**LEAD, "language": "ta"}, {}, "Starter")
    llm = MagicMock()
    llm.invoke.side_effect = RuntimeError("quota")
    with patch("src.factory.copy.get_llm", return_value=llm):
        out = generate_site_copy(spec)
    assert out["tagline"].startswith("Good food")
