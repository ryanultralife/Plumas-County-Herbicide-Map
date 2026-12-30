# Iowa County, Wisconsin: Highway Department herbicide applications, 2024-2026

Prepared for the December 31, 2026 data batch. Nothing has been loaded. The SQL files are not test-run.

## Rows

The Iowa County Highway Department release contains nine PDFs. The normalized CSV has **113 applications**, one row per job.

| Year | Applications |
|---|---:|
| 2024 | 31 |
| 2025 | 23 |
| 2026 | 58 |
| Year not written | 1 |
| Total | 113 |

The 2024 county and state sheets are copies of the same 31 rows. Each application is counted once, with references to both files. The first transcription suggested that row 10 differed between the copies. Both original copies actually read **CTY J from 18 to E West side** on April 23, 6:45am-7:25am. The preceding row 9 reads **CTY I from P to 80 North side** in both. The supposed difference was a first-reading error.

No definite duplicate jobs were found between the county and state reports for 2025 or 2026. On May 6, 2026, both sets mention Highway 151 and Highway 23. Their times, quantities and location details differ, so the reports remain separate and are flagged. The 2026 map was used only as a location reference. Neither the map nor its attached product labels adds application rows.

## Products and quantities

No form marks a specific product as applied. The product field is blank and the number of applied products is 0. Preprinted products and rates are stored separately in preprinted_products_and_rates_not_confirmed. Shading on some 2026 product rows is recorded but is not treated as confirmation of use. The product_index value is 1 only to retain Arapahoe's record identifier format; it does not identify a product.

All recorded gallon quantities are labeled **gallons as recorded, product or mix not stated**. The 2024 sheet explicitly calls its quantities estimated gallons used. The 2025 forms record no quantity. No pounds or acres were entered or calculated.

## Dates and unclear entries

9 rows are marked unclear. They remain in the CSV and the prepared load, with flags.

- 2026 State After Mowing page 4: final endpoint unclear: 47 or 48.
- 2026 County After Mowing page 11: location partly overwritten and endpoints not resolved; wind direction unclear.
- 2026 County After Mowing page 12: day of month overwritten and unclear; end time reads 12:30 am, inconsistent with the 10:45 am start.
- 2026 County After Mowing page 13: temperature final digit unclear, 65 or 68.
- 2026 County Before Mowing page 5: first digit of gallons heavily overwritten; last digits are 50.
- 2026 County Before Mowing page 17: year not written.
- 2026 State Before Mowing page 5: start time overwritten and unclear; roundabout not identified.
- 2026 State Before Mowing page 9: final digits of highway number and first endpoint overwritten and unclear.
- 2026 State Before Mowing page 10: end time hour unclear.

The four 2026 State After Mowing reports read July 13 and 14, 2026 at 400 dpi, not January.

The May 4 report on 2026 County Before Mowing page 17 has year "not written"; its SQL year and date are empty/NULL. On 2025 County page 11, an earlier date is crossed out, but the replacement date written on the same form is **5/6/25**. The year 2025 therefore comes from the document itself.

The normalized application datetime is filled only when the full date and the start time, including am/pm, are written. Several forms record different speeds in the wind direction and wind speed fields; both are retained and flagged.

## Mapped

**20 mapped, 93 unmapped.** Only the 20 rows with recorded endpoints that could be located are mapped. Each mapped point is a representative point on the road centerline between those endpoints, not a confirmed spray point or road side. The location_precision field states this precision.

The other 93 rows remain unmapped, including 68 that identify a named road but no resolved segment between recorded endpoints. All rows retain their recorded location text.

Coordinates come from U.S. Census Bureau TIGER/Line 2025 roads, alternate road names and places. The supplemental GeoJSON and the SQL field raw_props.location_geometry contain the corresponding reference lines for the 20 mapped rows.

2026 State Before Mowing page 2 is mapped as the continuous direct Highway 39 segment from Hollandale to the Green County boundary. The form also mentions Highway 23, which meets Highway 39 west of Hollandale; that western portion is not included. Page 5 writes only "Roundabout" for its first endpoint and is unmapped. Page 9 has an unclear highway number and endpoint and is unmapped.

## Overlap

Read-only database checks found no existing Iowa County, Wisconsin records for 2024-2026 and no existing Iowa County Highway Department source. Nearby unassigned Wisconsin records are spongy moth aerial treatments, a different activity.

## Draft question for the county

Tracker id: wi-iowa-county-highway-herbicide. For the 2025 and 2026 roadside herbicide application reports, which of the preprinted products were actually applied on each job, and does the recorded gallon quantity refer to spray mix or to an individual product? Also, can you confirm the year for the May 4 County CH report (2026 County Before Mowing, page 17), the June day on 2026 County After Mowing page 12, and the unclear location on 2026 County After Mowing page 11, as well as which roundabout is meant on 2026 State Before Mowing page 5, and the highway and endpoint on 2026 State Before Mowing page 9?

## Files and provenance

- wi_iowa_county_highway_herbicide_applications_2024_2026.csv: normalized data.
- wi_iowa_county_highway_herbicide_applications_2024_2026_pending_insert.sql and wi_iowa_county_highway_herbicide_applications_2024_2026_undo.sql: load and undo SQL; neither was run or test-run.
- Registration, new-data log, county question and tracker notes are drafts only.
- source_manifest_sha256.txt lists the SHA-256 of each original PDF. The SQL source hash is the SHA-256 of this manifest, because the release contains multiple files.

Applicator and sender names are omitted.

## Load steps

Pending load for the December 31, 2026 batch. Nothing in this release is loaded or registered yet.

1. Run the pending insert SQL in this folder.
2. Run the registration SQL in ../records-releases-state-pages-2026-12-31/ after all five releases are loaded.
3. Add the entry from ingest-log-draft.md to data/ingest_log.json only after the data and state page are live.

To reverse, run the registration undo SQL first, then the undo SQL in this folder.
