# Stanislaus County PUR 2025 and 2026 to date (county open-data hub)

Source: Stanislaus County Agricultural Commissioner, Pesticide_Use_Reports feature service, layer 2
(https://services.arcgis.com/EeYBJFxLdUojipYa/arcgis/rest/services/Pesticide_Use_Reports/FeatureServer/2),
fetched 2026-12-04 without the permittee, site-location, applicator and submitter fields.
CDPR has not published 2025 or 2026; Stanislaus 2024 and earlier come from CDPR (source `pur`).

| year | hub rows | rejected (REJ) | drafts (DFT) | loaded | on map | lb AI |
|---|---|---|---|---|---|---|
| 2025 | 140,817 | 1,333 | 89 | 139,395 | 139,395 | 4,847,318 |
| 2026 (to Nov) | 124,910 | 1,655 | 271 | 122,984 | 122,984 | 4,150,861 |

Cross-check: the same hub's 2024 layer gives 4,526,925 lb on sectioned rows against CDPR's 4,522,041 lb
for Stanislaus 2024 (128,077 vs 127,247 rows), so the hub and CDPR agree closely.

Steps (same connector path as ../pur2024-statewide):
1. `python normalize_stanislaus.py` (field mapping in its docstring; writes normalize_summary.json)
2. `python ../pur2024-statewide/gen_sql_batches.py data/raw/county-pur/stan/applications_stanislaus_cac_2025_2026.csv <outdir> stan`
3. `../pur2024-statewide/staging.sql`, the generated batches, then `water_and_insert.sql` (5 lake-cell section centres moved onto land)
4. `names_from_rosters_on_file.sql`: 2,649 operator IDs named; 2,660 of 2,873 are named
5. Map rebuild with `../pur2024-statewide/map_agg_next_onescan.sql` + swap; refresh juris_agg, app_samples; regenerate operator_coverage.json

## Coordinates
The loaded 2025-2026 rows used `lib.comtrs_centroid`. Those map points were not rewritten.
`normalize_stanislaus.py` now calls `lib.plss_centroid` for Stanislaus (`50` + meridian/township/range/section).
A rerun would place new output on CDPR centroids; the committed summary and the loaded rows stay as they were.

## Pound rule
Live totals are being restated. This release was loaded under the earlier largest-ingredient (or main-ingredient) pound rule. The committed rows and summaries were not regenerated. A later rerun of the loader uses the all-ingredient sum; the named ingredient stays the heaviest one.
