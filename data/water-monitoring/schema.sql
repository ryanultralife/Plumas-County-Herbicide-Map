-- Monitoring results, not applications.
-- Private staging table for water pesticide monitoring results.
-- These rows are not applications and must not be added to spray totals,
-- map_agg, map_totals, or public.applications.
--
-- staging.sierra_valley_gmd_water_quality stays the private Sierra Valley GMD store.
-- This table does not copy that table.
-- public._water and public._water_raw are waterbody geometry, not results.

create table if not exists staging.water_monitoring_results (
  result_key text primary key,
  dataset text not null,
  source_path text not null,
  source_line integer not null,
  agency text,
  state text,
  station_id text,
  station_name text,
  sample_id text,
  sample_date text,
  media text,
  sample_type text,
  record_class text,
  analyte text,
  analyte_group text,
  result_reported text,
  numeric_value numeric,
  qualifier text,
  detect_status text not null,
  detection_limit text,
  reporting_limit text,
  mdl text,
  unit text,
  method text,
  fraction text,
  latitude double precision,
  longitude double precision,
  qa_note text,
  loaded_on date not null default current_date,
  constraint water_monitoring_results_source_line unique (dataset, source_path, source_line),
  constraint water_monitoring_results_detect_status check (
    detect_status in (
      'detect',
      'non_detect',
      'estimated_detect',
      'reported_zero',
      'percent_reported',
      'not_reported'
    )
  )
);

comment on table staging.water_monitoring_results is
  'Monitoring results, not applications. Water pesticide monitoring results kept outside spray totals.';

comment on column staging.water_monitoring_results.result_reported is
  'Result text as reported by the source, including ND and blank non-detects.';
comment on column staging.water_monitoring_results.numeric_value is
  'Parsed number only when the source reported a number and the row is not a non-detect. Non-detects stay null, even if the source wrote 0.';
comment on column staging.water_monitoring_results.detect_status is
  'non_detect is distinct from reported_zero. reported_zero means the source wrote 0 and did not mark the row not detected.';
comment on column staging.water_monitoring_results.unit is
  'Unit as reported. Not converted.';

alter table staging.water_monitoring_results enable row level security;

revoke all on table staging.water_monitoring_results from public;
revoke all on table staging.water_monitoring_results from anon;
revoke all on table staging.water_monitoring_results from authenticated;
