# AI Website Sales & Delivery Agent — Build Instructions

You are Claude Code executing a phased build loop. This file is your operating manual. Read it fully before any work.

## Project summary

System that: imports local-business leads (cafes/restaurants/resorts without websites) → operator does outreach via WhatsApp/IG (manual, AI-drafted) → conversational agent gathers requirements + budget → matches to a package tier → human approves via dashboard → Razorpay payment (TEST MODE for now) → factory assembles website from component library → deploys to Cloudflare Pages.

**Zero-cost constraint (dev phase):** No paid services. LLM = Gemini API free tier (or Groq) behind a LangChain abstraction. Leads = CSV import (no Places API). WhatsApp = operator copy-paste (no BSP). Hosting = local dev + free tiers. Razorpay = test mode only.

## The execution loop

1. Read `PROGRESS.md` → find current phase and current task
2. Open `phases/phase-N.md` for the current phase
3. Execute tasks in order. Small commits, one logical change each
4. After all tasks: run that phase's ACCEPTANCE TESTS section
5. All tests pass → update `PROGRESS.md` (mark phase complete, set next phase), commit, proceed
6. Any test fails → fix before proceeding. Never skip a failing acceptance test
7. Task marked `[HUMAN]` → stop, print clear instructions for the human, wait. Do not fake or mock human steps

## Hard rules

- NEVER hardcode secrets. All keys via `.env` (gitignored). `.env.example` documents every var
- NEVER call paid APIs. If a task seems to need one, the phase file names the free substitute — use it
- All LLM calls go through `src/llm/provider.py` abstraction. Provider chosen by env var `LLM_PROVIDER`. Adding Claude later must be a config change, not a refactor
- All prices/features come from the `packages` table via tools — never from LLM generation. `propose_deal` validates bounds server-side and rejects out-of-range values
- Every state change writes to `audit_log`
- Stateless workers: all conversation state in Postgres, none in process memory
- Multi-tenancy columns (`city`, `region`, `language`) exist from the first migration even though pilot is one city
- Idempotency: every event handler safe to re-run (keyed on event id / order id)
- Python 3.11+, FastAPI, type hints everywhere, pytest for all logic. Frontend: Next.js 14+ App Router, TypeScript, Tailwind, shadcn/ui
- Write tests BEFORE marking any task done. Target: every tool function, the state machine, the package matcher, and the deal-bounds validator have unit tests
- Keep a `DECISIONS.md` log: any time you make a judgment call the phase file doesn't cover, record it there in one line

## Repo layout (create in Phase 0)

```
/
├── CLAUDE.md, PROGRESS.md, DECISIONS.md
├── phases/
├── .env.example
├── backend/          FastAPI app
│   ├── src/
│   │   ├── llm/      provider.py abstraction (gemini|groq|claude)
│   │   ├── agent/    tools, prompts, state machine
│   │   ├── hunter/   CSV import + scoring
│   │   ├── factory/  site generation pipeline
│   │   ├── billing/  razorpay test-mode integration
│   │   └── db/       supabase client, migrations
│   └── tests/
├── dashboard/        Next.js approval dashboard + chat widget
├── sites/            component library + templates + generated output
│   ├── library/      curated shadcn blocks, themes
│   └── templates/    cafe/, restaurant/, resort/
└── ops/              scripts: import-leads, deploy-site, dry-run
```

## Human checkpoints you will hit

Supabase project creation, Gemini API key, Razorpay test account, Cloudflare account, WhatsApp outreach sending. Each is marked `[HUMAN]` in phase files with exact instructions to print.

## When confused

If a phase file is ambiguous: choose the simplest option that satisfies the acceptance test, record it in DECISIONS.md, continue. If genuinely blocked: stop and print a clear question for the human. Never invent scope beyond the phase file.
