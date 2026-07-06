#!/usr/bin/env python3
"""Apply a client revision to a delivered site (task 3.8).

Usage: python ops/revise.py --deal-id <uuid> --changes changes.md
The changes file is the operator's consolidated list of client requests.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from src.factory.revise import RevisionError, revise  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--deal-id", required=True)
    parser.add_argument("--changes", required=True, help="path to a text/markdown change list")
    args = parser.parse_args()
    try:
        url = revise(args.deal_id, Path(args.changes).read_text())
    except RevisionError as e:
        print(f"BLOCKED: {e}")
        sys.exit(1)
    print(f"Revision live: {url}")
