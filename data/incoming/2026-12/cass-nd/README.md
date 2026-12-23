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

## Not normalized

- The 92 pages of scanned handwritten Weed Control spray reports (2024-2026) were not transcribed.
- Contracts, bids, work orders, spray instructions and the sensitive-sites list are administrative documents without application records.
- The NDDOT state spray reports (SFN 17825) summarize state-highway spraying that is also in the J & J logs; they were not transcribed separately.
- The sprayed-areas map PDFs are pictures of the same GPS data.

## Confidence

- High that each grid row marks spraying recorded by the named organization on that date near that point: coordinates and dates come straight from the GPS records.
- A grid row is a location summary, not one application. Logger points are track samples, so `source_points_or_sections` is not a count of applications.
- Medium for products on county logger rows, which come from the logger's product entry and are matched by name.
- Acres are only as reported by SpraySync sections; logger files do not give acres.

## Withheld

Applicator and staff names and logger user names, applicator license numbers and initials in the spray logs, logger site labels (some name private land), logger comments other than recognized product names, contact details on work orders, email contents, and the "PRIVATE" spray-application sheets in some J & J workbooks.
