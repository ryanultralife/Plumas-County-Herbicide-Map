-- Planned herbicide use. Applied 2026-12-28 in the unexposed staging schema.
-- Plans and contract scope only, never confirmed applications. Not part of
-- public.applications or any application total. Definition only; no rows are committed.
create table if not exists staging.planned_use (
  record_id text primary key,
  category text not null check (category in ('timber', 'cfip_vmp', 'contract_scope')),
  plan_id text,
  notice_id text,
  notice_group_id text,
  notice_role text,
  request_id text not null,
  notification_year integer,
  notice_date date,
  county text,
  operator text,
  plan_kind text,
  doc_id text,
  source_ref text,
  name text,
  lat double precision,
  lon double precision,
  location_method text not null,
  plan_acres double precision,
  plan_acres_basis text,
  planned_chemicals text[],
  chemicals_basis text,
  details jsonb not null default '{}'::jsonb,
  application_status text not null default 'planned_use_not_confirmed_application'
    check (application_status = 'planned_use_not_confirmed_application'),
  loaded_on date default current_date
);
comment on table staging.planned_use is 'Planned use, not confirmed application. Outside applications and all totals. plan_acres bases differ; do not sum across bases.';
comment on column staging.planned_use.source_ref is 'Agency identifier kept for reconciliation where the public layer withholds it.';
create index if not exists planned_use_plan_id on staging.planned_use (plan_id);
alter table staging.planned_use enable row level security;
revoke all on staging.planned_use from public, anon, authenticated;
