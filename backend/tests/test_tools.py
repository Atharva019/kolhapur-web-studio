from unittest.mock import MagicMock, patch

import pytest

import src.agent.tools as tools

STARTER = {"id": "pkg-1", "name": "Starter", "price_min": 4000, "price_max": 7000, "active": True}


def _sb(packages: list[dict]) -> MagicMock:
    """Supabase mock: packages queries return `packages`, lead lookups return a lead."""
    sb = MagicMock()

    def table(name):
        t = MagicMock()
        if name == "packages":
            t.select.return_value.eq.return_value.eq.return_value.execute.return_value.data = packages
        elif name == "leads":
            t.select.return_value.eq.return_value.single.return_value.execute.return_value.data = {
                "city": "Kolhapur", "region": None, "language": "mr", "status": "NEGOTIATING"
            }
        return t

    sb.table.side_effect = table
    return sb


@pytest.fixture
def no_side_effects():
    with patch.object(tools, "audit") as audit, patch.object(tools, "flag_human") as flag:
        yield audit, flag


def test_propose_deal_rejects_below_min(no_side_effects):
    _, flag = no_side_effects
    with patch.object(tools, "get_supabase", return_value=_sb([STARTER])):
        result = tools.propose_deal("lead-1", "Starter", 500)
    assert result.startswith("REJECTED") and "outside" in result
    flag.assert_called_once()


def test_propose_deal_rejects_above_max(no_side_effects):
    with patch.object(tools, "get_supabase", return_value=_sb([STARTER])):
        assert tools.propose_deal("lead-1", "Starter", 9000).startswith("REJECTED")


def test_propose_deal_rejects_unknown_tier(no_side_effects):
    with patch.object(tools, "get_supabase", return_value=_sb([])):
        result = tools.propose_deal("lead-1", "Platinum", 5000)
    assert "unknown tier" in result


def test_propose_deal_rejects_unknown_flex(no_side_effects):
    with patch.object(tools, "get_supabase", return_value=_sb([STARTER])):
        result = tools.propose_deal("lead-1", "Starter", 5000, flex={"hosting_months": 3})
    assert "flex not allowed" in result


def test_propose_deal_rejects_out_of_range_flex(no_side_effects):
    with patch.object(tools, "get_supabase", return_value=_sb([STARTER])):
        assert tools.propose_deal("lead-1", "Starter", 5000, flex={"pages": 5}).startswith("REJECTED")


def test_propose_deal_accepts_valid(no_side_effects):
    sb = _sb([STARTER])
    with patch.object(tools, "get_supabase", return_value=sb):
        result = tools.propose_deal("lead-1", "Starter", 5000, flex={"pages": 1})
    assert result.startswith("Deal proposed")


def test_save_requirement_merges_existing(no_side_effects):
    sb = MagicMock()
    req_table = MagicMock()
    req_table.select.return_value.eq.return_value.limit.return_value.execute.return_value.data = [
        {"id": "r1", "data": {"pages": "3"}}
    ]
    sb.table.return_value = req_table
    with patch.object(tools, "get_supabase", return_value=sb):
        tools.save_requirement("lead-1", "style", "modern")
    req_table.update.assert_called_once_with({"data": {"pages": "3", "style": "modern"}})
