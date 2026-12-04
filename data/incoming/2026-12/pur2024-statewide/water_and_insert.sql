-- 1) lake/land handling, the fix_water_coords phase B rule: a section centre whose 3-decimal map
--    cell falls in a lake moves to the farthest-inland point of the same section's land; fully
--    water sections stay at the centre.
set statement_timeout=0;
drop table if exists public._ld_fix;
create table public._ld_fix as
with cent as (
  select distinct s.lat, s.lon from public._ld_sec s
  where exists (select 1 from public._water w where ST_Contains(w.geom,
        ST_SetSRID(ST_MakePoint(round(s.lon::numeric,3)::float8, round(s.lat::numeric,3)::float8),4326)))
), box as (
  select lat, lon, ST_MakeEnvelope(lon-1.0/(138.34*cos(radians(lat))), lat-0.0072464,
                                   lon+1.0/(138.34*cos(radians(lat))), lat+0.0072464, 4326) env from cent
), land as (
  select b.lat, b.lon, ST_Difference(b.env, coalesce(
      (select ST_Union(w.geom) from public._water w where ST_Intersects(w.geom, b.env)),
      ST_GeomFromText('POLYGON EMPTY',4326))) g from box b
)
select lat old_lat, lon old_lon,
  case when ST_IsEmpty(g) then lat else round(ST_Y((ST_MaximumInscribedCircle(g)).center)::numeric,5)::float8 end new_lat,
  case when ST_IsEmpty(g) then lon else round(ST_X((ST_MaximumInscribedCircle(g)).center)::numeric,5)::float8 end new_lon,
  ST_IsEmpty(g) fully_water
from land;
update public._ld_sec s set lat=f.new_lat, lon=f.new_lon from public._ld_fix f
 where s.lat=f.old_lat and s.lon=f.old_lon and not f.fully_water;
-- 2) insert, run once per county id (replace __CR__): rebuild full rows from the dictionaries,
--    one row per app_id, never overwriting a row already in applications.
--    Alameda is skipped: its 2024 rows are already on the map from the county's own export.
insert into public.applications (app_id, source, region, date, year, lat, lon, county, land_type, owner,
  product, active_ingredient, amount, unit, method, activity, project, status, url, pulled, acres)
select distinct on (s.app_id) s.app_id, src.val, split_part(c.val,'|',2), s.date, s.year, sec.lat, sec.lon,
  split_part(c.val,'|',1), l.val, s.owner, p.val, a.val, s.amount, s.unit, m.val, s.activity, null, 'completed',
  u.val, d.val, s.acres
from public._ld_stage s
join public._ld_dict c on c.kind='c' and c.id=s.cr
left join public._ld_sec sec on sec.id=s.sec
left join public._ld_dict src on src.kind='s' and src.id=s.src
left join public._ld_dict p on p.kind='p' and p.id=s.prod
left join public._ld_dict a on a.kind='a' and a.id=s.ai
left join public._ld_dict m on m.kind='m' and m.id=s.meth
left join public._ld_dict l on l.kind='l' and l.id=s.land
left join public._ld_dict u on u.kind='u' and u.id=s.url
left join public._ld_dict d on d.kind='d' and d.id=s.pulled
where s.cr = __CR__ and split_part(c.val,'|',1) <> 'Alameda'
order by s.app_id
on conflict (app_id) do nothing;
