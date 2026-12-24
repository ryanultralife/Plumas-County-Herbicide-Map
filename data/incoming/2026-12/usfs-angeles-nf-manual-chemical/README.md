# Angeles National Forest: Completed Manual Chemical Treatments (loaded 2026-12-24)

- **Source:** USDA Forest Service EDW FACTS Common Attributes, https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0
- **Filter:** `state_abbr = 'CA' AND admin_forest = '01'` (Angeles NF), methods containing "Chemical", completed (`fiscal_year_completed` not null).
- **Why these were missing:** the earlier FACTS loads (`scraper/sources/facts.py` and the 2026-12-04 refresh in `../usfs-facts-refresh/`) pulled only `method='Chemical'`. Before this load, `public.applications` had 1,358 Los Angeles County rows with source `facts` (1,338 completed, 20 planned), all method Chemical.
- `angeles-nf-manual-chemical-completed-not-in-public-facts.csv`: the 73 completed service rows that were not in `public.applications`, saved 2026-12-23. SHA256 `dc7e41ab65989b9aa6d3c28fecf81fc4dfd46b96dc19cee3f073d3d489b52068`.
- All 73 have method **Manual Chemical**: FY2007 1, FY2008 13, FY2010 9, FY2011 13, FY2013 1, FY2024 21, FY2025 13, FY2026 2. Activities: Tree Release and Weed 34; Disease Control 32; Invasives - Pesticide Application 5; Site Preparation for Planting - Chemical 2. 3,661.3 acres. 53 geolocated; 19 have no coordinates and 1 has a coordinate outside Southern California (45.193, -118.01), set to null.
- Planned rows with no completion year (including planned Manual Chemical and Aerial Chemical rows) are not included.
- `record_id` uses the `facts:<objectid>` form used by `public.applications`.
- Free-text remarks were not requested. No personal data.

## Load (2026-12-24)

`angeles-nf-manual-chemical-applications-rows.csv` holds the 73 rows in the `public.applications` column layout, built the same way as `scraper/sources/facts.py`. SHA256 `c42461a515ac9e66c3d55dda9b752591c21f95640b631311d564af68b32f93d3`.

- The 73 objectids were re-read from the FACTS service on 2026-12-24. Year, acres, activity, `facts_id` and coordinates match the saved CSV, except that the service still gives the out-of-state coordinate for `facts:6695470`, which stays null as in the saved CSV.
- Columns follow the existing FACTS rows: `app_id` = `facts:<objectid>`, `source` = `facts`, `region` = `southern-california`, `county` = `Los Angeles`, `owner` = `USDA Forest Service`, `amount` = acres accomplished, `unit` = `acres`, `status` = `completed`, `date` null, `product` and `active_ingredient` null (FACTS does not record them), `acres` and `loc_quality` null, `url` = `https://www.fs.usda.gov/`, `pulled` = 2026-12-24.
- `method` keeps the FACTS value **Manual Chemical**. In `map_agg.meth` this falls in the "other" bucket, while FACTS "Chemical" rows fall in "unknown" (shown as "Not reported").
- `land_type` = `scraper/lib.py` `classify(activity, nepa_project_name)` or `federal`: 41 federal, 32 forestry. `project` = `nepa_project_name` from the service.
- Pounds: FACTS records acres only. No pounds were estimated.

**Dedupe:** none of the 73 `app_id`s were in `public.applications`. A content check against the existing Los Angeles FACTS rows (same year with the same acres, or same year in the same map cell) found no match. The existing Los Angeles FACTS rows have no completed rows in FY2008 or FY2011 and none after FY2022.

**Inserted:** 73 rows, `on conflict (app_id) do nothing`, one statement. Los Angeles County FACTS rows went from 1,358 to 1,431. 36 of the new rows are in 2020-2026, and 20 of those have coordinates.

**Map rebuild:** the live `map_agg` reads from the table `public._map_next_stage`, so `refresh materialized view concurrently public.map_agg` alone did not pick up the new rows. The 11 map cells that hold the 20 placed 2020-2026 rows were computed from `public.applications` with the same expressions as `supabase/map_aggregate.sql` and added to `_map_next_stage` (none of the 11 existed before); `map_agg` was then refreshed concurrently. The same expressions recomputed 6 nearby existing cells identically to the live cells, apart from the order of tied entries. `juris_agg` and `app_samples` were refreshed afterwards; the Los Angeles "USDA Forest Service" count in `juris_agg` went from 587 to 607, and `app_samples` did not change.

| | before | after |
|---|---|---|
| `map_totals` mapped applications | 20,011,269 | 20,011,289 (+20) |
| `map_totals` cells | 43,665 | 43,676 (+11) |
| `map_totals` lb | 951,953,986 | 951,953,986 (0) |
| Los Angeles County mapped rows in `map_agg` | 57,934 | 57,954 (+20) |
| Los Angeles County cells in `map_agg` | 831 | 842 (+11) |

`CELLS_KEY` in `index.html` was bumped from `v23-caltrans-d12` to `v24-angeles-nf-facts`. County summary, operator coverage and the ingest log were updated.
