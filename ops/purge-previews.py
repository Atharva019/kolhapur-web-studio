#!/usr/bin/env python3
"""Delete expired preview sites from Cloudflare Pages (task 3.7).

Usage: python ops/purge-previews.py [--dry-run]
Cron-friendly; free tier caps Pages projects at 100, so previews must die.
"""

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from src.db.client import get_supabase  # noqa: E402
from src.factory.deploy import _wrangler  # noqa: E402
from src.agent.state import audit  # noqa: E402


def purge(dry_run: bool = False) -> int:
    sb = get_supabase()
    now = datetime.now(timezone.utc).isoformat()
    expired = (
        sb.table("sites").select("id,url,lead_id")
        .eq("kind", "preview").eq("status", "deployed").lt("expires_at", now)
        .execute().data
    )
    for site in expired:
        project = site["url"].removeprefix("https://").split(".pages.dev")[0]
        print(f"purging {project} (lead {site['lead_id']})")
        if dry_run:
            continue
        res = _wrangler("pages", "project", "delete", project, "--yes")
        if res.returncode != 0 and "not found" not in (res.stdout + res.stderr).lower():
            print(f"  FAILED: {res.stderr[-200:]}")
            continue
        sb.table("sites").update({"status": "purged"}).eq("id", site["id"]).execute()
        audit("ops", "preview_purged", "lead", site["lead_id"], {"project": project})
    return len(expired)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    n = purge(args.dry_run)
    print(f"{n} expired preview(s){' (dry run)' if args.dry_run else ''}")
