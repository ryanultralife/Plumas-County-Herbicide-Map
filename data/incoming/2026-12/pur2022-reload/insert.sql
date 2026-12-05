set work_mem='64MB';
-- 2) insert, run once per county id (replace __CR__): rebuild full rows from the dictionaries,
--    one row per app_id, never overwriting a row already in applications.
--    No county is skipped here.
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
where s.cr = __CR__   -- one county id at a time
order by s.app_id
on conflict (app_id) do nothing;

