# Phase 3 — Factory + Deploy + Full Dry Run

Goal: paid deal → live website with zero manual steps. Free hosting.

## Tasks

3.1 Requirements → build-spec compiler (`src/factory/spec.py`): validated requirements.spec + package tier → BuildSpec (pydantic): template, theme, blocks[] (tier-filtered from library index), copy_slots, assets. NEVER reads raw transcript text — only structured spec fields (flaw F4).

3.2 Copy generator (`src/factory/copy.py`): LLM fills copy_slots (tagline, about, section intros, menu descriptions if provided) in lead's language. Keep prompts token-lean (free tier). Profanity/claims sanity check pass on output.

3.3 Assembler (`src/factory/build.py`): BuildSpec → instantiate template → inject blocks + copy + assets (client photos from Supabase storage; fallback stock from a bundled free-license pack in `sites/assets/stock/` — flaw F7) → `next build` static export → output dir.

3.4 [HUMAN] Print instructions: create free Cloudflare account, get API token with Pages permission, `.env` it.

3.5 Deployer (`src/factory/deploy.py`): wrangler CLI → CF Pages project per site (`{slug}.pages.dev`), returns live URL → sites table updated → `site_deployed` event → delivery message queued in conversation + notify operator. Idempotent redeploys.

3.6 Wire pipeline: `payment_confirmed` event → spec → copy → build → deploy → REVIEW state. Failures → BUILD_FAILED status + operator alert; client sees "finalizing" message, never an error.

3.7 Preview-at-scale: extend generate-preview to deploy previews to CF Pages too (watermarked, `previews-{slug}.pages.dev`), record expiry date 30 days (cleanup script `ops/purge-previews.py`).

3.8 Revision flow v1 (manual-friendly): `ops/revise.py --deal-id X --changes changes.md` → LLM maps consolidated change list to spec edits → rebuild → redeploy → revision count decremented on deal. Guard: revisions ≤ package allowance, else print upsell message for operator.

## ACCEPTANCE TESTS
- FULL DRY RUN: fake lead → CLI chat to proposal → approve on dashboard → Razorpay test payment → webhook → site LIVE on pages.dev — zero manual steps between webhook and live URL
- Build failure injected (bad asset path) → BUILD_FAILED + alert, no crash, client-facing message correct
- 3 preview sites from real imported leads deployed; look good on mobile; watermark present
- Revision run changes live site; 2nd revision on 1-revision Starter is blocked with upsell message
