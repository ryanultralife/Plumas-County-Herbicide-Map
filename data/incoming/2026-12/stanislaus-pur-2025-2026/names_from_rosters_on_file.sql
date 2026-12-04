-- Operator names for GROWER_IDs that first appear in the Stanislaus 2025-2026 county rows, from county permit rosters
-- already on file. build/enrich_operator_names.py joins upper(right(owner,7)) to the roster
-- permit number; the rosters themselves are not re-fetched here, so this reuses the names those
-- runs already attached to the same permit in the same county (first two digits of the ID).
-- Insert-only: no existing name is changed. A permit whose existing names disagree is skipped.
with known as (
  select left(operator_id,2) cc, upper(right(operator_id,7)) perm,
         min(name) name, min(source) source, min(county) county, max(agent) agent,
         count(distinct name) nn
  from public.operator_names
  where length(operator_id) >= 7
  group by 1,2
), fresh as (
  select distinct owner from public.applications a
  where source='pur-cac-stanislaus' and owner is not null and length(owner) >= 7
    and not exists (select 1 from public.operator_names o where o.operator_id = a.owner)
)
insert into public.operator_names (operator_id, name, entity_type, source, county, updated, agent)
select f.owner, k.name, null, k.source, k.county, current_date::text, k.agent
from fresh f join known k on k.cc = left(f.owner,2) and k.perm = upper(right(f.owner,7)) and k.nn = 1
on conflict (operator_id) do nothing;
