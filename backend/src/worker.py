"""Event-poller worker: polls the events table, dispatches, marks processed.

Single worker by design (doc 09 seam). Stateless — all state lives in Postgres.
Run: python -m src.worker
"""

import sys
import time
from datetime import datetime, timezone

from src.db.client import get_supabase

POLL_INTERVAL_SECONDS = 5
BATCH_SIZE = 20
AUTOPILOT_EVERY_POLLS = 12  # ~60s: refill the ready-preview buffer after sends


def handle_message_received(event: dict) -> None:
    from src.agent.runner import run_agent  # local import: keeps worker startup light

    payload = event["payload"]
    reply = run_agent(payload["lead_id"], payload["text"])
    get_supabase().table("events").insert({
        "type": "message_send",
        "entity_id": payload["lead_id"],
        "payload": {"lead_id": payload["lead_id"], "text": reply},
    }).execute()


def handle_payment_confirmed(event: dict) -> None:
    from src.factory.pipeline import deliver  # local import: keeps worker startup light

    deliver(event["payload"]["deal_id"])


def handle_preview_requested(event: dict) -> None:
    from src.factory.preview import run_preview  # local import: keeps worker startup light

    run_preview(event["entity_id"])


HANDLERS = {
    "message_received": handle_message_received,
    "payment_confirmed": handle_payment_confirmed,
    "preview_requested": handle_preview_requested,
    # message_send is consumed by the delivery channel (operator copy-paste for now)
    # site_deployed is informational (dashboard/ops)
}


def process_event(event: dict) -> None:
    print(f"[worker] event {event['id']} type={event['type']}")
    handler = HANDLERS.get(event["type"])
    if handler:
        try:
            handler(event)
        except Exception as exc:
            # handler owns its own alerting; mark processed so a poison event
            # can't wedge the queue in a retry loop
            print(f"[worker] handler failed for {event['id']}: {type(exc).__name__}: {exc}")


def poll_once(sb) -> int:
    """Process one batch of unprocessed events. Returns number processed.

    Idempotent: the update is guarded on processed_at still being null,
    so re-running over the same event is a no-op.
    """
    rows = (
        sb.table("events")
        .select("*")
        .is_("processed_at", "null")
        .order("created_at")
        .limit(BATCH_SIZE)
        .execute()
        .data
    )
    for event in rows:
        process_event(event)
        (
            sb.table("events")
            .update({"processed_at": datetime.now(timezone.utc).isoformat()})
            .eq("id", event["id"])
            .is_("processed_at", "null")
            .execute()
        )
    return len(rows)


def autopilot_tick_safe() -> None:
    from src.factory.autopilot import autopilot_tick  # local import: keeps worker startup light

    try:
        queued = autopilot_tick()
        if queued:
            print(f"[worker] autopilot queued {len(queued)} preview(s)")
    except Exception as exc:
        print(f"[worker] autopilot tick failed: {type(exc).__name__}: {exc}")


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)  # logs stay visible under nohup/pipes
    sb = get_supabase()
    print(f"[worker] polling events every {POLL_INTERVAL_SECONDS}s")
    polls = 0
    while True:
        poll_once(sb)
        polls += 1
        if polls % AUTOPILOT_EVERY_POLLS == 0:
            autopilot_tick_safe()
        time.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
