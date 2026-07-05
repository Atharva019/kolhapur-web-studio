# Decision Log
Format: DATE | PHASE.TASK | decision | why
2026-07-05 | 0.1 | repo root = claude/ (CLAUDE.md, PROGRESS.md, phases/ already live there matching the layout) | avoids moving operator files
2026-07-05 | 0.1 | shadcn init used -d default preset (base-nova); CLI no longer takes a base-color flag | non-interactive requirement
2026-07-05 | 0.6 | retry via LangChain .with_retry + InMemoryRateLimiter instead of custom backoff code | already-installed dep covers it
2026-07-05 | 0.4 | RLS enabled with zero policies = service-role-only access (service role bypasses RLS) | simplest lockdown, policies come with public clients
2026-07-05 | 0.4-0.7 | wrote all local code before .env exists; only migration apply + live acceptance tests wait on human | maximizes progress per human roundtrip
