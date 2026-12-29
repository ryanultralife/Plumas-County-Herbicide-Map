-- Extra reference records. Applied 2026-12-28 in the unexposed staging schema.
-- None of these are application records and none feed application totals.
-- Definitions only; no rows are committed.

create table if not exists staging.caltrans_work_orders (
  work_order_id text primary key,
  district text not null,
  work_order text not null,
  request_id text not null,
  first_date date,
  dates date[] not null default '{}',
  year integer,
  activity_code text not null,
  kind text not null check (kind in ('chemical_control', 'maintenance_or_yard', 'no_spray')),
  county text not null,
  route text,
  from_pm text,
  to_pm text,
  lat double precision not null,
  lon double precision not null,
  placement text not null,
  confidence text not null,
  product_named_in_comment boolean not null,
  quantity_in_comment boolean,
  no_spray_flag boolean,
  yard_flag boolean not null,
  date_note text,
  label text not null,
  loaded_on date default current_date
);

create table if not exists staging.road_location_detail (
  detail_id text primary key,
  request_id text not null,
  county text not null,
  operator text not null,
  operator_permit text,
  month text not null,
  date_kind text not null,
  start_date date,
  finish_date date,
  date_source text not null,
  form_id text,
  location_kind text not null,
  road_name text not null,
  road_number text,
  from_location text,
  to_location text,
  miles double precision,
  sides text,
  district text,
  area text,
  cal_fire_route boolean not null default false,
  pilot_project boolean not null default false,
  products_on_form text[],
  product_match text,
  parse_status text not null,
  extraction text not null,
  source_refs text not null,
  link_status text not null,
  operator_month_keys text[] not null default '{}',
  coverage text not null,
  label text not null,
  loaded_on date default current_date
);
create index if not exists road_location_detail_keys on staging.road_location_detail using gin (operator_month_keys);

create table if not exists staging.operator_month_links (
  operator_month_key text not null,
  app_id text not null,
  request_id text not null,
  county text not null,
  operator_id text not null,
  month text not null,
  product text,
  loaded_on date default current_date,
  primary key (operator_month_key, app_id)
);
create index if not exists operator_month_links_app on staging.operator_month_links (app_id);

create table if not exists staging.nc_pesticide_cases (
  record_id text primary key,
  grain text not null check (grain in ('county', 'county_year')),
  county text not null,
  bucket_type text not null check (bucket_type in ('county', 'multi_county', 'not_reported')),
  year integer,
  total_cases integer not null,
  investigations integer not null,
  citizen_inquiries integer not null,
  herbicide_cases integer not null,
  cases_with_civil_penalty integer,
  civil_penalty_usd numeric(12, 2),
  includes_reported_as text[],
  request_id text not null default 'nc-ncdacs-pesticide-records',
  label text not null,
  loaded_on date default current_date
);

create table if not exists staging.contract_costs (
  cost_id text primary key,
  request_id text not null,
  agency text not null,
  state text not null,
  document text not null,
  date_or_term text,
  vendor text,
  cost_item text not null,
  amount_usd numeric(14, 4) not null,
  basis text not null,
  basis_label text not null,
  unit text not null,
  scope text not null,
  source text not null,
  note text,
  label text not null,
  loaded_on date default current_date
);

create table if not exists staging.ipm_policies (
  policy_id text primary key,
  request_id text not null,
  agency text not null,
  title text not null,
  policy_date text,
  source_document text not null,
  sha256 text,
  alternatives text[],
  summary text not null,
  checked_on date not null,
  label text not null,
  loaded_on date default current_date
);

comment on table staging.caltrans_work_orders is 'Caltrans work-order activity, not applications.';
comment on table staging.road_location_detail is 'Road location detail for existing monthly rows, not additional applications.';
comment on table staging.operator_month_links is 'Operator-month keys to existing rights-of-way application rows.';
comment on table staging.nc_pesticide_cases is 'Closed NCDA&CS pesticide cases, not confirmed misuse and not applications.';
comment on table staging.contract_costs is 'Reference cost figures. Never sum across basis values.';
comment on table staging.ipm_policies is 'Summaries of released IPM and pesticide-reduction policies.';

alter table staging.caltrans_work_orders enable row level security;
alter table staging.road_location_detail enable row level security;
alter table staging.operator_month_links enable row level security;
alter table staging.nc_pesticide_cases enable row level security;
alter table staging.contract_costs enable row level security;
alter table staging.ipm_policies enable row level security;
revoke all on staging.caltrans_work_orders, staging.road_location_detail, staging.operator_month_links,
  staging.nc_pesticide_cases, staging.contract_costs, staging.ipm_policies from public, anon, authenticated;
