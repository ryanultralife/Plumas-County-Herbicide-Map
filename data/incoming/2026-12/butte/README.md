# Butte County Public Works R007350-120426: remaining release documents (monthly use reports, 2022-2026)

- Source: Butte County Public Works, response to public records request R007350-120426 on the Butte County Public Records Center. The remaining documents were added to the portal on 2026-12-22 and retrieved the same day.
- Request row: `butte-pw-roadside` in `data/records_requests.json`
- Received: 2026-12-22
- Raw files are held outside git and are not committed.
- Earlier part of the same release (road-name spray lists): `../butte-pw/` (#138).

## Inventory

79 files were retrieved. 4 of them are duplicate copies saved with " (1)" in the name; each has the same SHA-256 as the file it copies, so they are skipped. That leaves 75 unique files:

| Kind | Unique files | Used here |
|---|---|---|
| Monthly pesticide use reports, `YYYY-MM_Pesticide_Use_Report*.pdf`, 2022-01 to 2026-07 | 36 | parsed |
| Yearly spray lists by road name, 2020, 2021, 2022 (file), 2023, 2025 | 5 | already normalized in `../butte-pw/`; hashes match |
| CAL FIRE grant emergency escape routes workbook | 1 | already normalized in `../butte-pw/`; hash matches; described only, not loaded |
| Scanned report, 4 pages, no text layer | 1 | read by eye, described below |
| Photo of a road cut, dated 2021-02-24 | 1 | described only, not loaded |
| Redacted no-spray agreements | 29 | withheld for privacy |
| No-spray agreement form | 1 | withheld for privacy |
| No-spray list | 1 | withheld for privacy |

Per-file SHA-256 hashes for the files that can be named safely are in `butte-r007350-file-inventory.csv`. The no-spray files are counted only, because their file names carry street addresses.

## Monthly pesticide use reports

Each report is the county's "MSPUR - Non-Ag., Non-production Ag. Monthly Summary Pesticide Use Report" for permit 0405016, Butte County Public Works. Each product line gives the product, its registration number, the total used in gallons, and the commodity "40-0: RIGHTS OF WAY". The number of applications and the area treated are blank on every line.

- 36 reports, 110 product lines. Every report's line count matches the item count printed on it.
- Report months: 2022-01 to 2022-06, 2022-09, 2022-12; 2023-01, 2023-03 to 2023-08, 2023-12; 2024-01 to 2024-06, 2024-10, 2024-12; 2025-01 to 2025-06, 2025-08, 2025-12; 2026-01, 2026-03, 2026-04, 2026-07.
- Products: Roundup Pro Concentrate Herbicide, Esplanade 200 SC, Cleantraxx, Garlon 4, Garlon 4 Ultra, Element 4, Capstone, Vastlan, and the adjuvant Herbimax.
- Gallons per year, as reported: 2022: 1,520.5; 2023: 1,195.0; 2024: 1,027.5; 2025: 1,204.0 (including the June 2025 draft); 2026: 333.5. These are gallons of product, not pounds, and they are not summed into pounds here.
- The June 2025 report is marked "Report Status: Incomplete" and "Submittal Status: Draft", with a validation message that line 3 (Capstone, 30) is missing its unit. The other 35 reports are "Submitted to DPR".

Output: `butte-r007350-monthly-pur-lines.csv`, one row per product line.

## Overlap with state PUR

`public.applications` already holds the state PUR rows for Butte County Public Works (permit 0405016): 168 rows for 2020-2025, none with coordinates, so none are on the map. For 2022-2025 there are 108 rows. State PUR stores pounds; the delivered reports give gallons. Matching each delivered line to a state PUR row of the same month and product by amount, with pounds per gallon learned per product from months with a single match (for example Roundup Pro Concentrate 5.0117 lb/gal, Esplanade 200 SC 1.6662 lb/gal):

| Delivered lines | Result |
|---|---|
| 93 | in state PUR; pounds match the gallons times the product factor |
| 5 | in state PUR; same month and product (Herbimax, an adjuvant with no pounds in state PUR) |
| 3 | not in state PUR: June 2025, the draft report |
| 9 | not in state PUR: 2026-01, 2026-03, 2026-04, 2026-07 (state PUR has no 2026 rows for this permit) |

So every submitted 2022-2025 line in the release is already in the database as a state PUR row. Loading them would double-count.

9 state PUR rows for 2022-2025 have no matching line in the delivered reports: extra Garlon and Roundup rows in 2023-04, 2023-05, 2024-03, 2024-05 and a Garlon 4 Ultra row in 2025-05. State PUR therefore holds more for those months than the delivered copies. The overlap check is in `butte-r007350-pur-overlap.csv`.

The rows that are not in state PUR (the June 2025 draft and the 2026 reports) are still monthly county totals with no location, so they are not loaded either.

## Scanned report

The 4-page scan shows monthly summary reports in the county's printed layout, all "Submitted to County", for permit 0405016 and commodity 40 rights of way, with no locations:

| Page | Report month | Products and gallons |
|---|---|---|
| 1 | 2026-07 | Roundup Pro Concentrate 20, Garlon 4 Ultra 12.5, Capstone 5 |
| 2 | 2026-04 | Garlon 4 2.5 |
| 3 | 2026-03 | Garlon 4 5, Roundup Pro Concentrate 5 |
| 4 | 2026-03 | Roundup Pro Concentrate 60, Esplanade 200 SC 8, Cleantraxx 40, Garlon 4 25 |

Pages 1-3 match the 2026-07, 2026-04 and 2026-03 reports above, with the same document numbers. Page 4 is a second March 2026 report with a different document number (timestamp 2026-03-03) and different products and amounts from the 2026-03 report (timestamp 2026-04-06). Whether it is an earlier version that was later replaced is not stated. It is recorded here only; it has no location and is not loaded.

## Photo

A photo of a paved road beside a cut slope, dated 2021-02-24, with camera coordinates printed on it. It is not an application record and is not loaded.

## Spray lists and CAL FIRE escape routes

The five spray-list workbooks and the CAL FIRE escape routes workbook are byte-identical (same SHA-256) to the inputs already normalized in `../butte-pw/`, which holds road-segment lists with road names, cross streets, miles and dates but no product or pounds. Nothing new is derived from them here. The CAL FIRE workbook is described only and not loaded.

## What maps

**Nothing in this release can be mapped.** The monthly reports and the scanned report give product totals per month for county rights of way, with no road, location, acres or coordinates. The spray lists give roads and dates but no product or amount. No coordinates were created.

## Database

- Rows loaded into `public.applications`: 0.
- `map_totals` before: 42,090 cells, 19,993,356 mapped applications, 951,903,033 lb. No database writes were made.
- `CELLS_KEY` not bumped. `data/county_summary.json` and `data/ingest_log.json` unchanged because nothing was loaded.

## Confidence

- **High** for the monthly report lines: read from the PDF text layer by position, and every line count matches the printed item count.
- **High** for the overlap finding on the 93 lines whose pounds match.
- **Medium** for the scanned report: read by eye from page renders.

## Privacy

29 redacted no-spray agreements and a no-spray list were received and withheld for privacy, along with the no-spray agreement form. None of them was opened, named or derived from, and nothing from them is in this folder or the database. The scanned report's file name carries a staff name, so it is listed by description only. The reports show the county office address and portal account labels, which are not copied. No staff names, emails, phones, street addresses or local paths are included.

## Reproduce

`python data/incoming/2026-12/normalize_butte_r007350.py <raw folder>`; add `--pur-db-rows <export.json>` to rebuild the overlap check from a read-only export of the state PUR rows for this permit.
