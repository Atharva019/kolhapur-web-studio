"""Phase 4: suppression, funnel math, outreach draft rules."""

import importlib.util
import sys
from pathlib import Path

from src.agent.state import PIPELINE, STATES, TRANSITIONS
from src.hunter.importer import rows_to_leads

OPS = Path(__file__).resolve().parents[2] / "ops"


def _load(script: str):
    spec = importlib.util.spec_from_file_location(script.replace("-", "_"), OPS / f"{script}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_opted_out_terminal_and_reachable_from_anywhere():
    assert "OPTED_OUT" in STATES
    assert TRANSITIONS["OPTED_OUT"] == set()
    for state in PIPELINE + ["NEEDS_HUMAN"]:
        assert "OPTED_OUT" in TRANSITIONS[state], state


def test_import_suppresses_opted_out():
    rows = [
        {"name": "Fresh Cafe", "category": "Cafe", "phone": "+91 2"},
        {"name": "Stop Cafe", "category": "Cafe", "phone": "+91 1"},
        {"name": "Phoneless Stop", "category": "Cafe", "phone": ""},
    ]
    leads, skipped = rows_to_leads(rows, "Kolhapur", "mr", suppressed={"+91 1", "Phoneless Stop"})
    assert [l["name"] for l in leads] == ["Fresh Cafe"]
    assert len(skipped) == 2 and all("opted out" in s for s in skipped)


def test_funnel_counts_cumulative():
    funnel = _load("funnel")
    statuses = ["COLD", "CONTACTED", "REPLIED", "PAID", "OPTED_OUT", "NEEDS_HUMAN"]
    counts = dict(funnel.funnel_counts(statuses))
    assert counts == {"contacted": 3, "replied": 2, "conversing": 1,
                      "proposed": 1, "approved": 1, "paid": 1}


def test_draft_always_carries_opt_out_line():
    draft = _load("draft-outreach")
    assert "STOP" in draft.enforce_rules("Hi, I built you a website preview.")
    already = "Reply STOP to opt out."
    assert draft.enforce_rules(already).count("STOP") == 1


def test_llm_chain_primary_then_fallbacks(monkeypatch):
    from src.agent import runner

    monkeypatch.delenv("LLM_FALLBACKS", raising=False)
    assert runner.llm_chain() == [None]
    monkeypatch.setenv("LLM_FALLBACKS", "gemini/gemini-2.5-flash, groq")
    assert runner.llm_chain() == [None, "gemini/gemini-2.5-flash", "groq"]


def test_turn_raises_so_next_pool_gets_tried():
    import pytest as _pytest

    from src.agent.runner import _turn

    class Fake:
        def __init__(self, texts):
            self.texts = list(texts)

        def invoke(self, _):
            class M:
                content = self.texts.pop(0)
            return {"messages": [M()]}

    assert _turn(Fake(["नक्की! उद्या पाठवतो."]), []) == "नक्की! उद्या पाठवतो."
    assert _turn(Fake(["", "after nudge"]), []) == "after nudge"  # empty once → nudged
    with _pytest.raises(RuntimeError):
        _turn(Fake(["", ""]), [])  # empty twice → chain moves on
