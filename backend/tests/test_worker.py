from unittest.mock import MagicMock, patch

from src import worker


def _sb_returning(rows):
    sb = MagicMock()
    (
        sb.table.return_value.select.return_value.is_.return_value.order.return_value
        .limit.return_value.execute.return_value
    ).data = rows
    return sb


def test_poll_once_empty():
    assert worker.poll_once(_sb_returning([])) == 0


def test_poll_once_marks_each_event_processed_with_idempotency_guard():
    sb = _sb_returning([{"id": "e1", "type": "t"}, {"id": "e2", "type": "t"}])
    assert worker.poll_once(sb) == 2
    update = sb.table.return_value.update
    assert update.call_count == 2
    assert "processed_at" in update.call_args.args[0]
    # update must be guarded on processed_at still null (safe re-run)
    update.return_value.eq.return_value.is_.assert_called_with("processed_at", "null")


def test_poll_once_type_filter():
    sb = MagicMock()
    filtered = sb.table.return_value.select.return_value.is_.return_value.in_.return_value
    filtered.order.return_value.limit.return_value.execute.return_value.data = []
    assert worker.poll_once(sb, types=("preview_requested",)) == 0
    sb.table.return_value.select.return_value.is_.return_value.in_.assert_called_once_with(
        "type", ["preview_requested"])


@patch("src.worker.autopilot_tick_safe")
@patch("src.worker.poll_once", side_effect=[2, 1, 0])
@patch("src.worker.get_supabase")
def test_run_once_ticks_then_drains(get_sb, poll, tick):
    assert worker.run_once(types=("preview_requested",)) == 3
    tick.assert_called_once()
    assert poll.call_count == 3


def test_dispatch_cloud_worker_noop_without_env(monkeypatch):
    from src import main

    monkeypatch.delenv("GITHUB_REPO", raising=False)
    monkeypatch.delenv("GITHUB_DISPATCH_TOKEN", raising=False)
    with patch("src.main.urllib.request.urlopen") as urlopen:
        main.dispatch_cloud_worker()
        urlopen.assert_not_called()

    monkeypatch.setenv("GITHUB_REPO", "o/r")
    monkeypatch.setenv("GITHUB_DISPATCH_TOKEN", "t")
    with patch("src.main.urllib.request.urlopen") as urlopen:
        main.dispatch_cloud_worker()
        urlopen.assert_called_once()
        req = urlopen.call_args.args[0]
        assert req.full_url == "https://api.github.com/repos/o/r/dispatches"

    # network failure must never break the admin endpoint
    with patch("src.main.urllib.request.urlopen", side_effect=OSError("down")):
        main.dispatch_cloud_worker()


def test_health_ok(monkeypatch):
    from fastapi.testclient import TestClient

    from src import main

    monkeypatch.setattr(main, "get_supabase", lambda: MagicMock())
    assert TestClient(main.app).get("/health").json() == {"status": "ok", "db": True}
