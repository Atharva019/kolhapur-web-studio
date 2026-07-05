from unittest.mock import MagicMock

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


def test_health_ok(monkeypatch):
    from fastapi.testclient import TestClient

    from src import main

    monkeypatch.setattr(main, "get_supabase", lambda: MagicMock())
    assert TestClient(main.app).get("/health").json() == {"status": "ok", "db": True}
