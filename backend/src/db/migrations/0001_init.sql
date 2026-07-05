-- 0001_init.sql — all core tables. Apply in Supabase SQL editor.

create table if not exists leads (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  category text,                            -- cafe | restaurant | resort
  phone text,
  instagram text,
  address text,
  has_website boolean not null default false,
  score int not null default 0,
  status text not null default 'new',       -- new | contacted | in_conversation | converted | dead
  source text not null default 'csv',
  city text not null default 'Kolhapur',
  region text,
  language text not null default 'mr',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists conversations (
  id uuid primary key default gen_random_uuid(),
  lead_id uuid references leads(id),
  state text not null default 'greeting',
  messages jsonb not null default '[]',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists requirements (
  id uuid primary key default gen_random_uuid(),
  conversation_id uuid references conversations(id),
  lead_id uuid references leads(id),
  data jsonb not null default '{}',
  budget_min numeric,
  budget_max numeric,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists packages (
  id uuid primary key default gen_random_uuid(),
  name text not null unique,
  price_min numeric not null,
  price_max numeric not null,
  features jsonb not null default '{}',
  active boolean not null default true,
  city text,                                -- null = available everywhere
  region text,
  language text,
  created_at timestamptz not null default now()
);

create table if not exists deals (
  id uuid primary key default gen_random_uuid(),
  lead_id uuid references leads(id),
  conversation_id uuid references conversations(id),
  package_id uuid references packages(id),
  price numeric not null,
  status text not null default 'proposed',  -- proposed | pending_approval | approved | rejected | paid | delivered
  approved_by text,
  city text not null default 'Kolhapur',
  region text,
  language text not null default 'mr',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists payments (
  id uuid primary key default gen_random_uuid(),
  deal_id uuid references deals(id),
  razorpay_order_id text unique,
  razorpay_payment_id text unique,
  amount numeric not null,
  currency text not null default 'INR',
  status text not null default 'created',   -- created | paid | failed | refunded
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists sites (
  id uuid primary key default gen_random_uuid(),
  deal_id uuid references deals(id),
  template text,                             -- cafe | restaurant | resort
  config jsonb not null default '{}',
  url text,
  status text not null default 'pending',    -- pending | building | deployed | failed
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists events (
  id uuid primary key default gen_random_uuid(),
  type text not null,
  entity_id uuid,
  payload jsonb not null default '{}',
  processed_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists audit_log (
  id bigint generated always as identity primary key,
  actor text not null,                       -- system | agent | operator:<name>
  action text not null,
  entity_type text,
  entity_id uuid,
  detail jsonb not null default '{}',
  created_at timestamptz not null default now()
);

create index if not exists idx_events_unprocessed on events (created_at) where processed_at is null;
create index if not exists idx_leads_city_status on leads (city, status);
create index if not exists idx_audit_entity on audit_log (entity_type, entity_id);

-- RLS on, zero policies = only the service role (which bypasses RLS) can touch anything.
alter table leads enable row level security;
alter table conversations enable row level security;
alter table requirements enable row level security;
alter table packages enable row level security;
alter table deals enable row level security;
alter table payments enable row level security;
alter table sites enable row level security;
alter table events enable row level security;
alter table audit_log enable row level security;
