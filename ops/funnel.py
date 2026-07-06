#!/usr/bin/env python3
"""Weekly funnel metrics from lead statuses (task 4.4).

Usage: python ops/funnel.py
Cumulative: a PAID lead also counts as contacted, replied, etc.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from src.agent.state import PIPELINE  # noqa: E402
from src.db.client import get_supabase  # noqa: E402

STAGES = [  # label → lead has reached at least this pipeline state
    ("contacted", "CONTACTED"),
    ("replied", "REPLIED"),
    ("conversing", "QUALIFYING"),
    ("proposed", "PACKAGE_PROPOSED"),
    ("approved", "APPROVED"),
    ("paid", "PAID"),
]


def funnel_counts(statuses: list[str]) -> list[tuple[str, int]]:
    idx = {s: i for i, s in enumerate(PIPELINE)}
    reached = [idx[s] for s in statuses if s in idx]
    return [(label, sum(1 for r in reached if r >= idx[state])) for label, state in STAGES]


if __name__ == "__main__":
    rows = get_supabase().table("leads").select("status").execute().data
    statuses = [r["status"] for r in rows]
    total = len(statuses)
    escaped = {s: statuses.count(s) for s in ("NEEDS_HUMAN", "DEAD", "OPTED_OUT") if s in statuses}

    print(f"total leads: {total}")
    prev = None
    for label, count in funnel_counts(statuses):
        rate = f"  ({count / prev:.0%} of previous)" if prev else ""
        print(f"{label:>10}: {count}{rate}")
        prev = count or None  # avoid div-by-zero downstream
    if escaped:
        print("outside pipeline:", ", ".join(f"{k}={v}" for k, v in escaped.items()))
