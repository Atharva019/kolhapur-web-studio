-- 0002_seed_packages.sql — seed the 3 package tiers. Idempotent.

insert into packages (name, price_min, price_max, features, city, language) values
  ('Starter', 4000, 7000,
   '{"pages": "1-3", "blocks": "basic", "whatsapp_chat": true, "revisions": 1, "delivery_days": 3}',
   'Kolhapur', 'mr'),
  ('Growth', 8000, 15000,
   '{"pages": "4-6", "forms": true, "maps": true, "gallery": true, "revisions": 2, "delivery_days": 5}',
   'Kolhapur', 'mr'),
  ('Premium', 18000, 30000,
   '{"pages": "6+", "animated_sections": true, "booking_form": true, "hosting_months": 3, "revisions": 3, "delivery_days": 10}',
   'Kolhapur', 'mr')
on conflict (name) do nothing;
