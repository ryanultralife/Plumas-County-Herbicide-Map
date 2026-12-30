# Durham County, North Carolina: mosquito control applications, 2025

Prepared for the December 31, 2026 data batch. Nothing has been loaded. The SQL files are not test-run.

## What it is

Durham County records released under public records request 26-708, together with the county's December 30, 2026 release email. Checked: 20 PDF pages and 4 photos.

## Rows

5 rows in nc_durham_county_mosquito_applications_2025.csv:

- 4 barrier treatments by Mosquito Squad, dated August 26, September 16, October 9 and October 21, 2025. The contractor's receipt includes an appointment schedule that marks each of these appointments **Completed**. The schedule also carries a general note that the dates were estimates dependent on the final schedule and weather. The appointment dates omit the year; payments and the payment schedule give the same four dates in 2025, and the weekdays match.
- 1 summary record for ULV spraying. The county's release email says ULV spraying took place in the Trinity Park area of Durham in the previous fall (fall 2025), using RemoaTri. It gives no exact date and no number of completed applications, so this is one summary record. Do not present the total as 5 individual applications; describe it as 4 barrier treatments and 1 ULV summary.

## Products and totals

The contractor's record names no product or quantity. The county email says the barrier treatments used a product the contractor called EBI mixed with Adjourn SC. Those names are recorded for the group of barrier treatments; the county did not say that each individual date used both. The county also gave its understanding that part of the product consisted of essential oils with a deltamethrin-based pesticide. That description is uncertain, so no active ingredient was assigned to individual rows.

Safe totals: 4 completed barrier treatments; 1 separate ULV summary. All amounts, acres and pounds are blank. The ReMoa Tri safety data sheet lists its formulation ingredients, but those are product specifications and were not added to the application records.

## Mapped

4 rows mapped to the same public marker for S Ellerbee Creek Trail, taken from the map link in the county's August 21, 2025 email. This is an approximate trail-level point, not an exact spray location or the full treated area. The receipt spells the service location "South Ellerbe Trail"; that spelling is preserved beside the county's name, S Ellerbee Creek Trail. The street address on the receipt was not stored or mapped. The ULV summary names only the Trinity Park area and is not mapped.

## Not counted as separate applications

- August 21, 2025 email and attached trail map requesting a quote for barrier spraying.
- Receipt date (August 21, 2025), charges and four installment payments. Only the appointment statuses establish the barrier treatments.
- FY26 scope of service for September 10 to October 30, 2025. It proposed truck-based ULV applications of ReMoa Tri and included a map of the proposed area. Its planned application counts and mileage were not used as completed work.
- 4 navigation-device photos showing highlighted street routes in Durham, with no visible dates, products or amounts.
- 11-page ReMoa Tri safety data sheet.

## Overlap

A read-only check on December 30, 2026 found no rows for Durham County, North Carolina, in staging.state_records, and no matching records among the North Carolina rows with no county. No matching Durham records were found in staging.pending_applications or public.applications. The existing Durham source in the database belongs to Durham, New Hampshire.

## Second reading

A second reading from the page images was written down before comparing it with the recorded first reading. No differences were found in the transcribed dates, products, locations or amounts.

## Held and left out

No row is held. The ULV summary remains separate from the count of individual applications because the county gave no application count. Personal names, initials, signatures, contact details, street addresses, license numbers and private comments were left out.

## Counting and registration

The four barrier treatments are loaded under `nc_durham_county_mosquito_applications_2025` and registered as treated. The ULV summary has its own source key, `nc_durham_county_ulv_summary_2025`, and is registered as summary. The two are loaded in one transaction. The ULV summary is unmapped and does not count as an application.

## Load steps

Pending load for the December 31, 2026 batch. Nothing in this release is loaded or registered yet.

1. Run the pending insert SQL in this folder.
2. Run the registration SQL in ../records-releases-state-pages-2026-12-31/ after all five releases are loaded.
3. Add the entry from ingest-log-draft.md to data/ingest_log.json only after the data and state page are live.

To reverse, run the registration undo SQL first, then the undo SQL in this folder.
