# Token strategy — LLM cost per project

The generator was designed so the LLM writes only *copy* (short text), never
code: templates, themes, blocks, and assembly are deterministic. This doc
records the measured per-project LLM profile and the levers left.

## Per-project LLM calls (2026-07-09)

| Step | Before | After | How |
|------|--------|-------|-----|
| Preview site | 1 call | **0** | `bank_copy` — per-category templates, name/address substituted (`factory/copy.py`) |
| Delivery build (paid) | 1 call | 1 | `generate_site_copy` — one small JSON call (tagline/about/menu blurbs) |
| Revision | 2 calls | **1** | copy stored in `sites.config.copy` at delivery, reused; only `map_changes` hits the LLM |
| Outreach draft | 1 call | 1 | short prompt, operator edits anyway |
| Agent conversation | ~1 call/turn | same | capped at `MAX_TOKENS_PER_CONV` (30k) per conversation |

Previews are the volume (one per cold lead — 38 and growing), so zeroing them
is the big win: the daily Gemini pool (20 req/model) now goes entirely to
conversations and paid builds.

## Levers still on the shelf (add when a quota actually pinches)

- Point copy-only calls (`generate_site_copy`, `map_changes`) at
  `gemini-2.5-flash-lite` via a spec arg to `get_llm()` — quality bar for a
  tagline is low; keep the big model for conversations.
- `LLM_FALLBACKS` pooling already spreads load across per-model quotas.
- Batch outreach drafts (N leads, one call) if daily drafting ever exceeds a
  handful.
- Trim `map_changes`' `current` JSON to the whitelisted keys before prompting.
