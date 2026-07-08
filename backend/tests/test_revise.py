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


def _revision_sb(site_rows):
    sb = MagicMock()

    def table(name):
        t = MagicMock()
        if name == "deals":
            t.select.return_value.eq.return_value.single.return_value.execute.return_value.data = {
                **_deal(revisions=2, used=0), "leads": {"id": "lead-1"}}
        elif name == "requirements":
            t.select.return_value.eq.return_value.limit.return_value.execute.return_value.data = [
                {"id": "r1", "data": {}}]
        elif name == "sites":
            t.select.return_value.eq.return_value.limit.return_value.execute.return_value.data = site_rows
        return t

    sb.table.side_effect = table
    return sb


@patch("src.factory.revise.audit")
@patch("src.factory.revise.deploy_site", return_value="https://cafe-x.pages.dev")
@patch("src.factory.revise.assemble")
@patch("src.factory.revise.compile_spec")
@patch("src.factory.revise.generate_site_copy")
@patch("src.factory.revise.get_supabase")
def test_revision_reuses_stored_copy_one_llm_call(get_sb, gen_copy, compile_s, assemble, deploy, audit_):
    from src.factory.revise import revise

    get_sb.return_value = _revision_sb(
        [{"id": "s1", "config": {"copy": {"tagline": "Old T", "about": "Old A"}}}])
    compile_s.return_value.slug = "cafe-x"
    compile_s.return_value.model_dump.return_value = {}
    llm = _llm('{"copy": {"tagline": "New T"}}')
    with patch("src.factory.revise.get_llm", return_value=llm):
        revise("deal-1", "new tagline please")
    gen_copy.assert_not_called()             # stored copy reused — no regeneration
    assert llm.invoke.call_count == 1        # map_changes is the only LLM call
    assert assemble.call_args[0][1] == {"tagline": "New T", "about": "Old A"}


@patch("src.factory.revise.audit")
@patch("src.factory.revise.deploy_site", return_value="https://cafe-x.pages.dev")
@patch("src.factory.revise.assemble")
@patch("src.factory.revise.compile_spec")
@patch("src.factory.revise.generate_site_copy", return_value={"tagline": "Gen T", "about": "Gen A"})
@patch("src.factory.revise.get_supabase")
def test_revision_backfills_when_no_stored_copy(get_sb, gen_copy, compile_s, assemble, deploy, audit_):
    from src.factory.revise import revise

    get_sb.return_value = _revision_sb([])  # site delivered before copy storage existed
    compile_s.return_value.slug = "cafe-x"
    compile_s.return_value.model_dump.return_value = {}
    with patch("src.factory.revise.get_llm", return_value=_llm('{"copy": {"tagline": "New T"}}')):
        revise("deal-1", "new tagline please")
    gen_copy.assert_called_once()
    assert assemble.call_args[0][1] == {"tagline": "New T", "about": "Gen A"}
