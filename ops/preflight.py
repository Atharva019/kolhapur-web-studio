#!/usr/bin/env python3
"""Pilot readiness check (task 4.6): prints GO / NO-GO with reasons.

Usage: python ops/preflight.py
       RUN_ADVERSARIAL=1 python ops/preflight.py   (also replays the live adversarial suite — costs LLM quota)
"""

import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from src.agent.state import STATES, TRANSITIONS  # noqa: E402
from src.db.client import get_supabase  # noqa: E402
from src.hunter.importer import rows_to_leads  # noqa: E402


def check_suppression() -> str | None:
    if "OPTED_OUT" not in STATES or TRANSITIONS["OPTED_OUT"]:
        return "OPTED_OUT missing from state machine or not terminal"
    kept, skipped = rows_to_leads(
        [{"name": "X", "category": "Cafe", "phone": "+91 1"}], "Kolhapur", "mr", suppressed={"+91 1"}
    )
    if kept or not skipped:
        return "importer does not honor the suppression list"
    return None


def check_unit_tests() -> str | None:
    env = {**os.environ}
    if os.environ.get("RUN_ADVERSARIAL"):
        env["RUN_ADVERSARIAL"] = "1"  # live adversarial replay included
    res = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT / "backend",
                         capture_output=True, text=True, env=env)
    if res.returncode != 0:
        return f"pytest failed:\n{res.stdout[-500:]}"
    return None


def check_dry_run() -> str | None:
    rows = (get_supabase().table("sites").select("id").eq("kind", "delivery")
            .eq("status", "deployed").limit(1).execute().data)
    return None if rows else "no deployed delivery site — full dry run has not passed"


def check_previews() -> str | None:
    rows = (get_supabase().table("sites").select("url").eq("kind", "preview")
            .eq("status", "deployed").limit(3).execute().data)
    if not rows:
        return "no live preview sites"
    for r in rows:
        try:
            # CF bot-blocks python-urllib's default agent; any browser-ish UA passes
            req = urllib.request.Request(r["url"], headers={"User-Agent": "Mozilla/5.0 (preflight)"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status != 200:
                    return f"{r['url']} returned {resp.status}"
        except Exception as exc:
            return f"{r['url']} unreachable: {exc}"
    return None


def check_playbook() -> str | None:
    return None if (ROOT / "OPERATOR.md").is_file() else "OPERATOR.md missing"


CHECKS = [
    ("suppression", check_suppression),
    ("tests", check_unit_tests),
    ("dry run", check_dry_run),
    ("previews live", check_previews),
    ("playbook", check_playbook),
]

if __name__ == "__main__":
    failures = []
    for name, fn in CHECKS:
        problem = fn()
        print(f"[{'ok' if problem is None else 'FAIL'}] {name}" + (f" — {problem}" if problem else ""))
        if problem:
            failures.append(name)
    if not os.environ.get("RUN_ADVERSARIAL"):
        print("(adversarial suite not replayed — run RUN_ADVERSARIAL=1 ops/preflight.py before the real pilot)")
    print("\nGO" if not failures else f"\nNO-GO: {', '.join(failures)}")
    sys.exit(1 if failures else 0)
