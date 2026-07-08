# Leads Tab + Dashboard Previews + Token Savings — Design

Approved 2026-07-09 (options chosen: queue-to-local-worker previews; implement
token wins now; single new Leads tab).

## Problem

The dashboard (Today + Approvals) had no view of leads past first contact and
no way to trigger previews away from the laptop. The generator leaked tokens:
1 LLM call per preview (the volume path) and 2 per revision.

## Design

**Leads tab** (3rd bottom-nav tab): status filter chips — Contacted /
Talking / Paid / Delivered / All — over cards showing name, phone, category,
score, status, deal price + payment status, WhatsApp link, preview state, and
operator-meaningful transitions only (CONTACTED→REPLIED, REVIEW→DELIVERED,
DELIVERED→CLOSED). COLD stays on Today's outreach queue. Data from one new
`GET /admin/leads` (3 Supabase queries — leads ≠ COLD, preview sites, deals
with nested payments — merged server-side).

**Dashboard-triggered previews**: `POST /admin/leads/{id}/preview` upserts the
preview `sites` row to `pending` and inserts a `preview_requested` event
(deduped on unprocessed events). The existing local worker poller handles it
via `run_preview` in the new `backend/src/factory/preview.py` (extracted from
`ops/generate-preview.py`, which is now a thin CLI). Status flows
pending → building → deployed/failed in the sites row; failures audit
`preview_failed`. Constraint driving this shape: Render's Python service
cannot run Node/wrangler; the shared Supabase events table bridges cloud
button → laptop builder.

**Token savings**: previews use `bank_copy` (per-category English templates,
name/address substituted — 0 LLM calls; legacy `generate_copy` deleted).
Delivery stores its generated copy in `sites.config.copy`; revisions reuse it
and only call `map_changes` (2 calls → 1), with a one-time `generate_site_copy`
backfill for pre-storage sites. Full profile + remaining levers: `docs/tokens.md`.

## Accepted risks

Worker offline → previews sit at "Queued" (shown honestly, retry deduped).
Dedup is check-then-insert; a double-tap race wastes at most one idempotent
rebuild. Legacy delivered deals pay 2 calls on their first revision only.
