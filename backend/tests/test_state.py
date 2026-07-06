from unittest.mock import MagicMock, patch

import pytest

from src.agent.state import ESCAPES, PIPELINE, TRANSITIONS, IllegalTransition, transition


def _sb_with_status(status: str) -> MagicMock:
    sb = MagicMock()
    sb.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value.data = {
        "status": status
    }
    return sb


def _legal_pairs() -> list[tuple[str, str]]:
    return [(f, t) for f, targets in TRANSITIONS.items() for t in targets]


@pytest.mark.parametrize("from_state,to_state", _legal_pairs())
def test_every_legal_transition(from_state, to_state):
    sb = _sb_with_status(from_state)
    with patch("src.agent.state.get_supabase", return_value=sb):
        assert transition("lead-1", to_state) == to_state
    sb.table.return_value.update.assert_called_once_with({"status": to_state})


ILLEGAL = [
    ("COLD", "PAID"),            # skipping the whole pipeline
    ("DEAD", "COLD"),            # DEAD is terminal
    ("PAID", "COLD"),            # no going backwards
    ("CONTACTED", "APPROVED"),   # skipping qualification
    ("CLOSED", "IN_PRODUCTION"), # reopening a closed deal
]


@pytest.mark.parametrize("from_state,to_state", ILLEGAL)
def test_illegal_transitions_raise_and_audit(from_state, to_state):
    sb = _sb_with_status(from_state)
    with patch("src.agent.state.get_supabase", return_value=sb):
        with pytest.raises(IllegalTransition):
            transition("lead-1", to_state)
    inserted = sb.table.return_value.insert.call_args[0][0]
    assert inserted["action"] == "illegal_transition_rejected"
    sb.table.return_value.update.assert_not_called()


def test_concurrent_transition_conflict_raises():
    # TOCTOU guard: update matched zero rows because status changed after validation
    sb = _sb_with_status("COLD")
    sb.table.return_value.update.return_value.eq.return_value.eq.return_value.execute.return_value.data = []
    with patch("src.agent.state.get_supabase", return_value=sb):
        with pytest.raises(IllegalTransition, match="concurrently"):
            transition("lead-1", "CONTACTED")
    inserted = sb.table.return_value.insert.call_args[0][0]
    assert inserted["action"] == "transition_conflict"


def test_escapes_reachable_from_every_pipeline_state():
    for state in PIPELINE:
        for escape in ESCAPES:
            assert escape in TRANSITIONS[state]
