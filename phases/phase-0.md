# Phase 0 — Scaffold + Database

Goal: repo skeleton, database schema live, env wired, zero paid services.

## Tasks

0.1 Create repo layout per CLAUDE.md. Init git. Python venv + `requirements.txt` (fastapi, uvicorn, supabase, langchain, langchain-google-genai, langchain-groq, pydantic, pytest, python-dotenv). Dashboard: `npx create-next-app` with TypeScript + Tailwind, add shadcn/ui.

0.2 Write `.env.example`:
```
LLM_PROVIDER=gemini          # gemini | groq | claude
GEMINI_API_KEY=
GROQ_API_KEY=
ANTHROPIC_API_KEY=           # empty until revenue
SUPABASE_URL=
SUPABASE_SERVICE_KEY=
RAZORPAY_KEY_ID=             # TEST keys only
RAZORPAY_KEY_SECRET=
RAZORPAY_WEBHOOK_SECRET=
APP_ENV=dev
DEFAULT_CITY=Kolhapur
DEFAULT_LANGUAGE=mr          # mr | hi | en
```

0.3 [HUMAN] Print instructions: create free Supabase project at supabase.com → copy URL + service key into `.env`. Create free Gemini API key at aistudio.google.com → `.env`. Both free, no card.

0.4 Write SQL migrations (in `backend/src/db/migrations/`) for: leads, conversations, requirements, packages, deals, payments, sites, events, audit_log. Include `city`, `region`, `language` columns on leads/deals/packages. `events` table: id, type, entity_id, payload jsonb, processed_at, created_at. Apply via Supabase SQL editor or CLI. Enable RLS, service-role-only policies for now.

0.5 Seed `packages` table: Starter (price_min 4000, price_max 7000), Growth (8000–15000), Premium (18000–30000), each with features jsonb per doc below:
- Starter: pages 1-3, blocks basic, whatsapp_chat true, revisions 1, delivery_days 3
- Growth: pages 4-6, forms true, maps true, gallery true, revisions 2, delivery_days 5
- Premium: pages 6+, animated_sections true, booking_form true, hosting_months 3, revisions 3, delivery_days 10

0.6 Build `src/llm/provider.py`: `get_llm()` returns LangChain chat model per `LLM_PROVIDER`. Gemini default (free tier). Include retry with exponential backoff + a rate-limit-aware wrapper (free tiers throttle). Unit test with a mocked provider.

0.7 FastAPI skeleton: health endpoint, Supabase client module, event-poller worker stub (polls `events` table every 5s, marks processed — single worker, per doc 09 seam).

## ACCEPTANCE TESTS
- `pytest` green
- `uvicorn` starts; `GET /health` returns 200 with DB connectivity confirmed
- `python -c "from src.llm.provider import get_llm; print(get_llm().invoke('say ok').content)"` returns text via Gemini free tier
- All 9 tables exist; packages table has 3 seeded rows
- `git log` shows small clean commits; `.env` NOT in git
