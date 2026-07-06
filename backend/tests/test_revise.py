"""Revision flow (3.8): allowance guard, whitelist mapping, junk LLM output."""

from unittest.mock import MagicMock, patch

import pytest

from src.factory.revise import RevisionError, allowance, map_changes


def _deal(revisions=1, used=0, flex=None):
    return {
        "revisions_used": used,
        "flex": flex or {},
        "packages": {"name": "Starter", "features": {"revisions": revisions}},
    }


def test_allowance_includes_flex():
    assert allowance(_deal(revisions=2)) == 2
    assert allowance(_deal(revisions=2, flex={"revisions": 1})) == 3
    assert allowance(_deal(revisions=2, flex={"revisions": -1})) == 1


def _llm(text):
    llm = MagicMock()
    llm.invoke.return_value.content = text
    return llm


def test_map_changes_whitelists_keys():
    reply = '{"requirements": {"style": "darker", "price": 99}, "copy": {"tagline": "New!", "evil": "x"}}'
    with patch("src.factory.revise.get_llm", return_value=_llm(reply)):
        edits = map_changes({}, "make it darker, new tagline")
    assert edits["requirements"] == {"style": "darker"}  # price dropped
    assert edits["copy"] == {"tagline": "New!"}          # evil dropped


def test_map_changes_junk_output_raises():
    with patch("src.factory.revise.get_llm", return_value=_llm("sorry I cannot")):
        with pytest.raises(RevisionError, match="unusable"):
            map_changes({}, "whatever")


@patch("src.factory.revise.get_supabase")
def test_over_allowance_blocked_before_any_work(get_sb):
    from src.factory.revise import revise

    sb = MagicMock()
    chain = sb.table.return_value.select.return_value.eq.return_value.single.return_value
    chain.execute.return_value.data = {**_deal(revisions=1, used=1), "leads": {"id": "x"}}
    get_sb.return_value = sb
    with pytest.raises(RevisionError, match="allowance used up"):
        revise("deal-1", "change everything")
