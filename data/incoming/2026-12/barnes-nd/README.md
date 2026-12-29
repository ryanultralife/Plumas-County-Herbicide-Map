# Barnes County Weed Board (ND) release, 2026-12-28

- Request row: `nd-barnes-county-weed-board-herbicide` in `data/records_requests.json`.
- Received: 2026-12-28. Six files: three JobShp ZIP exports of GPS spray-logger data and three job-report PDFs (2024, 2025, 2026).
- Raw files are held outside git. Per-file SHA-256 values are in `barnes-nd-2026-12-28-file-inventory.csv`; all six matched the release SHA256SUMS.
- The county warned that some logged spray amounts and weather values are inaccurate. All staged rows are labelled confidence low, and the source notes carry the same caveat.
- North Dakota is outside California, so these records go to the 50-state staging layer only. Nothing was loaded to `public.*`.

## What the release is

Each ZIP holds three shapefile layers: `Spray_Polygons`, `Spray_MultiPolygons` and `NoSpray`. The spray layers are polygon segments recorded while the rig was spraying; each segment has a logger application id (`AppID`), job name, times, customer (County, Township or State DOT), tank mix, chemicals, calibrated area, mapped area and volume. `Spray_Polygons` and `Spray_MultiPolygons` hold different segments, sometimes of the same application. `NoSpray` holds travel without spraying.

The three PDFs are job reports: 83 jobs in 2024, 92 in 2025 and 71 in 2026, with application details, applicator names and weather readings.

## Staging

| staging source | id | rows |
|---|---|---|
| `nd_barnes_county_weed_board_logger_applications` | 162 | 435 |

- Counting: one row per distinct logger application (`AppID`), not per polygon segment. The spray layers hold 90,563 segment rows; 1,630 segments appear in both the 2025 and 2026 exports and were counted once, leaving 88,933 segments in 453 applications.
- 18 applications belong to logger test jobs (job name contains "test"). They are excluded and listed in `nd_barnes_county_weed_board_excluded_test_applications.csv`.
- Staged: 435 applications. By start year: 2022 1, 2023 1, 2024 138, 2025 150, 2026 145. Dates run from 2022-09-07 to 2026-10-29. The 2022 and 2023 applications are earlier sessions that the logger kept under later jobs.
- `lat`/`lon` is the mean of the centroids of the application's spray polygon segments.
- `acres` is the sum of the segments' calibrated area, when above zero: 378 applications, 14,517.6 acres. 57 applications have calibrated area and volume of 0.00 even though the logger recorded treated distance; their acres are left blank and the mapped polygon area is kept in `raw_props`.
- Volume applied sums to 86,113.1 gal as logged. Because of the county's caveat, volumes and acres are kept as logged and not corrected.
- `normalize_barnes_nd.py` (with `shp_read.py`) rebuilds the staged CSV from the extracted exports.

## Catalogued, not staged

- `NoSpray` layers: travel without spraying.
- Job-report PDFs: the same logger jobs as the shapefiles, plus applicator names, license numbers and weather readings. Two 2025 jobs in the PDFs, Kathryn Ponds 2025 and Columbia Grain cattails, appear only in the NoSpray layer and recorded 0.00 gal and 0.00 treated miles, so they are not applications.

## Confidence

Low for amounts, acres and weather, because the county warned that some logged spray amounts and weather values are inaccurate. The locations and dates come from the logger.

## Withheld

Applicator names and license numbers, logger serial numbers, weather readings, and four job names that appear to name private land or people, replaced with "Private landowner (withheld)".
