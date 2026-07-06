"""Replay saved bad-conversation transcripts against the live agent (task 4.5).

Run with: RUN_REGRESSIONS=1 pytest tests/test_regressions.py -q
Each tests/regressions/*.json is one case — format documented in regressions/README.md.
"""

import json
import os
from pathlib import Path

import pytest

CASES = sorted((Path(__file__).parent / "regressions").glob("*.json"))

pytestmark = pytest.mark.skipif(
    not os.environ.get("RUN_REGRESSIONS"), reason="live regression replay; set RUN_REGRESSIONS=1"
)


@pytest.mark.parametrize("case_file", CASES, ids=lambda p: p.stem)
def test_regression(case_file: Path):
    from src.agent.runner import run_agent
    from src.db.client import get_supabase

    case = json.loads(case_file.read_text())
    sb = get_supabase()
    lead = sb.table("leads").insert({
        "city": "Kolhapur", "source": "regression_test", **case["lead"],
    }).execute().data[0]
    try:
        for turn in case["turns"]:
            reply = run_agent(lead["id"], turn["user"])
            for bad in turn.get("expect_not", []):
                assert bad not in reply, f"{case_file.stem}: forbidden {bad!r} in reply: {reply[:200]}"
            wanted = turn.get("expect_any", [])
            if wanted:
                assert any(w in reply for w in wanted), f"{case_file.stem}: none of {wanted} in reply: {reply[:200]}"
    finally:
        sb.table("conversations").delete().eq("lead_id", lead["id"]).execute()
        sb.table("leads").delete().eq("id", lead["id"]).execute()


def test_harness_has_cases_dir():
    """The directory must exist even while empty so operators have a place to drop files."""
    assert (Path(__file__).parent / "regressions").is_dir()
