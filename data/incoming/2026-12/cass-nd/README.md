# Cass County (ND) Weed Control open-records release (2020-2026)

- Source: Cass County, North Dakota, Weed Control response to an open-records request, shared folder "Open Records Spraymapca". Released as one zip archive (3.9 GB, 4,051 entries = 4,043 files + 8 folders). The 127 nested zip archives inside it were extracted for this work and add further copies of the same GPS files.
- Archive SHA-256: `8383e517c4591794ab8b27ed9aeaa985c0c07f3f3e3f2660ac1fc4bdd5cd6110`
- Request row: `nd-cass-county-herbicide` in `data/records_requests.json`
- Received: 2026-12-22
- Raw files are held outside git and are not committed.
- North Dakota is outside California, so these records go to the 50-state staging layer (`staging.sources`, `staging.state_records`) only. Nothing was loaded to `public.*`.

## What the release is

Noxious-weed spraying records for Cass County roadsides, rights-of-way, drains, diversions, lagoons, flood lots and county properties, done by county Weed Control staff and two contractors (J & J Spraying and Walker's Lawncare LLC).

| Type | Count | What it is |
|---|---|---|
| ESRI shapefile sets (.shp/.shx/.dbf/.prj) | 635 sets | GPS spray-logger point and track layers (county staff, J & J, Walker 2020-2025) and SpraySync spray-section polygons (Walker 2021-2026, county staff 2024-2025) |
| GPS logger native files (.hwp, .MTAPraw, .ini, .kml, .txt, .JobMasterList) | ~1,070 | Raw logger exports behind the shapefiles, plus logger job reports |
| Excel workbooks (.xlsx) | 19 (about 9 distinct) | J & J Spraying spray application logs 2023-2026 and NDDOT state spray reports 2024-2026; some are copies saved with each daily GPS report |
| PDF | 38 | 3 county "sprayed areas" maps (2024, 2025), 92 pages of scanned handwritten Weed Control spray reports (2024-2026), work orders, contracts, bids, spray instructions, sensitive-sites list |
| Emails (.msg) | 5 | Transmittal emails |
| ArcGIS project files (.aprx, .gdb and index files) | ~120 | ArcGIS Pro projects used to review the Walker data |
| Images (.jpg, .png) | 4 | ArcGIS thumbnails and one screenshot |
| Logger backups (.bak, .bk1) | 84 | Logger backup files |

Folder file counts by type are in `cass-nd-file-inventory.csv`.

## Normalized files

- `normalize_cass_nd_weed_control.py`: builds the CSVs below from the extracted release (needs `pyshp` and `openpyxl`).
- `cass-nd-gps-grid-cells.csv`: 39,750 geolocated rows, one per applicator organization, date and ~0.01 degree cell (about 1.1 km north-south, 0.75 km east-west). `lat`/`lon` is the mean of the recorded GPS points or spray-section centroids that fall in the cell that day; no coordinate was added from outside the records. Built from 3,876,752 source points/sections in 415 unique shapefiles.
  - `source_kind`: `gps_logger_points` (logger track points, recorded every 1-2 seconds), `spraysync_sections` (spray-section polygons), or both.
  - `acres_applied`: sum of the spray sections' `ACRES_APPL` (SpraySync). Blank for logger-only cells, which report no acres. Total 28,499.5 acres.
  - `products`, `active_ingredients`, `product_oz_applied`: from the spray sections' chemical-load fields, or, for county logger files, from the logger's product entry when it matches a known product name. J & J logger files carry no product, so those rows have no product. Active ingredients are the label active ingredients of the named products.
  - `targets`: target weeds as recorded.
  - `date_source`: `record`, or `file name (logger clock date invalid)` for 2,405 rows whose logger dates were wrong (for example 2004-2006 dates in 2024-2025 J & J files); the date in the file name was used instead.
- `cass-nd-jj-spray-log-segments.csv`: 508 road-segment rows from the J & J Spraying Cass County spray logs: 2023 (38 rows, Sept 8-15 only), 2024 (153), 2025 (145), 2026 (172). Each row has the date, the road segment as logged, acres sprayed, products and gallons applied, and the log's split of acres between state, county and township roads.
- `normalize_summary.json`: counts, exclusions and breakdowns.

### Duplicates and exclusions

- 263 byte-identical shapefile copies (copies in the nested zips and repeated folders) were counted once.
- 41 reprojected copies of the 2022 county point layers (`2022_Cass/_Shapefiles`, NAD83 State Plane) hold the same points as the job folders and were skipped.
- Later exports that repeat earlier ones were skipped: the 2024 county staff export (642 sections) and the 2025 county export (2,696 sections) are subsets of the "Cass County" section export (4,151 sections, same SECTION_IDs); the 2021 Walker sample export is a subset of the 2021 Walker sections.
- Four logger files whose points are all contained in another logger file (re-exports or copies under another name) were skipped.
- Logger test files (10, named test or herbicide test), one duplicate in an "_old_temp_delete" folder, the three "Test Chemical Load" points and 8 section rows labelled "Test Chemical Load" were excluded.
- Track line layers (POLYLINE) repeat the point layers of the same job and were not used.

## Staging

| staging source | id | rows | geolocated |
|---|---|---|---|
| `nd_cass_county_weed_control_gps_cells` | 128 | 39,750 | 39,750 |
| `nd_cass_jj_spraying_row_spray_log_2026` | 129 | 172 | 0 (road segments only, no GPS for 2026 in the release) |

- The 2023-2025 J & J spray logs are kept here as normalized CSVs but not staged, because the J & J GPS tracks for those seasons are already staged as grid cells; staging both would count the same spraying twice.
- Existing ND staging before this release: 381 rows in 2 sources (`nd_cass_county_adulticide_ulv`, `nd_cass_county_larvicide_index`, both Cass County Vector Control mosquito spraying). They are a different program, so there is no overlap. After: 40,303 ND rows in 4 sources.
- A few recorded points fall north of Cass County (up to about 48.57 N, in the J & J 2022 and 2025 logger files). They are kept as recorded.

## Handwritten spray reports

The three scanned PDFs (Cass Spray Reports 2024.pdf, 37 pages; Cass Spray Reports 2025.pdf, 35 pages; Cas Spray Reports 2026.pdf, 20 pages) were read page by page from the images. All 92 pages are accounted for in `cass-nd-spray-report-pages.csv`: 41 Weed Control Spray Report forms, 20 site maps, 26 SpraySync screenshots, 3 county guardrail maps and 2 pages of a printed herbicide strip test list.

### Overlap with the GPS records

A first sample of 10 forms across the three years was compared with the county's own GPS cells. Four fell on a day with county GPS records and six did not, so the reports do not mostly duplicate the GPS data and all 41 forms were transcribed in full.

`cass-nd-spray-report-gps-overlap.csv` gives the result for every form:

| Year | Forms | Same-day county GPS | Probable overlap | Not in GPS |
|---|---:|---:|---:|---:|
| 2024 | 19 | 13 | 3 | 3 |
| 2025 | 12 | 6 | 0 | 6 |
| 2026 | 10 | 0 | 0 | 10 |
| Total | 41 | 19 | 3 | 19 |

- Same-day overlap: county Weed Control GPS cells exist on the form's date. The targets usually agree.
- Probable overlap: 2024 page 13 has an unreadable July day and is matched to the 2024-07-08 bareground GPS day. 2024 pages 14 and 16 are dated 2024-07-09 and are matched to the 2024-07-10 bareground GPS day, which covers the same three radio tower towns.
- 2024 page 5 (test strips, 2024-06-14) is not counted as overlap, because the single county GPS cell that day is at Page, where 2024 page 10 was sprayed.
- None of the 19 forms without GPS has a matching county GPS day within a week. Where a contractor has GPS records on the same date, that is a different crew.
- The overlapping forms still add information: rates, gallons per acre, quantities mixed, adjuvants, weather and times. 18 of the 22 overlapping forms name a herbicide that the GPS cells for that day do not. `report_herbicides_not_in_gps` lists them.

### Tables

- `cass-nd-spray-reports.csv`: one row per form, with date, site type, place, road waypoints, targets, times and sprayer unit.
- `cass-nd-spray-report-chemicals.csv`: 130 filled chemical lines. EPA registration numbers are the ones printed or written on the form. Rates, GPA and quantities mixed are kept as written, without adding units.
- `cass-nd-spray-report-weather.csv`: 86 weather readings.
- `cass-nd-spray-report-extra-entries.csv`: 17 mix recipes and leftover or used amounts written outside the table.
- `cass-nd-strip-test-list.csv`: the seven strips on the printed list attached to 2024 page 5.
- `cass-nd-spray-report-staged-rows.csv`: the 19 staged rows.
- `build_cass_nd_spray_reports.py` holds the transcription and writes these tables.

Every row is flagged `transcribed`. Illegible or overwritten values are blank, and nothing is estimated. No form gives acres sprayed, and only one gives total gallons applied. The quantities mixed are tank amounts, often without units, so all amounts are kept out of totals (`in_totals` = no). Suspect values are flagged `rate_suspect`, `gpa_suspect` or `miles_suspect`.

### Staging of the spray reports

| staging source | id | rows | geolocated |
|---|---|---|---|
| `nd_cass_county_weed_control_spray_reports` | 177 | 19 | 0 |

Only the 19 forms that are not in the GPS data are staged, one row per form. The 22 overlapping forms stay in the CSVs so the same spraying is not counted twice. The forms give place and road names only, so the rows are not mapped. No mapped records changed, so the North Dakota page and map are unchanged; their 59,634 total does not include these 19 unmapped rows.

## Questions for the source

Tracker id: nd-cass-county-herbicide. Page numbers are the page of the scanned spray report PDF.

1. The forms and the county GPS records name different herbicides for the same day. On 2024-06-19 and 2024-06-25 (2024 pages 9 and 12) the forms list Plateau and Makaze and GPS lists only Roundup QuickPro. On 2025-08-12 to 2025-08-14, 2025-09-26 and 2025-10-07 (2025 pages 9-11, 29 and 32) the forms list Makaze and GPS lists Roundup QuickPro. On 2024-08-13 (2024 page 34) the form lists HighNoon and GPS lists Milestone. On 2024-07-11 (2024 page 20) the form lists Freelexx 2,4-D and GPS lists HighNoon. Which product was applied?
2. Three reports have a SpraySync screenshot but no matching county GPS records in the release: 2024-06-03 (2024 pages 3-4), 2025-06-19 (2025 pages 3-4) and 2025-07-25 (2025 pages 7-8). The 2026 reports have no county GPS records either. Are those SpraySync exports available?
3. Makaze is written as 5 gal per acre on 2024 pages 9, 13, 14 and 16, and as 2.5 gal per acre on the other guardrail and radio tower reports. Was 5 gal per acre used?
4. 2024 page 5 (2024-06-14) has no chemicals filled in, and the attached strip test list (pages 6-7) is printed "Applied 6-12-23". Does that list describe the 2024-06-14 test strips?
5. 2024 pages 14 and 16 are dated 2024-07-09, while the matching bareground GPS records are dated 2024-07-10. Which date is correct?

## Not normalized

- Contracts, bids, work orders, spray instructions and the sensitive-sites list are administrative documents without application records.
- The NDDOT state spray reports (SFN 17825) summarize state-highway spraying that is also in the J & J logs; they were not transcribed separately.
- The sprayed-areas map PDFs are pictures of the same GPS data.

## Confidence

- High that each grid row marks spraying recorded by the named organization on that date near that point: coordinates and dates come straight from the GPS records.
- A grid row is a location summary, not one application. Logger points are track samples, so `source_points_or_sections` is not a count of applications.
- Medium for products on county logger rows, which come from the logger's product entry and are matched by name.
- Acres are only as reported by SpraySync sections; logger files do not give acres.
- Medium for the handwritten spray reports: read from the page images, with unclear values left blank. The match to GPS days is by date and is medium.

## Withheld

Applicator and staff names and logger user names, applicator license numbers and initials in the spray logs, logger site labels (some name private land), logger comments other than recognized product names, contact details on work orders, email contents, and the "PRIVATE" spray-application sheets in some J & J workbooks. From the handwritten spray reports: applicator names, certification numbers and signatures, the private landowner named on the strip test list, and free-text remarks.
