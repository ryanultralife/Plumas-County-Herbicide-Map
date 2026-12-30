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

Eight rows are marked unclear. They remain in the CSV and the prepared load, with flags.

- 2026 County After Mowing page 10: location letters uncertain; tentatively transcribed as "IG".
- 2026 County After Mowing page 11: location partly overwritten and endpoints not resolved; wind direction unclear.
- 2026 County After Mowing page 12: day in June overwritten and unclear; end time reads 12:30 am, inconsistent with the 10:45 am start.
- 2026 County Before Mowing page 17: year not written.
- 2026 State After Mowing page 4: final endpoint unclear, 47 or 48.
- 2026 State Before Mowing page 5: start time and wind speed overwritten and unclear.
- 2026 State Before Mowing page 8: location partly crossed out and unclear.
- 2026 State Before Mowing page 17: end-time suffix unclear, am or pm.

The four 2026 State After Mowing reports read July 13 and 14, 2026 at 400 dpi, not January.

The May 4 report on 2026 County Before Mowing page 17 has year "not written"; its SQL year and date are empty/NULL. On 2025 County page 11, an earlier date is crossed out, but the replacement date written on the same form is **5/6/25**. The year 2025 therefore comes from the document itself.

The normalized application datetime is filled only when the full date and the start time, including am/pm, are written. Several forms record different speeds in the wind direction and wind speed fields; both are retained and flagged.

## Mapped

**21 mapped, 92 unmapped.** Only the 21 rows with recorded endpoints that could be located are mapped. Each mapped point is a representative point on the road centerline between those endpoints, not a confirmed spray point or road side. The location_precision field states this precision.

The other 92 rows remain unmapped, including 68 that identify a named road but no resolved segment between recorded endpoints. All rows retain their recorded road names and location text.

Coordinates come from U.S. Census Bureau TIGER/Line 2025 roads, alternate road names and places. The supplemental GeoJSON and the SQL field raw_props.location_geometry contain the corresponding reference lines for the 21 mapped rows.

## Overlap

Read-only database checks found no existing Iowa County, Wisconsin records for 2024-2026 and no existing Iowa County Highway Department source. Nearby unassigned Wisconsin records are spongy moth aerial treatments, a different activity.

## Draft question for the county

Tracker id: wi-iowa-county-highway-herbicide. For the 2025 and 2026 roadside herbicide application reports, which of the preprinted products were actually applied on each job, and does the recorded gallon quantity refer to spray mix or to an individual product? Also, can you confirm the year for the May 4 County CH report (2026 County Before Mowing, page 17), the June day on 2026 County After Mowing page 12, and the unclear locations on 2026 County After Mowing pages 10 and 11 and 2026 State Before Mowing page 8?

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
