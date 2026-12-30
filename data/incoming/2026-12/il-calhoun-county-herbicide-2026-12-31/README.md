# Calhoun County, Illinois: herbicide spot treatments, 2026

Prepared for the December 31, 2026 data batch. Nothing has been loaded. The SQL files are not test-run.

## What it is

Two typed files released under FOIA 274 by Calhoun County:

- 261230 Spray FOIA.xlsx, Sheet3: a header and 71 rows (rows 2-72) with only a date and "TR # or CH#". All dates are in 2026, from May 20 to October 1, across 35 dates.
- FOIA 274 Response.docx: the county says the spreadsheet gives dates and roads on which county staff performed spot treatments of herbicides in 2026. It also gives approximate quantities for 2026. The county says there are no records or spray logs for prior years, and no policy, contract or map on file.

## Rows

Two separate sources, all 2026:

- il_calhoun_county_herbicide_spot_treatments_2026: 46 dated spot-treatment records in il_calhoun_county_herbicide_spot_treatments_2026.csv. Count these as 46 applications. Each keeps the whole road list of its spreadsheet row. A road list is not split into separate applications, and the spreadsheet does not say how many spots were treated.
- il_calhoun_county_herbicide_annual_totals_2026: 4 annual approximate product quantities in il_calhoun_county_herbicide_annual_totals_2026.csv from the response letter. These are yearly totals, not individual applications, and must never add to an application count. They are not assigned to any dated row or road.

25 repeated spreadsheet rows are held in il_calhoun_county_herbicide_held_repeats_2026.csv and are not in the load SQL: 21 repeat the same date and road list exactly, and 4 repeat the same date and the same roads in a different order (spreadsheet rows 23, 38, 40 and 49). The county does not explain why rows are repeated. The first occurrence of each is retained.

## Amounts and units as recorded

The spreadsheet has no product or amount columns. Per-day products and amounts are blank.

The response letter reads: "Products used and approximate quantities (Crossroad 40 gal, Radar LV 15 Gal, Bullzeye 50 Gal, Tordon RTU 30 gal) for 2026."

| Product | Amount as recorded |
|---|---|
| Crossroad | 40 gal |
| Radar LV | 15 Gal |
| Bullzeye | 50 Gal |
| Tordon RTU | 30 gal |

Safe figures are these four approximate annual product quantities, kept separate. No pounds were calculated.

## Mapped

0 mapped. The records give only road numbers. Road lists are preserved as written, and the normalized place repeats the leading TR or CH prefix for each number.

## Unclear and odd values

- Sheet3 row 70, August 10, 2026: the road cell is blank. The row is retained with no road.
- Sheet3 row 4 (May 22), "TR92 91 112 764 94 102 97", and row 43 (September 15), "TR92 91 94 105 109 764". Both include 764, unlike the other road numbers. Kept as written.
- Same-day rows with partly overlapping, different road lists are both retained and flagged: rows 6 and 7 (May 27), 15 and 16 (June 12), 19 and 20 (June 16), 31 and 33 (June 24), and 53 and 54 (September 23).

No value on the page is illegible.

## Overlap

A read-only database check on December 30, 2026 found no Calhoun County, Illinois records in staging.state_records. public.applications contained only California sources, and staging.pending_applications contained only California late-filed batches. No database duplicates were found.

## Second reading

Both files are typed digital documents. No scanned or handwritten page was used, so no second reading is needed.

## Publication

Each source has its own load and undo SQL, registration and new-data log entry. Register il_calhoun_county_herbicide_spot_treatments_2026 as treated and log 46 applications. Register il_calhoun_county_herbicide_annual_totals_2026 as summary only, with no coordinates, and log its 4 rows with kind other and unit annual total rows, following the West Hartford yearly totals. Never register the annual quantities as treated.

Personal names and contact details were left out.

## Questions for the source

Tracker id: il-calhoun-county-herbicide. This question concerns only the dated treatments in il_calhoun_county_herbicide_spot_treatments_2026 and the 25 held repeats, which are not loaded. Only the first occurrence of each repeated entry is prepared for loading. The annual product quantities in il_calhoun_county_herbicide_annual_totals_2026 are not part of this question.

In the 2026 spreadsheet, column "TR # or CH#", many dates list the same roads twice, for example May 21, 2026, rows 2 and 3, both "TR57". Were these two separate treatments or repeated entries?
