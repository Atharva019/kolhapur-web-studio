#!/usr/bin/env python3
"""Relay a client's WhatsApp reply to the agent, print the response to copy back (task 4.3).

Usage: python ops/relay.py --lead-id <uuid> "their message"
       python ops/relay.py --lead-id <uuid>          (reads message from stdin)
Human stays in the loop: nothing is sent automatically.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from src.agent.runner import run_agent  # noqa: E402
from src.agent.state import IllegalTransition, transition  # noqa: E402
from src.db.client import get_supabase  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lead-id", required=True)
    parser.add_argument("message", nargs="?", help="client's message; omit to read from stdin")
    args = parser.parse_args()
    text = (args.message or sys.stdin.read()).strip()
    if not text:
        sys.exit("empty message")

    lead = get_supabase().table("leads").select("status").eq("id", args.lead_id).single().execute().data
    if lead["status"] == "CONTACTED":  # first reply moves the funnel
        try:
            transition(args.lead_id, "REPLIED", actor="operator", reason="client replied on WhatsApp")
        except IllegalTransition:
            pass
    print(run_agent(args.lead_id, text))
