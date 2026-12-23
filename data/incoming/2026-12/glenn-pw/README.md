# Glenn County Public Works Agency: roadside herbicide application records, 2020-present (released 2026-12-22)

- Source: Glenn County Public Works Agency, response to a Public Records Act request for roadside herbicide application records on county roads (Vegetative Environmental Management program), 2020-present.
- Archive SHA-256: `514abfbec792075c669dc092e13cbef0502229823db561b26085befd2f3b5959`
- Request row: `glenn-pw-roadside` in `data/records_requests.json`
- Received: 2026-12-22
- Raw files are held outside git and are not committed.

**Status: received, not loaded.** No rows were added to `public.applications`, and the map is unchanged.

## What the release is

217 PDFs, 386 pages:

| Group | Files | Pages | Form | What it is |
|---|---|---|---|---|
| MSPURs 2020-2026 | 17 | 17 | text | Monthly summary pesticide use reports for GLENN COUNTY VEM, permit 1100150, months in 2022-2026 |
| Timecards and daily logs, 2021-2026 | 118 | 130 | scan | Handwritten VEM timecards / daily logs |
| Inventory count 2026 | 1 | 1 | scan | Handwritten chemical inventory count, June 30, 2026 |
| Timecard Audit Trail | 1 | 30 | text | Cost accounting report of timecard hours by date, division, activity and road code |
| Chemical Bids & RFPs, 2020-2026 | 7 | 80 | text | Purchase bids and requests for proposals |
| Master Purchase Agreements & Invoices, 2020-2026 | 72 | 118 | 27 text, 45 scan | Purchase agreements, awards, purchase orders, invoices, shipping papers |
| Safety Training Records | 1 | 10 | scan | Training records |

Per-file SHA-256 hashes and page counts are in `glenn-pw-file-inventory.csv`. No two files are byte-identical. Despite the folder name, no monthly summary report for 2020 or 2021 was released.

## Monthly summary reports (MSPURs)

17 reports, 92 product lines, in `glenn-pw-mspur-monthly-lines.csv`. Each line gives the registration number, product, amount used and unit (gallons or ounces of product), and commodity 40 RIGHTS OF WAY. Only the December 2022 report fills in the number of applications. There is no road, segment or coordinate: the location is the county and "rights of way".

December 2023 is marked "Draft" (report status "Ok"), and November 2026 is "Submitted to County" rather than accepted by DPR.

Amounts are product amounts as reported, not pounds of active ingredient. No pounds are derived.

## Overlap with state PUR rows

The site holds 105 CDPR PUR rows for GLENN COUNTY VEM (permit 1100150), 2020-2025. All are Glenn County, all are monthly summary rows dated the 1st of the month, and none has coordinates.

`glenn-pw-mspur-pur-overlap.csv`:

- **13 reports overlap.** Every released month from 2022 to 2025 (2022-01, 02, 03, 04, 12; 2023-11, 12; 2024-12; 2025-01, 03, 04, 11, 12) already has PUR rows on the site for this operator. The products match; for example January 2022 lists Esplanade 200 SC, Milestone, Roundup Pro Concentrate, Insist 90 Plus and Reign on both.
- **4 reports are not on the site:** 2026-01, 2026-02, 2026-10 and 2026-11. The site's PUR rows end in 2025. These are still county-level rights-of-way totals with no location, so they cannot be mapped.

## Timecard audit trail

1,501 lines, July 1, 2019 to November 10, 2026, in `glenn-pw-timecard-audit-trail.csv`. The hours add up to the printed grand total of 1,752.50.

- 1,398 lines are "WEED CONTROL SPRAYING"; 1,317 of them carry a road code (318 distinct codes). 99 lines are "HAULING EQUIPMENT" and 4 are stormwater reporting.
- The report gives dates, hours and road codes, but **no product and no amount**, so it cannot become an application record on its own. Road codes could be matched to county roads later, and could help place daily log records.

## Timecards and daily logs

The 118 scanned timecards and daily logs are handwritten "VEM Timecard" forms. Pages viewed show a date, products (Cleantraxx, Esplanade, Milestone, Roundup Pro, and others) with amounts in ounces or gallons, and "Locations Treated" written as road names and road segments, for example a road from one cross road to another. These are the only records in the release with a date, a product and a road together.

They are **not transcribed**. They are handwriting, no OCR tool was used, and none of their values are read or written here. A later transcription by eye could give road-level records, which would then need road matching before they could be placed, and a check for overlap with the monthly PUR rows for the same operator.

The inventory count sheet is a stock count, not an application record.

## Why nothing is loaded

- The monthly summary reports have no location beyond the county and rights of way, and the 2022-2025 months are already on the site as PUR rows.
- The audit trail has dates and road codes but no product or amount.
- The daily logs, the only records with date, product and road, are handwritten scans that have not been transcribed.
- Bids, purchase agreements, invoices and training records are not application records.

## Confidence

- High for the file inventory, page counts and hashes.
- High for the monthly summary report lines (text layer; all 92 lines parsed).
- High for the audit trail (text layer; hours match the printed grand total).
- The daily logs are unassessed at row level because they are not transcribed.

## Files

- `glenn-pw-file-inventory.csv`: one row per released PDF.
- `glenn-pw-mspur-monthly-lines.csv`: one row per product line on a monthly summary report.
- `glenn-pw-mspur-pur-overlap.csv`: one row per monthly report, with its comparison to site PUR rows.
- `glenn-pw-timecard-audit-trail.csv`: one row per audit trail line.
- `normalize_summary.json`: counts and checks.
- `../normalize_glenn_pw.py`: builds the CSVs from the raw release folder.

## Withheld

The timecards and daily logs carry employee names, handwritten comments and vehicle mileage, and many timecard file names carry staff initials. Timecard files are listed by a sequence number, year folder and date only; no names, initials, comments or mileage are written. The monthly reports carry the operator's mailing address. Purchase and training documents carry contact names and details. None of these are written here. No raw files are committed.

## 2026-12-23 re-download check

A second archive downloaded on 2026-12-23 (`glenn_county_public_works_2026-12-23.zip`, 38,222,453 bytes, SHA-256 `9f41851db932dbf85f6c827aff2b8d4730fd9cbb013a547f2db35eeb3cb807fc`) extracts to the exact same 217 PDFs: all 217 file SHA-256 hashes match `glenn-pw-file-inventory.csv` byte-for-byte. Zero new files were present and zero rows were loaded.
