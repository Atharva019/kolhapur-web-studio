#!/usr/bin/env python3
"""Instantly suppress a contact (task 4.2). OPTED_OUT is terminal — never re-contact.

Usage: python ops/opt-out.py --phone "+91 98765 43210"
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from src.agent.state import IllegalTransition, transition  # noqa: E402
from src.db.client import get_supabase  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phone", required=True)
    args = parser.parse_args()

    leads = get_supabase().table("leads").select("id,name,status").eq("phone", args.phone.strip()).execute().data
    if not leads:
        sys.exit(f"no lead with phone {args.phone!r}")
    for lead in leads:
        if lead["status"] == "OPTED_OUT":
            print(f"{lead['name']}: already opted out")
            continue
        try:
            transition(lead["id"], "OPTED_OUT", actor="operator", reason="client requested stop")
            print(f"{lead['name']}: OPTED_OUT (was {lead['status']})")
        except IllegalTransition as e:
            print(f"{lead['name']}: {e}")
