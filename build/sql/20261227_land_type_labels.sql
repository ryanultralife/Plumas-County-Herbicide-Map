-- PROPOSED, NOT APPLIED. Corrects public.applications.land_type labels. Needs the owner's OK.
-- No row is added or removed and no amount, date or place changes.
--
-- Why: scraper/lib.py looked for the letters "RANGE", so ORANGE groves (state site code 2006) and
-- "RANGER DISTRICT" projects were labelled rangeland. State files for 2020-2022 were loaded without
-- site names, so their forest, pasture, landscape, structural and rights-of-way rows were labelled farm.
--
-- Expected rows (counted 2026-12-27):
--   A1 orange groves 2023-2025            388,743  rangeland -> ag
--   A2 Alameda County wine grapes              39  rangeland -> ag
--   A3 Forest Service ranger districts         38  rangeland -> federal
--   B1 forest 2020-2022                    30,956  ag -> forestry
--   B2 pasture and range 2020-2022          7,047  ag -> rangeland
--   B3 structural, landscape, rights of way,
--      regulatory 2020-2022             1,989,245  ag -> other
-- Left alone: codes 22013, 30003 and 30005 (about 580 rows), whose names were not confirmed.
--
-- Run each step on its own and check its row count before the next. Batch B3 by year.
set statement_timeout = 0;

create table if not exists staging.land_type_before_20261227 as
select app_id, land_type from public.applications
where (source='pur' and activity='2006' and land_type='rangeland')
   or (source='pur-cac-alameda' and activity='GRAPE, WINE' and land_type='rangeland')
   or (source='facts' and land_type='rangeland' and project ilike '%RANGER %')
   or (source='pur' and year between 2020 and 2022 and land_type='ag'
       and activity in ('10','30','40','100','30000','28035','28045'));
alter table staging.land_type_before_20261227 enable row level security;

-- A
update public.applications set land_type='ag'
 where source='pur' and activity='2006' and land_type='rangeland';
update public.applications set land_type='ag'
 where source='pur-cac-alameda' and activity='GRAPE, WINE' and land_type='rangeland';
update public.applications set land_type='federal'
 where source='facts' and land_type='rangeland' and project ilike '%RANGER %';

-- B
update public.applications set land_type='forestry'
 where source='pur' and year between 2020 and 2022 and activity='30000' and land_type='ag';
update public.applications set land_type='rangeland'
 where source='pur' and year between 2020 and 2022 and activity in ('28035','28045') and land_type='ag';
update public.applications set land_type='other'
 where source='pur' and year between 2020 and 2022 and activity in ('10','30','40','100') and land_type='ag';

-- Then rebuild the map view; the public map stays up meanwhile (about 9 minutes):
refresh materialized view concurrently public.map_agg;

-- Check: cells and total must not change (43,742 cells, 20,019,312 applications).
-- select count(*), sum(n) from public.map_agg;
-- Expected "By land / site type", mapped rows: ag 19,840,177; forestry 74,518; other 44,955;
-- rangeland 12,275; roadside 27,232; unknown 16,833; federal 3,200.

-- Undo: update public.applications a set land_type=b.land_type
--         from staging.land_type_before_20261227 b where a.app_id=b.app_id;
