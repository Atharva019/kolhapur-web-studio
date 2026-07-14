"""Public website intake: validation bounds, dedupe, lead creation + first agent turn."""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)

OK = {"name": "Cafe Mocha", "email": "owner@cafemocha.in",
      "message": "I run a cafe and need a website", "services": ["Cafe Website"]}


@pytest.mark.parametrize("bad", [
    {**OK, "name": "  "},
    {**OK, "email": "not-an-email"},
    {**OK, "email": "a b@c.in"},
    {**OK, "message": ""},
    {**OK, "name": "x" * 121},
    {**OK, "message": "x" * 2001},
    {**OK, "services": ["x"] * 13},
    {**OK, "services": ["x" * 41]},
])
def test_intake_rejects_bad_input(bad):
    assert client.post("/leads/intake", json=bad).status_code == 422


@patch("src.main.advance_to")
@patch("src.agent.tools.save_requirement")
@patch("src.agent.runner.run_agent", return_value="Hi! Tell me about your cafe.")
@patch("src.main.get_supabase")
def test_intake_creates_lead_and_runs_agent(sb, run_agent, save_req, advance):
    table = sb.return_value.table.return_value
    table.select.return_value.eq.return_value.eq.return_value.limit.return_value.execute.return_value.data = []
    table.insert.return_value.execute.return_value.data = [{"id": "lead-1"}]

    r = client.post("/leads/intake", json=OK)
    assert r.status_code == 200
    assert r.json() == {"lead_id": "lead-1", "reply": "Hi! Tell me about your cafe."}
    assert table.insert.call_args[0][0]["source"] == "website"
    save_req.assert_any_call("lead-1", "contact_email", "owner@cafemocha.in")
    advance.assert_called_once_with("lead-1", "QUALIFYING", actor="system")
    assert "Selected on the website: Cafe Website" in run_agent.call_args[0][1]


@patch("src.main.advance_to")
@patch("src.agent.runner.run_agent", return_value="Welcome back!")
@patch("src.main.get_supabase")
def test_intake_resubmit_reuses_lead(sb, run_agent, advance):
    table = sb.return_value.table.return_value
    table.select.return_value.eq.return_value.eq.return_value.limit.return_value.execute.return_value.data = [
        {"id": "lead-1"}]

    r = client.post("/leads/intake", json=OK)
    assert r.status_code == 200
    assert r.json()["lead_id"] == "lead-1"
    table.insert.assert_not_called()
    advance.assert_not_called()


@patch("src.main.advance_to")
@patch("src.agent.tools.save_requirement")
@patch("src.agent.runner.run_agent", side_effect=RuntimeError("llm down"))
@patch("src.main.get_supabase")
def test_intake_agent_failure_is_soft(sb, run_agent, save_req, advance):
    table = sb.return_value.table.return_value
    table.select.return_value.eq.return_value.eq.return_value.limit.return_value.execute.return_value.data = []
    table.insert.return_value.execute.return_value.data = [{"id": "lead-1"}]

    r = client.post("/leads/intake", json=OK)
    assert r.status_code == 200
    assert "24 hours" in r.json()["reply"]
