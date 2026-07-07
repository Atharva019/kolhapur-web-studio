# Mobile command center + always-online hosting

Approved by operator 2026-07-07. Free-tier only (zero-cost constraint holds).

## Goal
Operator runs the whole OPERATOR.md daily loop from a phone, against a dashboard/backend that is online 24/7.

## Dashboard (Next.js, static export)
- Two tabs, sticky bottom tab bar on mobile, top bar with refresh, dark mode via `prefers-color-scheme`, PWA manifest for Add to Home Screen.
- **Today** (default): funnel stat tiles (contacted/replied/proposed/paid from `/admin/overview`), NEEDS_HUMAN list with one-tap resume (transition back to REPLIED), outreach queue = top COLD leads by score with preview flag + "Mark contacted" button.
- **Approvals**: existing deal cards restyled for thumbs (full-width actions, h-11+ targets, transcript in scrollable dialog).
- `/chat/[leadId]` becomes `/chat?lead=` (static export can't do dynamic routes). Root `/` client-redirects to `/admin`.
- `NEXT_PUBLIC_API_URL` points at the Render backend in production builds.

## Backend (FastAPI)
- `GET /admin/overview` (X-Admin-Password): `{funnel, escaped, needs_human: [...], queue: [...]}`. Funnel math moves from `ops/funnel.py` into `src/metrics.py`; ops script re-imports it.
- `POST /admin/leads/{id}/transition` `{to, reason?}` (X-Admin-Password): calls the existing state machine `transition()` — legality validated there, audited as always. 409 on IllegalTransition.
- CORS origins from `CORS_ORIGINS` env (comma list; default localhost:3000).

## Hosting
- **Backend → Render.com free web service** from a new private GitHub repo ([HUMAN]: create repo+push, create service, paste env vars). Sleeps after 15 min idle (~50s wake) — acceptable. Enables real Razorpay test webhooks ([HUMAN]: set webhook URL).
- **Dashboard → Cloudflare Pages** static export, deployed with existing wrangler credentials (no GitHub dependency).
- **Factory worker stays local** (needs Node/wrangler/memory; free tiers can't). Payments land in DB from anywhere; sites build when the PC is on.
- **Security**: long generated ADMIN_PASSWORD replaces `1929` before anything is public.

## Testing
- Unit: overview endpoint funnel math (reuses existing funnel tests), transition endpoint legality/auth (mocked DB where existing tests do).
- Live: dashboard on phone viewport; overview + mark-contacted round trip against real DB; Pages deploy 200.

## Out of scope
Voice (Phase 5, locked), auto-sending WhatsApp, lead editing UI, multi-operator auth.
