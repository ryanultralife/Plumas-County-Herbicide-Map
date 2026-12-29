# CDPR PUR 2022 reload + Inyo/Mono 2020-2021, loaded 2026-12-04

Source: CDPR statewide PUR archives pur2022.zip, pur2020.zip and pur2021.zip (udc-format
files plus product.txt and chemical.txt). Normalized with `normalize_pur_udc.py` (same row
shape and one-row-per-application rule as build/ingest_pur_statewide.py; adds product and
active-ingredient names from the lookups and reads the MM/DD/YYYY dates these archives use).
Staged and inserted through the SQL connector with
`pur2024-statewide/gen_sql_batches.py`, `water_fix.sql` and `insert.sql`,
`on conflict (app_id) do nothing`, so rows already in the table were not changed.

## 2022

public.applications had 3,685,769 PUR 2022 rows; CDPR's file has 3,885,519. All 16 counties
below were staged in full (810,234 rows); only app_ids not already present were inserted.
Colusa and Glenn already matched CDPR and were not touched.

| County | CDPR 2022 | In table before | Added | Added with a map location |
|---|---|---|---|---|
| Tulare | 304,935 | 261,702 | 43,233 | 41,586 |
| Yolo | 51,583 | 11,334 | 40,249 | 31,378 |
| Ventura | 132,321 | 94,963 | 37,358 | 32,495 |
| Sonoma | 74,692 | 42,751 | 31,941 | 26,969 |
| San Diego | 139,247 | 109,880 | 29,367 | 18,911 |
| Mendocino | 11,709 | 7,481 | 4,228 | 3,359 |
| Yuba | 20,765 | 16,747 | 4,018 | 3,138 |
| Tuolumne | 3,371 | 0 | 3,371 | 616 |
| El Dorado | 14,315 | 12,342 | 1,973 | 639 |
| Mariposa | 1,569 | 0 | 1,569 | 190 |
| Inyo | 865 | 0 | 865 | 15 |
| Trinity | 764 | 0 | 764 | 445 |
| Mono | 468 | 0 | 468 | 69 |
| Tehama | 28,568 | 28,222 | 346 | 47 |
| Placer | 20,722 | 20,722 | 0 | - |
| Nevada | 4,340 | 4,340 | 0 | - |
| **Total** | | | **199,750** | **159,857** |

PUR 2022 in the table is now 3,885,519, the same as CDPR's file. Many small-county records
have no PLSS section, so they count in the totals but do not become map dots.

## Inyo and Mono 2020-2021

| County | 2020 | 2021 | with a map location |
|---|---|---|---|
| Inyo | 880 | 878 | 97 / 55 |
| Mono | 681 | 634 | 196 / 133 |

3,073 rows, none previously in the table. Alpine, Mariposa, Trinity and Tuolumne 2020-2021
already matched the archives.

## Placer and Nevada 2022 fix

The 25,062 Placer (20,722) and Nevada (4,340) 2022 rows loaded earlier had no date, product or
active ingredient, because that load did not read these archives' date format or lookups.
`fix_placer_nevada_2022.sql` fills only NULL fields from the same CDPR records: every row now has
a date and product; active ingredient, owner and method are filled where CDPR has them. Amounts
and coordinates were not changed.

## Coordinates
This release was loaded with `lib.comtrs_centroid`, the meridian approximation. The committed
load is unchanged. `normalize_pur_udc.py` now calls `lib.plss_centroid` (CDPR CO_MTRS table,
approximation only as a flagged fallback) so a later rerun places new files on true centroids.
The already-loaded rows were not rewritten.

## Pound rule
Live totals are being restated. This release was loaded under the earlier largest-ingredient (or main-ingredient) pound rule. The committed rows and summaries were not regenerated. A later rerun of the loader uses the all-ingredient sum; the named ingredient stays the heaviest one.
