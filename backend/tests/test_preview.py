"""Preview pipeline: zero-LLM config, worker routing, dashboard queue endpoints."""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from src.factory.preview import DEFAULT_MENUS, build_config, run_preview
from src.main import app
from src.worker import HANDLERS

client = TestClient(app)

LEAD = {"name": "Cafe Sagar", "category": "cafe", "phone": "+91 91234 56789",
        "address": "Rankala Road", "city": "Kolhapur"}


def test_build_config_uses_bank_copy_never_llm():
    with patch("src.factory.copy.get_llm", side_effect=AssertionError("LLM called for a preview")):
        config = build_config(LEAD)
    assert "Cafe Sagar" in config["slots"]["tagline"]
    assert config["preview"] is True
    assert config["slots"]["menu_items"] == DEFAULT_MENUS["cafe"]


def test_build_config_unknown_category_falls_back_to_cafe():
    assert build_config({**LEAD, "category": "gym"})["category"] == "cafe"


def test_build_config_premium_sets_theme_and_blocks():
    from src.factory.preview import PREMIUM_BLOCKS

    config = build_config(LEAD, premium=True)
    assert config["theme"] == "premium-heirloom"
    assert config["blocks"] == PREMIUM_BLOCKS
    assert config["blocks"][0] == "hero-premium"
    # non-premium stays on the category pool with no block override
    default = build_config(LEAD)
    assert "blocks" not in default
    assert default["theme"] != "premium-heirloom"


def test_build_config_premium_theme_override():
    config = build_config(LEAD, premium=True, theme="premium-patisserie")
    assert config["theme"] == "premium-patisserie"
    # theme param is premium-only: ignored without the premium flag
    assert build_config(LEAD, theme="premium-flame")["theme"] != "premium-flame"


@patch("src.factory.preview.audit")
@patch("src.factory.preview.upsert_preview_site")
@patch("src.factory.preview.build_preview", side_effect=RuntimeError("next build failed"))
def test_run_preview_marks_failed_and_audits(build, upsert, audit_):
    with pytest.raises(RuntimeError):
        run_preview("lead-1")
    upsert.assert_any_call("lead-1", {"status": "building"})
    upsert.assert_any_call("lead-1", {"status": "failed"})
    audit_.assert_called_once()


def test_worker_routes_preview_requested():
    assert "preview_requested" in HANDLERS
    with patch("src.factory.preview.run_preview") as run:
        HANDLERS["preview_requested"]({"entity_id": "lead-9", "payload": {}})
    run.assert_called_once_with("lead-9")


# ---------- admin endpoints ----------

def _admin(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "pw")
    return {"X-Admin-Password": "pw"}


def test_leads_endpoints_require_password(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "pw")
    assert client.get("/admin/leads").status_code == 401
    assert client.post("/admin/leads/x/preview").status_code == 401


def _table_router(tables):
    def table(name):
        t = MagicMock()
        for chain, data in tables.get(name, {}).items():
            target = t
            for attr in chain.split("."):
                target = getattr(target, attr).return_value
            target.execute.return_value.data = data
        return t
    return table


@patch("src.main.get_supabase")
def test_admin_leads_merges_preview_and_deal(get_sb, monkeypatch):
    headers = _admin(monkeypatch)
    sb = MagicMock()
    sb.table.side_effect = _table_router({
        "leads": {"select.neq.order": [
            {"id": "l1", "name": "A", "phone": None, "status": "PAID", "score": 5, "category": "cafe"},
            {"id": "l2", "name": "B", "phone": None, "status": "CONTACTED", "score": 3, "category": "cafe"},
        ]},
        "sites": {"select.eq": [{"lead_id": "l2", "status": "deployed", "url": "https://p.pages.dev"}]},
        "deals": {"select.neq": [
            {"id": "d1", "lead_id": "l1", "price": 10000, "status": "paid",
             "payments": [{"status": "created"}, {"status": "paid"}]},
        ]},
    })
    get_sb.return_value = sb

    rows = {r["id"]: r for r in client.get("/admin/leads", headers=headers).json()}
    assert rows["l1"]["deal"]["payment_status"] == "paid"
    assert rows["l1"]["preview"] is None
    assert rows["l2"]["preview"] == {"status": "deployed", "url": "https://p.pages.dev"}
    assert rows["l2"]["deal"] is None


@patch("src.main.get_supabase")
def test_admin_overview_queue_includes_preview_status(get_sb, monkeypatch):
    headers = _admin(monkeypatch)
    sb = MagicMock()
    sb.table.side_effect = _table_router({
        "leads": {"select": [
            {"id": "l1", "name": "A", "phone": None, "status": "COLD", "score": 9, "category": "cafe"},
            {"id": "l2", "name": "B", "phone": None, "status": "COLD", "score": 8, "category": "cafe"},
            {"id": "l3", "name": "C", "phone": None, "status": "COLD", "score": 7, "category": "cafe"},
        ]},
        "sites": {"select.eq": [
            {"lead_id": "l1", "status": "deployed", "url": "https://p1.pages.dev"},
            {"lead_id": "l2", "status": "building", "url": None},
        ]},
    })
    get_sb.return_value = sb

    queue = {q["id"]: q for q in client.get("/admin/overview", headers=headers).json()["queue"]}
    assert queue["l1"]["preview_status"] == "deployed" and queue["l1"]["preview_url"] == "https://p1.pages.dev"
    assert queue["l2"]["preview_status"] == "building" and queue["l2"]["preview_url"] is None
    assert queue["l3"]["preview_status"] is None


@patch("src.factory.preview.audit")
@patch("src.factory.preview.upsert_preview_site")
@patch("src.factory.preview.get_supabase")
def test_request_preview_queues_event_and_dedups(get_sb, upsert, audit_, monkeypatch):
    headers = _admin(monkeypatch)
    sb = MagicMock()
    pending = sb.table.return_value.select.return_value.eq.return_value.eq.return_value \
        .is_.return_value.limit.return_value.execute
    pending.side_effect = [MagicMock(data=[]), MagicMock(data=[{"id": "e1"}])]
    get_sb.return_value = sb

    assert client.post("/admin/leads/l1/preview", headers=headers).json() == {"status": "queued"}
    upsert.assert_called_once_with("l1", {"status": "pending"})
    assert sb.table.return_value.insert.call_count == 1  # the preview_requested event

    # second tap while still queued: no duplicate event, still reports queued
    assert client.post("/admin/leads/l1/preview", headers=headers).json() == {"status": "queued"}
    assert sb.table.return_value.insert.call_count == 1
