# Phase 4 — Outreach Kit + Pilot Readiness

Goal: everything operator needs to start real outreach. Still ₹0: WhatsApp Business app manual, IG manual, no email.

## Tasks

4.1 Outreach message generator (`ops/draft-outreach.py --lead-id X`): produces 3 first-touch variants (mr/hi/en) personalized from lead data (rating, review quote if in notes, area) + preview link. Rules: identifies sender, includes opt-out line ("Reply STOP / नको असल्यास STOP"), ≤4 sentences, no spammy caps. Also drafts day-3 and day-7 follow-ups.

4.2 Suppression list: `leads.status=OPTED_OUT` terminal; import script + agent + draft script all respect it; `ops/opt-out.py --phone X` for instant manual marking.

4.3 Operator playbook (`OPERATOR.md`) — write for a human, plain language:
- Daily loop: pick top-5 scored leads → generate previews → draft messages → send via WhatsApp Business app (personal, ≤15/day) → log sent (`ops/mark-contacted.py`)
- On reply: paste reply into ops/chat relay (`ops/relay.py --lead-id X` — feeds agent, prints agent response to copy back). This keeps human-in-loop per zero-cost constraint
- Red flags → stop: block rate >3%, angry replies, any legal-sounding threat
- When first client pays (test→live checklist): Razorpay KYC + live keys, buy domain, swap LLM_PROVIDER=claude, landing page with 4 legal pages (templates in project docs 07)

4.4 Metrics: `ops/funnel.py` prints contacted / replied / conversing / proposed / approved / paid counts + rates from DB. Runs weekly per playbook.

4.5 Regression harness: every real conversation where agent misbehaved → operator saves transcript to `tests/regressions/` → `pytest` replays them. Instruction in playbook.

4.6 Pilot readiness checklist generator: `ops/preflight.py` asserts — suppression working, adversarial tests green, dry-run green, previews live, playbook exists → prints GO / NO-GO with reasons.

## ACCEPTANCE TESTS
- Draft script output for 3 real leads reads natural in Marathi (human [HUMAN] reviews and confirms)
- Opt-out honored across import, drafts, agent (test each)
- ops/preflight.py returns GO
- funnel.py returns correct counts against seeded test data
