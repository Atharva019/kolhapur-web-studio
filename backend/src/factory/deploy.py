"""Deployer (task 3.5): built site dir → Cloudflare Pages via wrangler CLI.

Free tier: unlimited static requests, 500 builds/month — we build locally so
only uploads count. Project per site → https://{slug}.pages.dev. Redeploys of
the same slug are idempotent (same project, new upload).
"""

import os
import subprocess
from pathlib import Path

from src.agent.state import audit
from src.db.client import get_supabase

SITES = Path(__file__).resolve().parents[3] / "sites"


def _wrangler(*args: str) -> subprocess.CompletedProcess:
    env = {**os.environ,
           "CLOUDFLARE_API_TOKEN": os.environ["CLOUDFLARE_API_TOKEN"],
           "CLOUDFLARE_ACCOUNT_ID": os.environ["CLOUDFLARE_ACCOUNT_ID"]}
    return subprocess.run(["npx", "wrangler", *args], cwd=SITES, env=env,
                          capture_output=True, text=True)


def _ensure_project(project: str) -> None:
    res = _wrangler("pages", "project", "create", project, "--production-branch", "main")
    if res.returncode != 0 and "already exists" not in (res.stdout + res.stderr):
        raise RuntimeError(f"pages project create failed: {res.stderr[-400:]}")


def deploy_site(out_dir: Path, slug: str, deal_id: str | None = None) -> str:
    """Upload a built static dir to CF Pages, record it, return the live URL."""
    project = slug[:58].rstrip("-")
    _ensure_project(project)
    res = _wrangler("pages", "deploy", str(out_dir), "--project-name", project,
                    "--branch", "main", "--commit-dirty=true")
    if res.returncode != 0:
        raise RuntimeError(f"pages deploy failed: {res.stderr[-400:]}")
    url = f"https://{project}.pages.dev"

    sb = get_supabase()
    if deal_id:
        existing = sb.table("sites").select("id").eq("deal_id", deal_id).limit(1).execute().data
        row = {"url": url, "status": "deployed"}
        if existing:
            sb.table("sites").update(row).eq("id", existing[0]["id"]).execute()
        else:
            sb.table("sites").insert({**row, "deal_id": deal_id}).execute()
        sb.table("events").insert({
            "type": "site_deployed",
            "entity_id": deal_id,
            "payload": {"deal_id": deal_id, "url": url},
        }).execute()
    # entity_id is uuid; previews have no deal, so the slug goes in detail instead
    audit("factory", "site_deployed", "deal", deal_id, {"url": url, "slug": slug})
    return url
