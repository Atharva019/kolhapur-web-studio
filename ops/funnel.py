#!/usr/bin/env python3
"""Weekly funnel metrics from lead statuses (task 4.4).

Usage: python ops/funnel.py
Cumulative: a PAID lead also counts as contacted, replied, etc.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from src.db.client import get_supabase  # noqa: E402
from src.metrics import STAGES, funnel_counts  # noqa: E402, F401  (math shared with /admin/overview)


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
