# Mason County, Illinois: highway herbicide applications, July 2026

Prepared for the December 31, 2026 data batch. Nothing has been loaded. The SQL files are not test-run.

## What it is

The Mason County Highway Department sent a one-page document and a one-page location map in response to a request for herbicide application records. The file is named "Mason County Herbicide Application Schedule", the page itself is titled "Mason County Herbicide Application", and the county described it as containing dates, locations, rates and amounts applied. The page also reports a total of Roundup used. It is therefore treated as a record of completed applications, despite the word "Schedule" in the file name.

## Rows

6 rows in il_mason_county_highway_herbicide_applications_2026.csv, one for each listed date: July 9, 10, 13, 14, 15 and 16, 2026. Each row keeps all of that day's county highways together and counts as one daily record, not one per highway.

| Date | County highways |
| --- | --- |
| July 9, 2026 | 6, 19, 11, 5 |
| July 10, 2026 | 2, 5, 21 |
| July 13, 2026 | 7, 9, 10, 4 |
| July 14, 2026 | 4, 14, 15 |
| July 15, 2026 | 20 |
| July 16, 2026 | 20, 15, 3 |

Every row lists Roundup Powermax 3, an application rate of "1.3 % By Volume", and an Amount entry of "1.3 Gal Roundup / 100 Gallons of Water". The Amount entry is a mixing ratio and is stored as such. No active ingredient is named in the document.

## Totals

Safe total: 6 daily application records. No per-day product amount, mix amount, acreage or pounds are available.

The page footer reads "Total Roundup Used FY2026 = 7.8 Gallons." This annual figure is kept here only and is not repeated across the rows or divided among them. It is held out of reported totals because it equals exactly six times the 1.3 gallons in the mixing ratio, which could mean the ratios were added together. Both readings of the page match, so this is not a transcription error. The July 2026 dates also sit under a footer labeled FY2026; Illinois fiscal years generally run from July through June, but the county's own fiscal calendar is not stated. No pounds were calculated.

## Mapped

0 mapped. The records name county highways but do not give the individual traffic control devices. The separate location map shows numerous orange marks on roads and yellow labels for county highways. It has no dates and no legend explaining the orange marks, so the marks were not assigned to particular days and the map adds no records.

## Overlap

A read-only check on December 30, 2026 found no rows for Mason County, Illinois, in staging.state_records, staging.pending_applications or public.applications, and no Illinois state record mentioning Mason, including records with no county.

## Second reading

A second reading from the page images was written down before comparing it with the recorded first reading. No differences were found in the transcribed dates, products, locations or amounts.

## Held and left out

All 6 daily records are included. Only the annual 7.8-gallon figure is held out of totals. Personal names, initials, signatures, contact details, street addresses, license numbers and private comments were left out.

## Annual footer

The FY2026 footer value, 7.8 Gallons, is excluded from all totals. No loaded row contains this value, and each row records annual_footer_in_totals = no.

## Load steps

Pending load for the December 31, 2026 batch. Nothing in this release is loaded or registered yet.

1. Run the pending insert SQL in this folder.
2. Run the registration SQL in ../records-releases-state-pages-2026-12-31/ after all five releases are loaded.
3. Add the entry from ingest-log-draft.md to data/ingest_log.json only after the data and state page are live.

To reverse, run the registration undo SQL first, then the undo SQL in this folder.
