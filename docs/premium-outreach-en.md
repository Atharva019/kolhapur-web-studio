# Premium outreach messages (English) — Atharva Kadam, Kolhapur Web Studio

Pricing below comes from the `packages` table (Premium: ₹18,000–30,000). Do not quote
outside that range — the agent's `propose_deal` will reject it anyway.

Send order: First touch → (reply?) → Pricing message → Day-3 nudge → Day-7 close.
Log every send: `.venv/bin/python ops/mark-contacted.py --lead-id <id>`

---

## 1. First touch (personalized per client)

### Patlacha Wada
> Hello! I'm Atharva Kadam from Kolhapur Web Studio. Patlacha Wada is one of the few places serving truly authentic Kolhapuri food, and I felt your online presence should carry that same heritage — so I designed a website for you, inspired by the wada itself: dark teak, brass, a royal invitation feel. It's already live here: https://previews-patlacha-wada.pages.dev — open it on your phone. If you like it, I'd love to walk you through it in person.
>
> Reply STOP if you'd prefer not to hear from me.

### Palash Fine Dine & Spirit
> Hello! I'm Atharva Kadam from Kolhapur Web Studio. I designed a website concept for Palash — the colours come from the palash tree itself: flame orange over a midnight lounge, matching your fine-dine and spirits ambience. It's live here: https://previews-palash-fine-dine-spirit.pages.dev — have a look on your phone. A site like this can also take table reservations and banquet enquiries directly on WhatsApp. Happy to come by and show you in person.
>
> Reply STOP if you'd prefer not to hear from me.

### Amai Experience
> Hello! I'm Atharva Kadam from Kolhapur Web Studio. I follow @amai_experience — your bakes deserve more than just Instagram, so I designed a website for Amai in a warm patisserie style: butter cream, chocolate, copper. It's already live: https://previews-amai-experience.pages.dev. With your following, a website turns viewers into orders — menu, pre-orders, directions, all in one link in your bio. Would love to hear what you think!
>
> Reply STOP if you'd prefer not to hear from me.

### Kathaa Art Studio & Book Café
> Hello! I'm Atharva Kadam from Kolhapur Web Studio. Kathaa means story — so I designed your website like a manuscript: ink on aged paper, with a sienna brushstroke for the art studio. It's live here: https://previews-kathaa-art-studio-book-cafe.pages.dev. It can also list your workshops and events so people book seats directly on WhatsApp. If you like the direction, I'd love to show you the full version over a coffee at Kathaa.
>
> Reply STOP if you'd prefer not to hear from me.

---

## 2. Pricing message (send when they show interest)

> Great to hear from you! What you saw is a preview — the full website includes 6+ pages, your real menu and photos, a WhatsApp booking/enquiry form, animated sections like the preview, and your own domain. I design each site around your brand — nothing is a ready-made template, and any customization you want is part of the process. Premium websites are ₹18,000–₹30,000 depending on what you need, delivered in about 10 days, with 3 rounds of changes and 3 months of hosting included. Shall I note down your requirements — takes 10 minutes on WhatsApp?
>
> — Atharva Kadam, Kolhapur Web Studio

If they say it's too costly: do NOT invent a discount. Growth tier (₹8,000–15,000) exists —
offer it as "a simpler version of the same design" and let the agent propose the deal.

---

## 2b. What to quote per client (all inside Premium ₹18,000–30,000)

| Client | Open at | Floor | Why |
|--------|---------|-------|-----|
| Palash Fine Dine & Spirit | ₹30,000 | ₹25,000 | Biggest of the four: spirits + banquet hall; one banquet booking pays for the site |
| Patlacha Wada | ₹25,000 | ₹20,000 | Heritage brand worth protecting — "website as premium as your thali" |
| Amai Experience | ₹20,000 | ₹18,000 | Smaller operation; value story = converting IG followers into orders |
| Kathaa Art Studio & Book Café | ₹20,000 | ₹18,000 | Most price-sensitive; workshop/event bookings justify premium |

Rules:
- Never open with the range — quote ONE number with the scope attached (pages, booking
  form, animations, domain, revisions, hosting, ~10 days).
- Concede scope before price: "at ₹22,000 I can do 5 pages and 2 revision rounds" —
  never a bare discount.
- ₹18,000 is the hard Premium floor. Below that switch tiers: "simpler version of the
  same design, 4–6 pages, no animations — ₹12,000–15,000" (Growth).
- 50% advance to start, 50% on delivery (two payment links).
- To close a stubborn client, hold price and add value instead: one extra revision
  round or 6 months hosting.

⚠️ BEFORE the first real payment: Razorpay is in TEST MODE. Run the test→live
checklist in OPERATOR.md (KYC + live keys, domain, legal pages, LLM_PROVIDER=claude,
then RUN_ADVERSARIAL=1 preflight → GO). Never send a live payment link before that.

---

## 3. Day-3 follow-up (no reply)

> Hello, Atharva here from Kolhapur Web Studio. Did you get a chance to open the website I designed for {Business Name}? {preview link} — it takes 30 seconds on your phone. If anything feels off — colours, wording, layout — tell me and I'll change it before we go further. No charge for the preview.

## 4. Day-7 follow-up (last message)

> Hello, Atharva from Kolhapur Web Studio — last message from my side, I promise. The preview I built for {Business Name} stays live for a few more weeks: {preview link}. If a website is not a priority right now, no problem at all — just save my number, and whenever you're ready I'll finish it in about 10 days. Wishing you a full house this season!

After day-7 silence: leave them alone (per OPERATOR.md). If they say STOP/नको:
`.venv/bin/python ops/opt-out.py --phone "+91 XXXXX XXXXX"` — immediately.
