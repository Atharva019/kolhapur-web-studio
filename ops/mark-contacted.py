#!/usr/bin/env python3
"""Log that the first outreach message was sent (playbook step).

Usage: python ops/mark-contacted.py --lead-id <uuid>
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from src.agent.state import IllegalTransition, transition  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lead-id", required=True)
    args = parser.parse_args()
    try:
        print(transition(args.lead_id, "CONTACTED", actor="operator", reason="first outreach sent"))
    except IllegalTransition as e:
        sys.exit(str(e))
