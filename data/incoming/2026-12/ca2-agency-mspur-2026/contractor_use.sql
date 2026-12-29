-- Private contractor use details. Applied 2026-12-28 in the unexposed staging schema.
-- Definition only; no rows are committed. Do not store addresses here.
create table if not exists staging.contractor_use (
  record_id text primary key,
  request_id text,
  batch text,
  contractor_name text not null,
  license_number text,
  license_type text,
  permit_number text,
  county text,
  report_month date,
  product text,
  reg_no text,
  product_amount double precision,
  product_unit text,
  reported_applications integer,
  site_or_activity text,
  source_file text,
  source_line integer,
  source_document text,
  app_id text,
  match_basis text,
  loaded_on date default current_date
);
create index if not exists contractor_use_app_id on staging.contractor_use (app_id);
create index if not exists contractor_use_month on staging.contractor_use (county, report_month);
alter table staging.contractor_use enable row level security;
revoke all on staging.contractor_use from public, anon, authenticated;
