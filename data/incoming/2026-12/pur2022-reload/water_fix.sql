-- 1) Section-centre water fix for the staged rows (same rule as pur2024-statewide/water_and_insert.sql).
-- 1) lake/land handling, the fix_water_coords phase B rule: a section centre whose 3-decimal map
--    cell falls in a lake moves to the farthest-inland point of the same section's land; fully
--    water sections stay at the centre.
set statement_timeout=0;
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
