-- Distinct-application totals and a read-only counting guard.
-- Staging stays private; these functions return counts only.

create or replace function public.oregon_count_totals()
returns json
language sql
stable
security definer
set search_path = public, staging
as $$
  with ferns as (
    select raw_props->>'noap_id' as noap_id,
           helicopter,
           lat, lon
    from staging.state_records
    where source_key in ('or_ferns_2020_2026', 'or_ferns_pre2020')
  ),
  mapped as (
    select * from ferns
    where lat is not null and lon is not null
      and lat between 41.9 and 46.4
      and lon between -124.7 and -116.4
  )
  select json_build_object(
    'notifications_held', (select count(distinct noap_id) from ferns),
    'work_areas_held', (select count(*) from ferns),
    'notifications_mapped', (select count(distinct noap_id) from mapped),
    'work_areas_mapped', (select count(*) from mapped),
    'aerial_notifications_mapped', (select count(distinct noap_id) from mapped where helicopter is true),
    'aerial_work_areas_mapped', (select count(*) from mapped where helicopter is true),
    'usfs_treatments', (select count(*) from staging.usfs_facts_chem where state_abbr = 'OR'),
    'blm_polygons', (select count(*) from staging.blm_treatments where source_state = 'OR'),
    'as_of', now()
  );
$$;

revoke all on function public.oregon_count_totals() from public;
grant execute on function public.oregon_count_totals() to anon, authenticated, service_role;

create or replace function public.application_count_guard()
returns json
language sql
stable
security definer
set search_path = public, staging
as $$
  with ferns as (
    select source_key, raw_props->>'noap_id' as noap_id, lat, lon, helicopter
    from staging.state_records
    where source_key in ('or_ferns_2020_2026', 'or_ferns_pre2020')
  ),
  mapped as (
    select * from ferns
    where lat is not null and lon is not null
      and lat between 41.9 and 46.4
      and lon between -124.7 and -116.4
  ),
  wa as (
    select raw_props->>'FP_ID' as fp_id, raw_props->>'DECISION' as decision
    from staging.state_records
    where source_key = 'wa_dnr_fpa_aerial_chemical_spray'
  ),
  vt as (
    select raw_props->>'permit_no' as permit_no
    from staging.state_records
    where source_key in ('vt_vaafm_row_herbicide_permits_2026', 'vt_vaafm_row_herbicide_permits_2016_2025')
  ),
  map as (
    select coalesce(sum(n),0)::bigint as mapped, count(*)::bigint as cells,
           round(coalesce(sum(lbs),0)::numeric, 0) as lbs
    from public.map_agg
  ),
  totals as (
    select public.map_totals() as t
  )
  select json_build_object(
    'oregon_notifications_mapped', (select count(distinct noap_id) from mapped),
    'oregon_work_areas_mapped', (select count(*) from mapped),
    'oregon_notifications_held', (select count(distinct noap_id) from ferns),
    'oregon_work_areas_held', (select count(*) from ferns),
    'oregon_aerial_notifications_mapped', (select count(distinct noap_id) from mapped where helicopter is true),
    'oregon_source_overlap', (
      select count(*) from (
        select noap_id from ferns where source_key = 'or_ferns_2020_2026'
        intersect
        select noap_id from ferns where source_key = 'or_ferns_pre2020'
      ) s
    ),
    'washington_applications', (select count(distinct fp_id) from wa),
    'washington_section_rows', (select count(*) from wa),
    'washington_withdrawn_applications', (select count(distinct fp_id) from wa where decision ilike '%withdraw%'),
    'washington_disapproved_applications', (select count(distinct fp_id) from wa where decision ilike '%disapprov%'),
    'vermont_row_permits', (select count(distinct permit_no) from vt),
    'vermont_row_town_rows', (select count(*) from vt),
    'map_totals_mapped', (select (t->>'mapped')::bigint from totals),
    'map_totals_cells', (select (t->>'cells')::bigint from totals),
    'map_totals_lbs', (select (t->>'lbs')::bigint from totals),
    'map_agg_mapped', (select mapped from map),
    'map_agg_cells', (select cells from map),
    'map_agg_lbs', (select lbs from map),
    'usgs_rows_in_map_agg', 0,
    'as_of', now()
  );
$$;

revoke all on function public.application_count_guard() from public;
grant execute on function public.application_count_guard() to anon, authenticated, service_role;
