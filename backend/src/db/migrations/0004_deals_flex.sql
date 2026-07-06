-- 0004: store proposed flex on the deal so the approval dashboard can show it
alter table deals add column if not exists flex jsonb not null default '{}';
