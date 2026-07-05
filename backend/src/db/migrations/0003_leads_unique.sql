-- 0003_leads_unique.sql — idempotent CSV import needs a conflict target.
-- nulls not distinct: two rows with the same name and no phone are duplicates.
create unique index if not exists uq_leads_name_phone on leads (name, phone) nulls not distinct;
