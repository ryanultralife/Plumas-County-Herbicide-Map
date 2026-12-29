-- Private staging for the Merced and Redding extra records. None of these are
-- application records and none feed application totals. Definitions only.

alter table staging.planned_use drop constraint if exists planned_use_category_check;
alter table staging.planned_use add constraint planned_use_category_check
  check (category in ('timber', 'cfip_vmp', 'contract_scope', 'pca_recommendation'));

create table if not exists staging.city_work_orders (
  work_order_id text primary key,
  system text not null,
  program text not null,
  work_order text not null,
  task_code text not null,
  kind text not null,
  request_date date,
  start_date date,
  completion_date date not null,
  product_named text,
  reported_mix_gallons double precision,
  basis text not null,
  extraction text not null,
  request_id text not null,
  county text not null,
  agency text not null,
  area text not null,
  year integer not null,
  status text not null,
  label text not null,
  loaded_on date default current_date
);

create table if not exists staging.spray_log_detail (
  detail_id text primary key,
  request_id text not null,
  county text not null,
  operator text not null,
  operator_permit text,
  month text not null,
  date_kind text not null,
  start_date date,
  finish_date date,
  location_kind text not null,
  park text not null,
  area text,
  product text not null,
  amount double precision,
  unit text,
  parse_status text not null,
  extraction text not null,
  source_refs text not null,
  link_status text not null,
  operator_month_keys text[] not null default '{}',
  product_match text,
  monthly_app_ids text[] not null default '{}',
  coverage text not null,
  label text not null,
  loaded_on date default current_date
);

comment on table staging.city_work_orders is 'Completed city pesticide work orders, not applications. Locations are coarse.';
comment on table staging.spray_log_detail is 'Spray-log location detail for existing monthly rows, not additional applications.';

alter table staging.city_work_orders enable row level security;
alter table staging.spray_log_detail enable row level security;
revoke all on staging.city_work_orders, staging.spray_log_detail from public, anon, authenticated;
