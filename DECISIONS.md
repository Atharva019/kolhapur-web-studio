# Decision Log
Format: DATE | PHASE.TASK | decision | why
2026-07-05 | 0.1 | repo root = claude/ (CLAUDE.md, PROGRESS.md, phases/ already live there matching the layout) | avoids moving operator files
2026-07-05 | 0.1 | shadcn init used -d default preset (base-nova); CLI no longer takes a base-color flag | non-interactive requirement
2026-07-05 | 0.6 | retry via LangChain .with_retry + InMemoryRateLimiter instead of custom backoff code | already-installed dep covers it
2026-07-05 | 0.4 | RLS enabled with zero policies = service-role-only access (service role bypasses RLS) | simplest lockdown, policies come with public clients
2026-07-05 | 0.4-0.7 | wrote all local code before .env exists; only migration apply + live acceptance tests wait on human | maximizes progress per human roundtrip
2026-07-06 | 1.4-1.6 | one Next.js static-export workspace in sites/, templates = block-id compositions, not 3 full projects | one node_modules, one build pipeline
2026-07-06 | 1.4 | blocks hand-written Tailwind (HyperUI-style), system font stacks, no webfonts | zero network at build, swap for next/font later
2026-07-06 | 1.7 | generator overwrites site.config.json then restores it; output copied to sites/output/{slug} | committed sample config stays pristine
2026-07-06 | 1.7 | leads have no menus/reviews yet: generic per-category menu + clearly-generic placeholder quotes; real data comes from Phase 2 requirements flow | preview only needs to look real
2026-07-06 | design | reversed system-font decision: 10 Google fonts self-hosted via next/font (bundled into static export, still zero-cost); themes get real type pairs | client sites must not look templated
2026-07-06 | design | palettes grounded in Kolhapur vernacular (chai/copper, lal rassa/brass, laterite/monsoon, bazaar haldi/peacock); signature elements: dotted menu leaders, typographic monogram hero, per-theme radius | avoid AI-default cream+terracotta look
2026-07-06 | 2.4 | retry via model max_retries (SDK) instead of .with_retry wrapper | wrapper broke bind_tools for agents
2026-07-06 | 2.4 | token budget = chars/4 estimate over stored history, no schema change | kill switch only needs order of magnitude
2026-07-06 | 2.4 | agent exception mid-turn → flag_human + handoff message, never a 500 | broken turn must not kill a sale
2026-07-06 | 2.2 | flag_human idempotent (re-flag = no-op) | agent may flag twice in one turn; matches re-run rule
2026-07-06 | 2.9 | dev model = gemini-2.5-flash-lite (flash free tier only 20 req/day); adversarial suite gated behind RUN_ADVERSARIAL=1 | live suite is slow + quota-bound
2026-07-06 | 2.x | Gemini free tier on this project = 20 req/day PER MODEL (flash-lite included, despite docs saying ~1000) | measured via 429 quotaValue; roleplay tests must budget calls
2026-07-06 | 2.x | Groq free tier = 100k tokens/day rolling; agent turns are ~3-9k tokens each | pace acceptance chats, don't loop them
2026-07-06 | 2.4 | empty final reply after tool calls (flash-lite quirk) → one nudge re-invoke, then handoff | blank message to a client is worse than a handoff
2026-07-06 | 2.4 | propose_deal flex docstring now spells out ±1 adjustment semantics | llama read {"pages": 1} as a page count and got server-rejected
2026-07-06 | 3.1 | block metadata regex-parsed from sites TS files, not duplicated in Python | TS stays single source of truth, no drift
2026-07-06 | 3.3 | stock photo pack deferred — gallery blocks already render themed gradient placeholders for empty images | F7 covered without bundling binaries; add pack when a client demands photos we don't have
2026-07-06 | 3.3 | site.config.json swap serialises builds (single worker) | per-build temp workspace if we ever parallelise
2026-07-06 | 3.6 | failure injection done at deploy step (broken CF token), not "bad asset path" | static builds can't fail on asset URLs (client-side); the failure-path contract (failed status + alert + soft client msg + no crash) is what matters and is fully exercised
2026-07-06 | 3.6 | worker marks poison events processed after handler failure | a failing build must not wedge the queue in a retry loop; handler owns alerting
- 2026-07-07: leads.csv gitignored — real business contact data is operational, not code. Importer normalizes compound categories ("Cafe/Bakery" -> "Cafe") and accepts reviews_count alias; audit entity_id left null for preview deploys (uuid column, slug goes in detail).
- 2026-07-07: Over-allowance block tested on the Growth deal with counter set to allowance instead of creating a Starter fixture — allowance() is package-agnostic, identical code path, saves a fixture + cleanup.
- 2026-07-07: gemini-2.0-flash free tier = 0 requests on this project (deprecated for free keys?); usable pools: 2.5-flash-lite, 2.5-flash.
- 2026-07-07: STOP handling stays manual (operator runs opt-out.py) — auto-detecting STOP in relay risks false positives on words like 'stop by'; phase file only requires manual marking.
- 2026-07-07: OPTED_OUT added to ESCAPES (reachable from any state, terminal) — no DB migration needed, leads.status is unconstrained text.
- 2026-07-07: LLM fallback chain (LLM_FALLBACKS env, runner turn loop) — adversarial suite costs ~25 req, more than one Gemini 20/day pool, so single-pool preflight could never GO; .with_fallbacks() rejected (breaks bind_tools like .with_retry). Fallback use audited as llm_fallback.
- 2026-07-07: dashboard stores admin password in localStorage (operator's own phone, PWA relaunch convenience; no third-party scripts, static export). Revisit with real sessions post-revenue.
- 2026-07-09: Leads tab excludes COLD (COLD lives on Today's outreach queue; one lead list per purpose). Preview copy is bank-templated English (zero LLM) — LLM copy is reserved for sites someone paid for. Dashboard "Make preview" queues a preview_requested event; builds run only on the operator's machine (Render has no Node), so a queued preview waits honestly until the local worker runs.
- 2026-07-11: batch2 lead selection: only Google-Maps-verified "no website" + reachable contact (phone or active IG DM); OTA-listed resorts prioritized (commission-savings pitch). Dropped 9 candidates that turned out to have sites (Serenity, Valley View Grand, Rutu's, Regal, Stonarc, Noaha's, Chandralok, SWAMI, Saptarang).
- 2026-07-12: premium previews pitch the existing Premium package (18k-30k) — no price change until operator decides; booking-form block excluded from the dining premium sequence (copy says "Book Your Stay"); scroll-reveal is IO + CSS gated behind body.js so no-JS clients still see content.
- 2026-07-12: premium themes are picked per client from the business's real identity via --theme (heirloom=Patlacha wada heritage, flame=Palash/palash tree + spirits, patisserie=Amai bakehouse light, manuscript=Kathaa books+art) — never hash-rotated like the standard pool; operator chooses at preview time.
- 2026-07-12: preview autopilot maintains an invariant (≥PREVIEW_BATCH_SIZE previews ready/building for still-COLD leads) instead of hooking the CONTACTED transition — self-heals after failures, no new state. Failed previews are excluded from auto-retry (manual retry only, so one broken lead can't eat the daily budget); daily cap counts preview_requested events per IST day (manual + auto both count toward the 10). Autopilot builds standard previews only — premium stays operator-driven via --theme.
- 2026-07-13: standard previews are dashboard-only (autopilot + per-lead Make-preview button now also on the Today cold queue); the generate-preview CLI is reserved for premium pitches and takes --name (partial, ilike) instead of a UUID — ambiguous matches print the candidate list with ids, which doubles as the UUID lookup.
- 2026-07-13: WhatsApp chat button on Today's cold queue pre-loads a first-touch message via wa.me ?text= — zero-LLM template (bank_copy precedent), playbook rules kept programmatically (sender named, preview link, STOP line, NO prices), mr/hi/en by leads.language, variant picked by hashing lead id so neighbours don't get identical texts. Prefill is cold-queue only — Leads tab (already in conversation) keeps a blank chat button. OPTED_OUT leads get no chat link at all.
