# CDPR PUR 2025: statewide (55 counties)

Source: CDPR Pesticide Use Report data for 2025, all counties, produced as a records-request extract
(#26-1234, received 2026-12-10). CDPR has not posted `pur2025.zip` to its public archive, and says 2026
is not public yet. The extract is one CSV (1.14 GB, 4,649,033 active-ingredient rows) in the
same 40-column layout as the earlier Northern Sierra extract (#26-637). It stays off-repo, renamed
`data/raw/cpra/dpr_pur_2025_26-1234.csv` (git-ignored). The request's ReadMe workbook is not committed.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers.

## What the normalizer produces
`normalize_pur2025.py` -> `data/raw/pur/applications_pur_2025.csv` (git-ignored) + `normalize_summary.json`.
Same row shape as `build/ingest_dpr_pur.py` / `build/ingest_pur_statewide.py`: `app_id = pur:2025:{USE_NO}`,
source `pur`, one row per application. Pounds are the sum of every active ingredient; the named
ingredient is the heaviest one. Adjuvant-only products keep a blank AI and amount, method from `AER_GND_IND`,
acres from `AREA_TREATED` where the unit is A, lat/lon = CDPR PLSS section centroid from
`lib.co_mtrs_centroid` (blank when COMTRS has no section). The earlier `normalize_summary.json`
counts were produced with the meridian approximation and were not regenerated.

| | Count |
|---|---|
| Active-ingredient rows read | 4,649,033 (all YEAR 2025) |
| Distinct applications (USE_NO) | 4,194,630 |
| Rows written (55 counties) | 4,005,457 |
| With a PLSS section (become map dots) | 3,269,729 |
| Pounds of active ingredient | 149,677,212 |

Largest counties: Monterey 616,996, Fresno 370,524, Tulare 341,041, Kern 232,690, San Joaquin 193,319, Santa Barbara 175,037. Per-county rows, sectioned rows, acres and pounds are in `normalize_summary.json`.

**Confidence:** reported use (CDPR). Locations are PLSS section centroids, about 1 square mile; rows
without a section (most non-agricultural and monthly-summary records) are county-level only.

## Skipped: counties that already hold 2025 from their own export
Loading both would double-count (different id systems). CDPR's numbers for them, as a cross-check:

| County | Already on map | CDPR 2025 rows | CDPR 2025 lb |
|---|---|---|---|
| Alameda | `pur-cac-alameda` (5,384 rows for 2025) | 31,432 | 254,628 |
| Plumas | `pur-cac-plumas` (481 events for 2025-2026 together) | 2,064 | 99,179 |
| Stanislaus | `pur-cac-stanislaus` (139,395 rows, 4,847,318 lb for 2025) | 155,677 | 5,584,558 |

CDPR carries more 2025 rows than each county source on the map (Alameda about 6x; Stanislaus +16,282 rows
and +737,240 lb; Plumas's county export is event-grain). Whether CDPR 2025 should replace or top up those
county sources is a decision for later; nothing is deduplicated or removed here.

## Overlap with county exports in the same batch
The Dec 2026 county CalAgPermits normalizers (`../placer`, `../el-dorado`, `../alpine`, `../amador`,
`../colusa`, `../san-bernardino`) match their use-report and monthly-summary lines against this extract and
report the counts in their own `normalize_summary.json`. For example, 4,853 of El Dorado's 4,916 county 2025
use-report lines are already in this file, so county 2025 lines should not be loaded on top of it.

## Steps when IO recovers (same connector path as ../pur2024-statewide)
1. `python normalize_pur2025.py`
2. `python ../pur2024-statewide/gen_sql_batches.py data/raw/pur/applications_pur_2025.csv <outdir> p25`
3. `../pur2024-statewide/staging.sql`, the generated batches, then a 2025 lake check and insert modeled on
   `../pur2024-statewide/water_and_insert.sql` (not written yet: the lake cells depend on the map at load time),
   `ON CONFLICT (app_id) DO NOTHING`, once per county.
4. Operator names for new GROWER_IDs (insert-only), as in `../pur2024-statewide/names_from_rosters_on_file.sql`.
5. Rebuild `map_agg` with `../pur2024-statewide/map_agg_next_onescan.sql` and swap; refresh `juris_agg`,
   `app_samples`; regenerate `data/operator_coverage.json`; bump `CELLS_KEY` in `index.html` (code change, separate PR).

## Pound rule
Live totals are being restated. This release was loaded under the earlier largest-ingredient (or main-ingredient) pound rule. The committed rows and summaries were not regenerated. A later rerun of the loader uses the all-ingredient sum; the named ingredient stays the heaviest one.
