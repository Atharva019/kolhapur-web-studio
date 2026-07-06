"""Delivery pipeline (3.6): happy path, failure path, worker guard. All I/O mocked."""

from unittest.mock import MagicMock, patch

import pytest

from src.factory.spec import compile_spec

LEAD = {
    "id": "00000000-0000-0000-0000-00000000000a",
    "name": "Cafe Mitra",
    "category": "cafe",
    "phone": "+91 90000 11111",
    "address": "Rankala Road, Kolhapur",
    "city": "Kolhapur",
    "language": "mr",
    "status": "PAID",
}
DEAL = {
    "id": "00000000-0000-0000-0000-00000000000d",
    "lead_id": LEAD["id"],
    "packages": {"name": "Growth"},
    "leads": LEAD,
}


def _sb_mock():
    """Supabase mock: deals select returns DEAL, requirements empty, sites empty."""
    sb = MagicMock()

    def table(name):
        t = MagicMock()
        chain = t.select.return_value
        for m in ("eq", "limit", "single", "is_", "order", "neq"):
            getattr(chain, m, MagicMock()).return_value = chain
            setattr(chain, m, MagicMock(return_value=chain))
        if name == "deals":
            chain.execute.return_value.data = DEAL
        elif name == "requirements":
            chain.execute.return_value.data = [{"data": {"style": "simple"}}]
        else:
            chain.execute.return_value.data = []
        return t
    sb.table.side_effect = table
    return sb


@patch("src.factory.pipeline.deploy_site", return_value="https://cafe-mitra.pages.dev")
@patch("src.factory.pipeline.assemble", return_value="/tmp/out")
@patch("src.factory.pipeline.generate_site_copy", return_value={"tagline": "T", "about": "A"})
@patch("src.factory.pipeline.transition")
@patch("src.factory.pipeline.get_supabase")
def test_deliver_happy_path(get_sb, trans, gen_copy, asm, dep):
    from src.factory.pipeline import deliver

    get_sb.return_value = _sb_mock()
    url = deliver(DEAL["id"])
    assert url == "https://cafe-mitra.pages.dev"
    asm.assert_called_once()
    dep.assert_called_once()
    states = [c.args[1] for c in trans.call_args_list]
    assert states == ["IN_PRODUCTION", "REVIEW"]


@patch("src.factory.pipeline.deploy_site")
@patch("src.factory.pipeline.assemble", side_effect=RuntimeError("bad asset path"))
@patch("src.factory.pipeline.generate_site_copy", return_value={"tagline": "T", "about": "A"})
@patch("src.factory.pipeline.audit")
@patch("src.factory.pipeline.transition")
@patch("src.factory.pipeline.get_supabase")
def test_deliver_failure_alerts_and_flags(get_sb, trans, aud, gen_copy, asm, dep):
    from src.factory.pipeline import deliver, FINALIZING_MESSAGE

    sb = _sb_mock()
    get_sb.return_value = sb
    with pytest.raises(RuntimeError):
        deliver(DEAL["id"])
    dep.assert_not_called()
    assert any(c.args[1] == "build_failed" for c in aud.call_args_list)
    assert any(c.args[1] == "NEEDS_HUMAN" for c in trans.call_args_list)
    assert "अंतिम" in FINALIZING_MESSAGE  # client-facing text is a soft "finalizing", not an error


def test_worker_marks_poison_event_processed():
    from src import worker

    bad = {"id": "e1", "type": "payment_confirmed", "payload": {"deal_id": "x"}}
    with patch.dict(worker.HANDLERS, {"payment_confirmed": MagicMock(side_effect=RuntimeError("boom"))}):
        worker.process_event(bad)  # must not raise — poll_once then marks it processed
