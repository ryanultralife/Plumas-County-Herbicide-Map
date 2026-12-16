-- PROPOSED, NOT APPLIED. Needs the owner's sign-off before it runs on production.
-- Not in supabase/migrations on purpose, so merging cannot apply it.
--
-- Why: the routine operator-name and coverage steps match applications.owner to a 7-character
-- county permit (upper(right(owner,7))). applications has no index that serves that, so the
-- documented path (build/enrich_operator_names.py) reads the whole heap. On 2026-12-13 the planner
-- costed that query as a parallel sequential scan of applications (about 20.3 million rows,
-- 5,231 MB heap + 4,340 MB of indexes on a database of 9,706 MB). The interim fix,
-- build/enrich_operator_names_scoped.py, uses ix_app_county instead; the 2026-12-15 roster load
-- read about 281,000 8 kB blocks across 21 counties (one county per statement).
--
-- 1) Expression index for permit matching. Lets a roster load look up its permits directly
--    instead of reading every row of each county. Build CONCURRENTLY (no write lock); it reads
--    the table once, so run it when the disk IO budget is full, outside a load.
create index concurrently if not exists ix_app_owner_perm7
  on public.applications (upper(right(owner, 7)))
  where owner is not null and length(owner) >= 7;

-- 2) Plain owner index. Serves the coverage join (operator_names.operator_id = applications.owner)
--    and "distinct owner" lookups without a heap scan. Optional: adds write cost to every load;
--    size it against the 4,340 MB of indexes already on applications before deciding.
-- create index concurrently if not exists ix_app_owner on public.applications (owner);

-- 3) Observability (dashboard or ALTER DATABASE; owner decision): per-query IO time, so
--    "has the IO budget recovered?" can be answered from pg_stat_statements, not guessed.
-- alter database postgres set track_io_timing = on;

-- Rollback:
-- drop index concurrently if exists public.ix_app_owner_perm7;
