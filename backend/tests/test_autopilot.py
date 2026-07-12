"""Preview autopilot: buffer refill, daily target cap, endpoint auth."""

from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from src.factory.autopilot import autopilot_status, autopilot_tick
from src.main import app

client = TestClient(app)


def _status(built_today=0, ready=0, building=0, candidates=(), target=10, batch=5):
    return {"built_today": built_today, "target": target, "batch": batch,
            "ready": ready, "building": building, "candidates": list(candidates)}


@patch("src.factory.preview.queue_preview", return_value=True)
@patch("src.factory.autopilot.autopilot_status")
def test_tick_refills_buffer_up_to_batch(status, queue):
    status.return_value = _status(ready=1, building=1, candidates=["a", "b", "c", "d", "e"])
    assert autopilot_tick() == ["a", "b", "c"]  # 5 - (1 ready + 1 building)
    queue.assert_any_call("a", actor="autopilot")


@patch("src.factory.preview.queue_preview", return_value=True)
@patch("src.factory.autopilot.autopilot_status")
def test_tick_respects_daily_target(status, queue):
    status.return_value = _status(built_today=9, candidates=["a", "b", "c"])
    assert autopilot_tick() == ["a"]  # only 1 of 10 left today
    status.return_value = _status(built_today=10, candidates=["a"])
    assert autopilot_tick() == []
    assert queue.call_count == 1


@patch("src.factory.preview.queue_preview")
@patch("src.factory.autopilot.autopilot_status")
def test_tick_noop_when_buffer_full(status, queue):
    status.return_value = _status(ready=5, candidates=["a", "b"])
    assert autopilot_tick() == []
    queue.assert_not_called()


@patch("src.factory.autopilot.get_supabase")
def test_status_counts_cold_buffer_and_skips_failed(get_sb):
    sb = MagicMock()

    def table(name):
        t = MagicMock()
        data = {
            # 3 preview_requested events today
            "events": [{"id": "e1"}, {"id": "e2"}, {"id": "e3"}],
            # cold leads ordered by score desc
            "leads": [{"id": "l1", "score": 90}, {"id": "l2", "score": 80},
                      {"id": "l3", "score": 70}, {"id": "l4", "score": 60}],
            # l1 ready, l2 building, l3 failed (manual retry only), l5 not COLD anymore
            "sites": [{"lead_id": "l1", "status": "deployed"},
                      {"lead_id": "l2", "status": "building"},
                      {"lead_id": "l3", "status": "failed"},
                      {"lead_id": "l5", "status": "deployed"}],
        }[name]
        for chain in ("select.eq.gte", "select.eq.order", "select.eq"):
            target = t
            for attr in chain.split("."):
                target = getattr(target, attr).return_value
            target.execute.return_value.data = data
        return t

    sb.table.side_effect = table
    get_sb.return_value = sb

    s = autopilot_status()
    assert s["built_today"] == 3
    assert s["ready"] == 1  # l1 only; l5's preview isn't for a COLD lead
    assert s["building"] == 1
    assert s["candidates"] == ["l4"]  # l3 excluded: failed preview stays manual


def test_autopilot_endpoints_require_password(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "pw")
    assert client.get("/admin/autopilot").status_code == 401
    assert client.post("/admin/autopilot/tick").status_code == 401


@patch("src.factory.autopilot.autopilot_status")
def test_admin_autopilot_hides_candidate_ids(status, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "pw")
    status.return_value = _status(built_today=4, ready=2, candidates=["a", "b", "c"])
    body = client.get("/admin/autopilot", headers={"X-Admin-Password": "pw"}).json()
    assert body["remaining_cold"] == 3
    assert "candidates" not in body
