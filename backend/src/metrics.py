"""Funnel math shared by ops/funnel.py and the /admin/overview endpoint."""

from src.agent.state import PIPELINE

STAGES = [  # label → lead has reached at least this pipeline state
    ("contacted", "CONTACTED"),
    ("replied", "REPLIED"),
    ("conversing", "QUALIFYING"),
    ("proposed", "PACKAGE_PROPOSED"),
    ("approved", "APPROVED"),
    ("paid", "PAID"),
]


def funnel_counts(statuses: list[str]) -> list[tuple[str, int]]:
    """Cumulative: a PAID lead also counts as contacted, replied, etc."""
    idx = {s: i for i, s in enumerate(PIPELINE)}
    reached = [idx[s] for s in statuses if s in idx]
    return [(label, sum(1 for r in reached if r >= idx[state])) for label, state in STAGES]
