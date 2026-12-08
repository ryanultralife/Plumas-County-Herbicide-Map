-- NOT YET APPLIED. Swap in the rebuilt map_agg that carries n_approx.
-- Run only AFTER (1) 20261208000000_applications_loc_quality.sql, (2) the Caltrans D3 load with its loc_quality
-- step, and (3) map_agg_next has been built from data/incoming/2026-12/pur2024-statewide/map_agg_next_onescan.sql
-- (same result as supabase/map_aggregate.sql, plus the n_approx column). Same swap as build/backfill_pur_method.py --refresh-map.
-- The guard aborts the transaction if map_agg_next is missing or lacks n_approx, so the live map_agg is never dropped by mistake.
set statement_timeout = 0;
begin;
do $$
begin
  if not exists (select 1 from pg_attribute
                  where attrelid = 'public.map_agg_next'::regclass and attname = 'n_approx' and not attisdropped) then
    raise exception 'map_agg_next has no n_approx column; build it from map_agg_next_onescan.sql first';
  end if;
end $$;
drop materialized view public.map_agg;
alter materialized view public.map_agg_next rename to map_agg;
alter index public.map_agg_next_ll rename to map_agg_ll;
grant select on public.map_agg to anon;
commit;
-- rpc/map_totals only sums n and lbs, so it keeps working unchanged (sql function bodies are not bound to the old view object).
