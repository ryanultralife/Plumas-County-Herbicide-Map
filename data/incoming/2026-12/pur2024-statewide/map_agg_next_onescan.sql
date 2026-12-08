-- Same result as supabase/map_aggregate.sql (same columns, same rounding points), built as
-- map_agg_next from ONE pass over public.applications instead of five, so it finishes inside the
-- SQL connector's ~10-minute statement cap on this instance. "b" pre-aggregates at the finest grain
-- any block needs; every block then re-aggregates b exactly as map_aggregate.sql does from rows.
-- Swap afterwards exactly like build/backfill_pur_method.py --refresh-map.
-- n_approx (added with applications.loc_quality): rows with loc_quality like 'low-%', counted from b.
-- Requires data/incoming/2026-12/caltrans-d3/sql/20261208000000_applications_loc_quality.sql to have been applied first.
set work_mem='64MB';
drop materialized view if exists public.map_agg_next;
create materialized view public.map_agg_next as
with b as materialized (
  select round(lat::numeric,3) lat, round(lon::numeric,3) lon,
    coalesce(year::text,'')||'|'||coalesce(public.chem_class(active_ingredient, product),'unknown')||'|'||coalesce(land_type,'unknown') ck,
    coalesce(source,'?') source,
    coalesce(loc_quality,'') like 'low-%' ap,
    case lower(btrim(coalesce(method,'')))
      when '' then 'unknown' when 'a' then 'aerial' when 'aerial' then 'aerial' when 'aircraft' then 'aerial'
      when 'air' then 'aerial' when 'g' then 'ground' when 'ground' then 'ground' when 'f' then 'fumigation'
      when 'fumigation' then 'fumigation' when 'c' then 'chemigation' when 'chemigation' then 'chemigation'
      when 'o' then 'other' when 'other' then 'other' when 'chemical' then 'unknown' else 'other' end mk,
    case when active_ingredient is not null and active_ingredient<>''
          and active_ingredient not ilike '%FOIA%' and active_ingredient not ilike '%not public%'
         then active_ingredient end ai,
    case when owner is not null and owner<>'' then owner end owner,
    count(*) cnt,
    sum(case when unit='lbs' then coalesce(amount,0) else 0 end) lbs,
    sum(coalesce(acres,0)) acres,
    max(county) county, max(region) region
  from public.applications where lat is not null and lon is not null and year between 2020 and 2026
  group by 1,2,3,4,5,6,7,8
),
cells as (
  select lat, lon, ck, sum(cnt)::int cnt, round(sum(lbs)::numeric,1) lbs, round(sum(acres)::numeric,1) acres,
         max(county) county, max(region) region
  from b group by 1,2,3
),
agg as (
  select lat, lon, max(county) county, max(region) region, sum(cnt)::int n,
         round(sum(lbs)::numeric,1) lbs, round(sum(acres)::numeric,1) acres,
         jsonb_object_agg(ck, to_jsonb(array[cnt::numeric,lbs])) c
  from cells group by lat, lon
),
src_agg as (
  select lat, lon, jsonb_object_agg(source, arr) src from (
    select lat, lon, source, array[sum(cnt)::numeric, round(sum(lbs)::numeric,1)] arr from b group by 1,2,3
  ) s group by lat, lon
),
ai_ranked as (
  select lat, lon, ai, sum(cnt) c, row_number() over (partition by lat, lon order by sum(cnt) desc) rn
  from b where ai is not null group by 1,2,3
),
ai_top as (select lat, lon, jsonb_agg(jsonb_build_array(ai,c) order by c desc) filter (where rn<=5) ai from ai_ranked group by lat, lon),
own_ranked as (
  select lat, lon, owner, sum(cnt) c, row_number() over (partition by lat, lon order by sum(cnt) desc) rn
  from b where owner is not null group by 1,2,3
),
own_top as (select lat, lon, jsonb_agg(jsonb_build_array(owner,c) order by c desc) filter (where rn<=5) owners from own_ranked group by lat, lon),
apx as (select lat, lon, sum(cnt)::int n_approx from b where ap group by 1,2),
meth_agg as (
  select lat, lon, jsonb_object_agg(mk, arr) meth from (
    select lat, lon, mk, array[sum(cnt)::numeric, round(sum(lbs)::numeric,1)] arr from b group by 1,2,3
  ) m group by lat, lon
)
select a.lat, a.lon, a.county, a.region, a.n, a.lbs, a.acres, a.c,
       coalesce(t.ai,'[]'::jsonb) ai, coalesce(s.src,'{}'::jsonb) src,
       coalesce(o.owners,'[]'::jsonb) owners, coalesce(mm.meth,'{}'::jsonb) meth,
       coalesce(x.n_approx,0) n_approx
from agg a
  left join ai_top  t using (lat, lon)
  left join src_agg s using (lat, lon)
  left join own_top o using (lat, lon)
  left join meth_agg mm using (lat, lon)
  left join apx x using (lat, lon);
create unique index if not exists map_agg_next_ll on public.map_agg_next (lat, lon);
grant select on public.map_agg_next to anon;
