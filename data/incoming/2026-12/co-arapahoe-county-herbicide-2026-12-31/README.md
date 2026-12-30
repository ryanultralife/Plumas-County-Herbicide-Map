# Arapahoe County, Colorado: Open Spaces pesticide applications, 2025-2026

Prepared for the December 31, 2026 data batch. Nothing has been loaded. The SQL files are not test-run.

## What it is

An Open Spaces pesticide application spreadsheet with 298 entries (spreadsheet rows 2-299), one entry per application, each listing one to three products. Dates run from February 25, 2025 to December 2, 2026. The release also has four contractor invoices (Horizon Vegetation Management, right-of-way weed control billed by schedule), a weed control manual and an IPM procedure. Those three are supporting material and are not applications.

All 298 entries were read from the spreadsheet cells. This is a digital spreadsheet, not a scan.

## Rows

- 493 pesticide product rows from 266 application entries are in `co_arapahoe_open_spaces_pesticide_applications_2025_2026.csv`. Count applications by `application_id`, not by product row.
- 33 product rows are fertilizer, wetting agent or adjuvant (Aqueduct/Aquaduct, 21-0-0, 21-0-10, 28-0-10, UFlexx, ammonium sulfate, wetting agent, MSO). They are in `co_arapahoe_open_spaces_non_pesticide_rows.csv` and are not loaded.
- Spreadsheet row 298 (December 2, 2026, Long's Pine Grove, 11 lbs, walk-behind spreader) records the product as "N/A". It stays in the pesticide file, marked held, and is out of totals.
- Spreadsheet row 144 lists "2 Gallons" with no product name. It stays with its application, marked.

## Mapped

0 mapped. Entries name a park, open space or trail, which is a real public place, but no coordinates were prepared in this pass. Two entries record the place as "other"; their notes mention a trail underpass.

## Blanks and odd values

- Acres are blank in the normalized file for 14 entries where the source area is zero or impossibly large (billions of acres, some negative). The source values are left as they are.
- 21 product amounts have no unit, 5 are written with "/gal", and 2 are written ">2oz". They are kept as written and not totaled.
- Some amounts in gallons look like diluted mix rather than product (for example 45 gal of Milestone on April 16, 2025, with a dilution of 7 oz per 30 gal). The column is "Total Amount of Product Used", but the gallons are not clearly product. No gallon total and no pounds are given.
- Safe to state: 266 pesticide application entries, 493 product rows, February 25, 2025 to December 2, 2026.

## Snapshot, 120 lb (spreadsheet row 2)

February 25, 2025, 3:29 PM, Dove Valley Regional Park. Product "snapshot", dilution "no dilution", amount "120lbs", equipment "Hand Sprayer", equipment spray rate ".5 lbs 100sqft", note "pre-emergent on beds and borders". Recorded area 244,064.97 square meters = 60.310 acres.

- Reading: the cell values are as exported; there is no transcription step.
- Area: 120 lb over 60.310 acres is about 2.0 lb per acre, or 0.05 lb per 1,000 sq ft. The Snapshot label rate is commonly 100-200 lb per acre (2.3-4.6 lb per 1,000 sq ft).
- Recorded rate: at ".5 lbs 100sqft" (read as per 100 sq ft), 60.310 acres would take about 13,136 lb; read as per 1,000 sq ft, about 1,314 lb. At that rate, 120 lb covers about 0.55 acre (per 100 sq ft) or 5.5 acres (per 1,000 sq ft). The amount, the area and the rate do not agree.
- Equipment: "Hand Sprayer" for 120 lb of granules is unusual; later Snapshot entries use a spreader.
- Neighboring Snapshot entries, March 2-3, 2026, Dove Valley Regional Park, recorded rate 6.9 lb per 1,000 sq ft: rows 47-52 record 23.3-100 lb on 0.039-0.228 acres, which is 6-27 lb per 1,000 sq ft of recorded area, well above the recorded rate. Rows 53 and 54 record 75 lb on 1.555 acres and 100 lb on 2.061 acres, about 1.1 lb per 1,000 sq ft, below the recorded rate. Rows 292 and 294 (November 19, 2026) record Snapshot in ounces (64 oz and 128 oz).
- Invoices: the four Horizon invoices bill right-of-way weed control by schedule (2,4-D, Esplanade, Milestone and similar). None lists Snapshot.
- The manual and procedure do not mention Snapshot.

Conclusion: not a reading error. The 120 lb stays visible and is held out of totals. The recorded 60.310 acres may be a drawn area larger than the beds and borders treated, but that is not stated.

Question for the county: "Tracker id: co-arapahoe-county-herbicide. In the Open Spaces pesticide application spreadsheet, the entry dated February 25, 2025 at Dove Valley Regional Park records 120 lbs of Snapshot on 60.310 acres, with equipment spray rate '.5 lbs 100sqft'. Is 120 lbs the amount applied, and what area was treated?"

## Overlap

No Arapahoe County source is in the database. The South Suburban Parks records mention "Arapahoe" only as a bridge or county name in three rows, at different parks.

## Left out

Applicator names, free-text notes, invoices, manual and procedure. Contractor company name: Horizon Vegetation Management appears on the invoices.

## Exclusions retained in the load

Spreadsheet row 2 retains the recorded 120 lbs of Snapshot and 60.310 acres. Both the CSV and the load SQL set amount_in_totals and acres_in_totals to no for this row, keeping its amount and acreage out of totals.

## Load steps

Pending load for the December 31, 2026 batch. Nothing in this release is loaded or registered yet.

1. Run the pending insert SQL in this folder.
2. Run the registration SQL in ../records-releases-state-pages-2026-12-31/ after all five releases are loaded.
3. Add the entry from ingest-log-draft.md to data/ingest_log.json only after the data and state page are live.

To reverse, run the registration undo SQL first, then the undo SQL in this folder.
