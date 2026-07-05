#!/usr/bin/env python3
"""Usage: python ops/import-leads.py [leads.csv]"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from src.hunter.importer import import_csv  # noqa: E402

if __name__ == "__main__":
    import_csv(sys.argv[1] if len(sys.argv) > 1 else "leads.csv")
