"""Preview autopilot: keep a buffer of ready-to-send previews for top cold leads.

Invariant: at least PREVIEW_BATCH_SIZE previews ready or building for leads still
COLD (i.e. not yet sent). When the operator marks leads contacted the buffer drops
and the next tick queues the next top-score COLD leads without a preview, capped
at PREVIEW_DAILY_TARGET queued builds per IST day. Ticked by the worker every
~60s and by the dashboard's "Build next batch" button.
"""

import os
from datetime import datetime, time, timedelta, timezone

from src.db.client import get_supabase

IST = timezone(timedelta(hours=5, minutes=30))


def batch_size() -> int:
    return int(os.environ.get("PREVIEW_BATCH_SIZE", "5"))


def daily_target() -> int:
    return int(os.environ.get("PREVIEW_DAILY_TARGET", "10"))


def _ist_midnight_utc() -> str:
    return datetime.combine(datetime.now(IST).date(), time.min, IST).astimezone(timezone.utc).isoformat()


def autopilot_status() -> dict:
    """Counts the tick decides on; candidates = COLD leads with no preview row, best score first."""
    sb = get_supabase()
    built_today = len(
        sb.table("events").select("id").eq("type", "preview_requested")
        .gte("created_at", _ist_midnight_utc()).execute().data
    )
    cold = (sb.table("leads").select("id, score").eq("status", "COLD")
            .order("score", desc=True).execute().data)
    by_lead = {s["lead_id"]: s["status"] for s in
               sb.table("sites").select("lead_id, status").eq("kind", "preview").execute().data}
    ready = sum(1 for l in cold if by_lead.get(l["id"]) == "deployed")
    building = sum(1 for l in cold if by_lead.get(l["id"]) in ("pending", "building"))
    # failed previews are excluded from candidates: retry stays manual so one broken
    # lead can't eat the daily budget in a loop
    candidates = [l["id"] for l in cold if l["id"] not in by_lead]
    return {"built_today": built_today, "target": daily_target(), "batch": batch_size(),
            "ready": ready, "building": building, "candidates": candidates}


def autopilot_tick() -> list[str]:
    """Queue next preview builds when the ready+building buffer is below batch size."""
    from src.factory.preview import queue_preview

    s = autopilot_status()
    room = min(s["batch"] - (s["ready"] + s["building"]), s["target"] - s["built_today"])
    return [lead_id for lead_id in s["candidates"][:max(room, 0)]
            if queue_preview(lead_id, actor="autopilot")]
