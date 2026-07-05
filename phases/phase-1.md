# Phase 1 — Leads + Component Library + Templates

Goal: scored leads in DB from CSV, curated component library, 3 templates, preview generator working locally.

## Tasks

1.1 `ops/import-leads.py`: reads `leads.csv` (columns: name, category, phone, address, area, rating, review_count, has_website, ig_handle, notes) → validates → inserts into leads with `source='manual_csv'`, `city` from env. Idempotent on (name, phone).

1.2 Scoring function per this table (unit-tested): no website +40 (gate: skip if has_website), phone +15, reviews 10–200 +15, rating>=4.0 +10, category resort/lodging +10, ig_handle +5, notes mention photos +5. Store score; status='COLD'.

1.3 [HUMAN] Print instructions: manually collect 25–50 real leads from Google Maps (search "cafe/restaurant/resort + Kolhapur", check each has NO website link), fill `leads.csv`, run import script. Explain the no-website check precisely (Maps listing shows no Website button).

1.4 Component library in `sites/library/`: install shadcn/ui base. Add from free block sources (shadcn.io registry, HyperUI, Preline free) copied into the repo: 3+ hero variants, 2+ menu/services sections, 2+ gallery, 2+ testimonials, 2+ contact/footer, 1 booking-form section (premium-tagged). Each block = self-contained tsx + registered in `library/index.ts` with metadata: {id, type, tier_min, tags}.

1.5 Theme system: `themes.ts` with 5+ palette+font pairs mapped to business vibes (cafe-warm, resort-luxe, restaurant-classic, modern-minimal, vibrant). Template picks theme by category + a hash of business name (so two same-category clients differ — flaw F16).

1.6 Three templates in `sites/templates/{cafe,restaurant,resort}/`: Next.js static-export projects assembling library blocks with placeholder slots: {business_name, tagline, about, menu_items[], gallery_images[], review_quotes[], phone, address, map_embed, whatsapp_link}.

1.7 Preview generator `ops/generate-preview.py`: takes lead_id → picks template by category, theme by rule 1.5 → fills slots from lead data + generic copy via LLM (short: tagline + about only, keep free-tier tokens low) → builds static site → outputs to `sites/output/{slug}/` → serves locally via `python -m http.server` for review. Adds small "Preview by [Brand]" watermark ribbon.

## ACCEPTANCE TESTS
- Import script run twice → no duplicate leads
- Scoring unit tests green; leads table shows scores, ordered queue query works
- `ops/generate-preview.py --lead-id X` produces a static site locally in <10 min that renders correctly on 375px mobile viewport
- Two same-category leads produce visibly different themes
- Library index lists ≥12 registered blocks with correct tier tags
