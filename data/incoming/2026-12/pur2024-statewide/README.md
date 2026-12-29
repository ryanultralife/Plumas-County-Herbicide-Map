# CDPR PUR 2024: statewide infill (48 counties)

Source: CDPR Pesticide Use Report archive, `pur2024.zip`
(https://files.cdpr.ca.gov/pub/outgoing/pur_archives/pur2024.zip, 285,219,705 bytes, posted 2026-11-09,
sha256 469c4ca19b09510f25bee99fbbb31ab5256a2e8bdd9696cdcfab38bf069b2abe). Unzip into `data/raw/pur/pur2024/`.

## What was loaded
3,881,280 application rows for the 48 counties that had no 2024 PUR rows on the map yet.
3,192,847 of them carry a PLSS section and become map dots; 149.2 million lb of active ingredient in total.

Skipped on purpose:
- Alpine, Butte, El Dorado, Lassen, Nevada, Placer, Plumas, Sierra, Tehama: 2024 already loaded
  (CPRA extract #26-637 and PR #36).
- Alameda: 2024 is already on the map from the county's own export (request #26-763,
  source `pur-cac-alameda`), so the CDPR copy (31,173 rows) is not added on top of it.

## Layout change in pur2024.zip
Earlier archives ship `udc{yy}_{county}.txt` at active-ingredient grain. The 2024 archive ships
`pur_data/PUR2024.txt` at product grain plus lookup tables. `normalize_pur2024.py` rebuilds the
same row the earlier loads produced (one row per use_no). The loader now sums every AI:
AI pounds = `lbs_prd_used * prodchem_pct / 100` for every `chem_code > 0` in PROD_CHEM, then add them;
the named ingredient is the heaviest one. The loaded rows still use the earlier largest-AI pounds.
adjuvant-only products (no chem_code > 0) get a blank AI and amount, as before.
Checked against the udc-format Stanislaus 2024 file: 142,229 of 142,229 pound values match and
the county total is identical (5,294,353 lb); about 1,000 rows name a different AI where two AIs tie.

Method comes from AER_GND_IND and acres from ACRE_TREATED where the unit is A, so no separate
method or acres backfill is needed. Blank source fields stay blank.

## Coordinates
The 2024 infill was loaded with `lib.comtrs_centroid`. Those mapped rows were not rewritten.
`normalize_pur2024.py` now uses `lib.plss_centroid` (CDPR CO_MTRS centroids; approximation only
as a flagged fallback). Re-running the normalizer would change coordinates; this code change
does not regenerate the staged CSV or touch the database.

## Steps (all through the Supabase SQL connector; no direct DB connection)
1. `python normalize_pur2024.py` -> `data/raw/pur/applications_pur_2024_infill.csv` + `normalize_summary.json`
2. `python gen_sql_batches.py data/raw/pur/applications_pur_2024_infill.csv <outdir> p24`
3. Run `staging.sql`, then the generated `p24_00_dict.sql`, `p24_01_sec_*.sql`, `p24_02_rows_*.sql`.
   Remove duplicate staged lines if a batch was re-run (dedupe on app_id).
4. `water_and_insert.sql`: lake handling (87 section centres fell in a lake map cell; 66 moved to
   the section's land, 21 sections are entirely water and stay put), then the insert once per county,
   `ON CONFLICT (app_id) DO NOTHING`.
5. `names_from_rosters_on_file.sql`: operator names for the new GROWER_IDs (insert-only).
6. Rebuild `map_agg` as `map_agg_next` with `map_agg_next_onescan.sql` (same output as
   `supabase/map_aggregate.sql`, one table pass so it fits the connector's ~10-minute statement cap;
   checked against the old view: on the 17,019 cells with no new rows, 17,014 match exactly and 5 differ
   by 0.1 acre of float rounding; top-5 lists differ only in the order of tied entries), swap it in the
   same way as `build/backfill_pur_method.py --refresh-map`, refresh `juris_agg` and `app_samples`, regenerate `data/operator_coverage.json`.
7. Drop `_ld_dict`, `_ld_sec`, `_ld_stage`, `_ld_fix`.

## Pound rule
Live totals are being restated. This release was loaded under the earlier largest-ingredient (or main-ingredient) pound rule. The committed rows and summaries were not regenerated. A later rerun of the loader uses the all-ingredient sum; the named ingredient stays the heaviest one.
