-- Private staging for the expanded Nevada County release. Definitions only.
-- Neither table feeds application totals.

alter table staging.planned_use drop constraint if exists planned_use_category_check;
alter table staging.planned_use add constraint planned_use_category_check
  check (category in ('timber', 'cfip_vmp', 'contract_scope', 'pca_recommendation', 'notice_of_intent'));

create table if not exists staging.pending_applications (
  app_id text primary key,
  request_id text not null,
  batch text not null,
  action text not null check (action in ('insert', 'replace_product')),
  hold_reason text not null,
  source text,
  region text,
  date text,
  year integer,
  lat double precision,
  lon double precision,
  county text,
  land_type text,
  owner text,
  product text,
  active_ingredient text,
  amount double precision,
  unit text,
  method text,
  activity text,
  project text,
  status text,
  acres double precision,
  loc_quality text,
  reg_no text,
  product_qty double precision,
  product_unit text,
  plss text,
  source_status text,
  details jsonb not null default '{}'::jsonb,
  loaded_on date default current_date
);
comment on table staging.pending_applications is 'Application rows or corrections prepared for public.applications and held back. Not counted in any total.';
alter table staging.pending_applications enable row level security;
revoke all on staging.pending_applications from public, anon, authenticated;
