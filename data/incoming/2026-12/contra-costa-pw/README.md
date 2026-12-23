# Contra Costa County Public Works / Flood Control District: PRR-2026-356 (released 2026-12-22)

- Source: Contra Costa County Public Works Department / Flood Control & Water Conservation District, response to Public Records Act request PRR-2026-356, "County wide" folder.
- Archive SHA-256: `d67c4862842f00cc5b533d1f123d7c0361d91a134390a9deea9663f9d4354582`
- Request row: `cc-pw-flood-roadside` in `data/records_requests.json`
- Received: 2026-12-22
- Raw files are held outside git and are not committed.

**Status: received, not loaded.** No rows were added to `public.applications`, and the map is unchanged.

## What the release is

92 PDFs, 519 pages, in four groups:

| Group | Files | Pages | Form | What it is |
|---|---|---|---|---|
| Bowman Files (Recommendations), 2022-2026 | 59 | 253 | text | Pest control recommendations written by the County's pest control adviser contractor |
| Crew 91 Chemical Use and Inventory, 2025 | 7 | 70 | scan | Monthly packets of handwritten crew daily chemical use and inventory sheets |
| Crew 91 Chemical Use and Inventory, 2026 | 11 | 121 | scan | Same, January to November 2026 |
| Contracts and Task Orders, 2020 and 2023 | 15 | 75 | 6 text, 9 scan | Consultant contracts, an amendment and task orders for adviser services |

Per-file SHA-256 hashes and page counts are in `contra-costa-pw-file-inventory.csv`. No two files are byte-identical.

## Recommendations (planned work, not confirmed applications)

The 59 recommendations are **planned work**: they state what may be applied, where in general terms, and at what mix or application rate. They do not record that anything was applied. By folder year: 2022: 2, 2023: 16, 2024: 20, 2025: 13, 2026: 8. Four 2023 files are marked revised.

- Every recommendation has an expiration date (December 31 of its year) and an adviser signature date.
- Locations are site categories, not places: county rights of way, roadsides and medians, earthen access roads, county parcels, flood control basins, creeks and channels, and aquatic sites in or near water. Some are limited to east or west county, or to sites covered or not covered by the Routine Maintenance Program. None gives coordinates, a road list or a site list.
- Acres or units to be treated are "Variable" (or "Variable, individual trees" for cut stump work), so there is no treated area.
- Rates are mix rates (for example 1.5%, about 2 fl. oz. per gallon) or application rates per acre. There are no amounts used.
- `contra-costa-pw-recommendations-2022-2026.csv` has one row per recommendation. `contra-costa-pw-recommendation-products.csv` has the product and rate lines as written (483 lines: 175 product lines, 191 rate lines, 117 continuation lines from wrapped or two-column "OR" alternative products).

## Crew 91 daily chemical use and inventory sheets

The 18 monthly packets (191 pages) are scans. Pages viewed show handwritten "Crew 91 Daily Chemical Use and Inventory Report Summary" sheets with a date, truck, crew members, road or location, to/from, and columns per product (Milestone, Liberate, Garlon, Roundup, Esplanade, Vastlan, Habitat, surfactant and others), plus some monthly summary use report pages for CCC Dept of Public Works. These daily sheets are the only records in the release that put a date, a product and a location together.

They are **not transcribed**. They are handwriting, no OCR tool was used, and none of their values are read or written here. A later transcription by eye could give road-level records, which would then need road matching before they could be placed, and a check against the state PUR rows for the same operator.

## Overlap with state PUR rows

The site holds 285 CDPR PUR rows for CCC DEPT OF PUBLIC WORKS (permit 070112C), 2021-2025, 13,777 lb in total. All are Contra Costa County, all are monthly summary rows dated the 1st of the month, and none has coordinates. Monthly totals from this release would repeat those rows without adding a location.

## Why nothing is loaded

- Recommendations are planned work, with no application date, no amount used and only site categories.
- The crew daily sheets, the only records with date, product and location, are handwritten scans that have not been transcribed.
- Contracts and task orders are not use records.

## Confidence

- High for the file inventory, page counts and hashes.
- High for recommendation expiration dates, signature dates and locations (text layer, all 59 parsed).
- Medium for the product-line file: wrapped lines and two-column alternative products are kept as written rather than split into products.
- The crew sheets are unassessed at row level because they are not transcribed.

## Files

- `contra-costa-pw-file-inventory.csv`: one row per released PDF.
- `contra-costa-pw-recommendations-2022-2026.csv`: one row per recommendation, labeled planned work.
- `contra-costa-pw-recommendation-products.csv`: product and rate lines from the recommendations, as written.
- `normalize_summary.json`: counts and checks.
- `../normalize_contra_costa_pw.py`: builds the CSVs from the raw release folder.

## Withheld

The recommendations carry the adviser's firm name and phone number, the County office street address, and adviser signatures. The crew sheets carry crew member names and handwritten notes. The contracts carry signatory names and contact details. None of these are written here. Two task order file names that contain staff initials are listed without the initials. No raw files are committed.
