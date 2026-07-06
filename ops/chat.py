#!/usr/bin/env python3
"""Interactive chat with the sales agent, no browser needed.

Usage: python ops/chat.py --lead-id <uuid>
Type a message, get the agent's reply. Ctrl+D or 'quit' to exit.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from src.agent.runner import run_agent  # noqa: E402
from src.db.client import get_supabase  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lead-id", required=True)
    args = parser.parse_args()

    lead = get_supabase().table("leads").select("name,status").eq("id", args.lead_id).single().execute().data
    print(f"Chatting as lead: {lead['name']} (status: {lead['status']}). 'quit' to exit.\n")

    while True:
        try:
            text = input("you> ").strip()
        except EOFError:
            break
        if not text or text.lower() in ("quit", "exit"):
            break
        print(f"agent> {run_agent(args.lead_id, text)}\n")
