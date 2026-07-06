-- 3.7 preview tracking + 3.8 revision counting
alter table sites add column if not exists lead_id uuid references leads(id);
alter table sites add column if not exists kind text not null default 'delivery'; -- delivery | preview
alter table sites add column if not exists expires_at timestamptz;                -- previews only
alter table deals add column if not exists revisions_used int not null default 0;
