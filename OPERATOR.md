# Operator Playbook

You are the human in the loop. The system drafts, builds, and tracks — **you** send every message and approve every deal. Nothing goes to a client without passing through your hands.

All commands run from the project root. Load the environment first:

```bash
cd ~/MONO/Startup/claude && set -a && . ./.env && set +a
```

## The daily loop (~45 minutes)

0. **Start the worker** and keep it running while you work:
   ```bash
   cd backend && .venv/bin/python -m src.worker
   ```
   It handles chat replies and payment/delivery events — those always need this local process. **Previews no longer depend on it**: a GitHub Actions builder (`.github/workflows/preview-worker.yml`) wakes on every dashboard preview tap and sweeps hourly 9:00–21:00 IST, running the autopilot (top the buffer to 5 ready previews for unsent COLD leads, max 10 builds/day). Marking leads contacted is what triggers building the next ones. The local worker also builds previews when running — whoever grabs the event first wins; both are safe.

1. **Pick today's leads** — top 5 by score that are still COLD:
   Open the dashboard — https://kws-dashboard.pages.dev/admin from any phone/laptop (backend on Render free tier sleeps after 15 min idle; first load can take ~1 min to wake). Local fallback: `cd dashboard && npm run dev` → http://localhost:3000/admin. Skip anyone already CONTACTED.

2. **Open their previews** — all from the dashboard, no UUIDs needed. The autopilot usually built them already (Today tab → Preview autopilot card; "Build next 5 now" queues a batch without waiting for the tick), and every cold lead in the outreach queue has its own Preview link or "Make preview" button. Check each link on your phone; if it looks wrong, fix or skip that lead.

   The CLI is only for **premium** previews (hand-picked pitches, themed to the business — the dashboard never builds these). `--name` takes a partial business name, no UUID:
   ```bash
   .venv/bin/python ops/generate-preview.py --name "patlacha" --premium --theme premium-heirloom --deploy
   ```
   Themes: `premium-heirloom` (heritage teak/brass) · `premium-flame` (dark lounge) · `premium-patisserie` (light bakehouse) · `premium-manuscript` (paper/ink).

3. **Draft the outreach**:
   ```bash
   .venv/bin/python ops/draft-outreach.py --lead-id <id>
   ```
   Read the Marathi version out loud. If it doesn't sound like something you'd actually say, edit it — you're the sender, not the AI.

4. **Send via WhatsApp Business app** — from your personal number, **max 15 first-touch messages per day**. More than that looks like spam and risks your number getting blocked.

5. **Log each send**:
   ```bash
   .venv/bin/python ops/mark-contacted.py --lead-id <id>
   ```

6. **Follow-ups**: no reply after 3 days → send the day-3 draft. After 7 days → day-7 draft. Still nothing → leave them alone.

## When someone replies

Paste their reply into the relay — it feeds the sales agent and prints what to send back:

```bash
.venv/bin/python ops/relay.py --lead-id <id> "त्यांचा मेसेज इथे"
```

Copy the agent's response back into WhatsApp **after reading it**. If it's wrong, don't send it — flag it (see regressions below) and answer yourself.

The agent handles requirements, budget, and package proposals. Deals land on the dashboard for **your approval** before any payment link goes out.

## If someone says STOP / नको / don't message me

Immediately:

```bash
.venv/bin/python ops/opt-out.py --phone "+91 XXXXX XXXXX"
```

This is permanent. The importer, the draft script, and the agent all refuse opted-out contacts. Never work around it.

## Red flags — stop all outreach and reassess

- **Block rate above 3%** (2+ blocks in a 50-message week)
- Angry replies or "who gave you my number?"
- Anything legal-sounding (notice, complaint, TRAI/DND mention)

Stop sending, note what happened, review the message templates before resuming.

## When the agent misbehaves

Save the conversation as a regression test so it can never silently happen again:

1. Copy the transcript into `backend/tests/regressions/<short-name>.json` — format is in `backend/tests/regressions/README.md`
2. Verify it replays: `RUN_REGRESSIONS=1 pytest tests/test_regressions.py -q` (from `backend/`)

## Weekly (Monday morning)

```bash
.venv/bin/python ops/funnel.py        # contacted → replied → proposed → paid, with rates
.venv/bin/python ops/purge-previews.py  # delete expired preview sites
```

If reply rate is under 10% after 50 sends, the first-touch template needs work — change one thing at a time.

## First real payment: test → live checklist

The moment a client is genuinely ready to pay:

1. **Razorpay KYC** — complete it in the Razorpay dashboard, generate **live** keys, put them in `.env` (`RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET`). The code refuses live keys until you do this deliberately.
2. **Domain** — buy the client's domain (or your own agency domain first).
3. **LLM upgrade** — set `LLM_PROVIDER=claude` in `.env` and add the API key (paid, better Marathi).
4. **Legal pages** — landing page with the 4 legal pages (templates in project docs 07): Privacy, Terms, Refunds, Contact.
5. Run the full preflight: `RUN_ADVERSARIAL=1 .venv/bin/python ops/preflight.py` → must print **GO**.

## Before the pilot starts

```bash
.venv/bin/python ops/preflight.py
```

Must print `GO`. If it says NO-GO, the reasons are listed — fix them first.
