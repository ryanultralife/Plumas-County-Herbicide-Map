# Sacramento County Department of Transportation: monthly summary reports (MSPURS), 2021-2026

Six CalAgPermits MSPURS exports (sheet MonthySummaryResults, one workbook per year) released 2026-12-15 on Sacramento County records request #26-8901. The portal timeline attributes the release to the Department of Agriculture/Weights & Measures, which says its portion is complete; the request itself is still open, so the Department of Transportation may release more (for example application records with locations). Source checksums (sha256) as received:

| Source | sha256 |
|---|---|
| 2021 MSPURS MonthySummaryResults - SAC CO DOT.xlsx | 98f9962ce8075cc5898a116e2274f609c526014571a2b5354f342759dd22c16f |
| 2022 MSPURS MonthySummaryResults - SAC CO DOT.xlsx | 20b7f7198b30f548f0187e587738e5d87437443218abb2fad3292b5bc2ec9e2a |
| 2023 MSPURS MonthySummaryResults - SAC CO DOT.xlsx | 2dc2adf866034e8867f42e951dd08abb9a42603ee0f38578aa4c5dd2914b7efa |
| 2024 MSPURS MonthySummaryResults - SAC CO DOT.xlsx | 8128d26f16b2dab562f890385a084dd7a0ddc675eac8aca124419102e05b80a2 |
| 2025 MSPURS MonthySummaryResults - SAC CO DOT.xlsx | 926fe2eb8794a3a09ff5659bdd2f9c8c44e49082229ea845c128f8cef0c84228 |
| 2026 MSPURS MonthySummaryResults - SAC CO DOT.xlsx | 737afc4b3c3ebccafe171b642011928cf87b7f70f58c79443f1ae3c262b91061 |

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Accepted (ACC/DPR) use lines | Not accepted (draft, incomplete or submitted zero-use) |
|---|---|---|---|---|
| sacramento-dot-monthly-summary-2021.csv | 76 | 76 | 57 | 19 (INC/DFT 11, OK/SUB 8) |
| sacramento-dot-monthly-summary-2022.csv | 76 | 76 | 63 | 13 (INC/DFT 4, OK/DFT 1, OK/SUB 8) |
| sacramento-dot-monthly-summary-2023.csv | 62 | 62 | 49 | 13 (INC/DFT 2, OK/SUB 11) |
| sacramento-dot-monthly-summary-2024.csv | 107 | 107 | 94 | 13 (INC/DFT 1, OK/DFT 1, OK/SUB 11) |
| sacramento-dot-monthly-summary-2025.csv | 69 | 69 | 67 | 2 (OK/SUB 2) |
| sacramento-dot-monthly-summary-2026.csv | 61 | 61 | 61 | 0 |
| **Total** | **451** | **451** | **391** | **60** |

The per-year files keep every delivered row, with the report status columns, as the county Ag monthly-summary files do. sacramento-dot-monthly-summary-2021-2026-accepted.csv is a derived file with the 391 accepted rows only (all are use lines; every zero-use report in the delivery is a non-accepted OK/SUB or draft row). It adds source_year_file, report_status and zero_use.

Operator roster for build/enrich_operator_names.py (one row per permit number, permittee name on the latest report month, agent column blank): data/incoming/2026-12/sacramento-dot-2021-2026.csv, 3 permits, all issued by Sacramento County (prefix 34). The shared helper keeps the first name it sees; the names were rewritten to the latest month's form afterwards.

## What the files are

Monthly summary reports of non-production use: product, EPA registration number, product quantity and unit, number of applications, and commodity (rights-of-way, or water area for the water resources permit) per permit and month. The county reports product quantity, not pounds of active ingredient. **There is no site, road, section or coordinate**, so these lines cannot become map dots. Report months run 2021-01 to 2026-11. **Confidence: reported monthly use, county-level only, no location.**

| Permit | Permittee (as delivered) | Accepted use lines |
|---|---|---|
| 3400072 | SAC COUNTY TRANSPORTATION / SACRAMENTO COUNTY TRANSPORTATION | 345 |
| 3401601 | SAC COUNTY TRANSPORTATION, BRIDGES / SACRAMENTO COUNTY DEPT. TRANSPORTATION, | 21 |
| 3401283 | SACRAMENTO COUNTY DEPT. WATER RESOURCES | 25 (2024 workbook only, May-December 2024) |

Permit 3401283 is the county Department of Water Resources, not Transportation. It is kept because it was delivered in the 2024 workbook, and it is labelled by its permittee. Whether it belongs with this request's roadside records is for review.

## Overlap with CDPR PUR

Each accepted use line was matched to CDPR PUR product lines for the same permit, month, EPA registration number (first two parts), product quantity and unit. Matches are counted, not removed.

| Year | Accepted county use lines | Found in CDPR PUR | CDPR PUR lines for these permits not in the county file |
|---|---|---|---|
| 2021 | 57 | 57 | 4, all permit 3401283 (not in this delivery for 2021) |
| 2022 | 63 | 63 | 9, all permit 3401283 |
| 2023 | 49 | 49 | 43, all permit 3401283 |
| 2024 | 94 | 94 | 20, all permit 3401283 |
| 2025 | 67 | 67 | 69, all permit 3401283 |
| 2026 | 61 | no CDPR 2026 data released | |

So every accepted 2021-2025 line is already in CDPR PUR. PUR 2021-2024 is already on the map; CDPR PUR 2025 is staged separately and not loaded. **Loading these 2021-2025 lines as applications would double-count them.** The 61 accepted 2026 lines (January-November 2026) are not in any CDPR release yet. Whether and how to use them is for review; they have no location.

The 7 draft lines for permit 3400072 in December 2021 (INC/DFT) have no accepted counterpart in the delivery and no CDPR PUR line for that permit and month, so December 2021 use for that permit is unconfirmed. They stay only in the 2021 file with their status.

## Anomalies

- December 2021, permit 3400072: 7 use lines are drafts (INC/DFT), one of them (REIGN) with a blank unit.
- August 2024, permit 3401601: the same line (Roundup Pro Concentrate, 16 oz, 2 applications) appears twice, once as OK/DFT and once as ACC/DPR. Only the accepted copy is in the derived file.
- December 2024, permit 3401283: one INC/DFT row with use marked but no product and quantity 0.
- March 2026, permit 3401601: two accepted documents for the same month and product, 46 oz (entered 2026-04-06) and 40 oz (submitted 2026-05-07). April 2026 repeats 40 oz. This may be a correction or a second report; both are kept and neither is removed.
- December 2022, permit 3400072: two accepted documents for the same month, with different products. Both are kept.
- Permittee names change spelling across years; the roster uses the latest form. The latest name for 3401601 ends with a comma, as delivered.
- The License #, License Type and Operator columns are present but blank on every row, so this release gives no applicator license information.

## Privacy

Dropped from every committed file: License #, License Type, Operator, SPCB Stamp # (all blank in this delivery), Submitted By (filled on 5 rows with personal names) and Entered By (staff usernames). The workbooks have no Search Criteria sheet. No license numbers, personal names or staff usernames are written. Permittee names are county departments and are kept. Cells blanked by the email, phone or street-address scrub: none. Names withheld: 0.

## Reproduce

python data/incoming/2026-12/normalize_sacramento_dot.py <raw folder> [--pur-dir <folder of CDPR PUR county files>] (raw workbooks are git-ignored and stay off-repo). Uses the shared helper calagpermits_common.py unchanged.

## Load (pending IO recovery)

Names: DBURL=... python build/enrich_operator_names.py --only incoming_local picks up the roster CSV. The monthly summary lines are not proposed as application rows: 2021-2025 duplicate CDPR PUR, and no line has a location. No map_agg rebuild or CELLS_KEY bump follows from this folder.
