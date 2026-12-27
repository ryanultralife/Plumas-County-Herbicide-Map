# San Mateo County Agriculture/Weights & Measures: CPRA release of 2026-12-24

Tracker row `san-mateo-ag-sites`. Released by email on 2026-12-24: 4 items. The raw files are **not in git**;
they are held off-repo and identified by SHA256 in `san-mateo-ag-file-manifest.csv`.

Prepared, **not loaded**. Nothing here has been written to the database or changed the map.

## Files here

| File | Rows | What |
|---|---|---|
| `san-mateo-mspur-nonprod-2020-2026.csv` | 9,843 | non-production agriculture monthly summary use report lines, January 2020 to November 2026, with a permit-site placement for each line |
| `san-mateo-mspur-placement-by-permit.csv` | 50 | placement counts per permit |
| `san-mateo-permit-sites-2020-2027.csv` | 5,371 | operator ID and restricted material permit sites (permit years 2011, 2019, 2020-2027) |
| `san-mateo-notices-of-intent-2020-2026.csv` | 1,760 | notices of intent, 2020-04-22 to 2026-12-03 |
| `san-mateo-rmp-2026-manifest.csv` | 46 | inventory of the 2026 restricted material permit PDFs |
| `san-mateo-ag-file-manifest.csv` | 4 | delivered files: bytes, type, sha256, role |
| `normalize_summary.json` | | counts, dropped columns, placement, withheld counts |
| `../san-mateo-2020-2027.csv` | 173 | operator roster, one row per permit (operator-name loader format) |
| `../san-mateo-plss-section-centroids.csv` | 547 | San Mateo PLSS section centroids (CDPR county PLSS layer, CEN_LAT84/CEN_LONG84) |

Script: `../normalize_san_mateo_ag.py <raw folder> --plss ../san-mateo-plss-section-centroids.csv [--rmp-dir <extracted 2026 RMPs folder>]`.
It uses the shared helper `../calagpermits_common.py` unchanged.

## Monthly summaries (the application data)

The file is named "with site", but the export has **no site column**, and **no quantity, unit, number of
applications or treated area**. Columns: License #, License Type, Operator, Permit #, Permittee, Month/Year,
Zero Use, Product, EPA Reg No, Commodity. So no pounds or acres can be reported from this release, and none
were estimated. Dates are month-only.

- 9,843 lines, 50 permits. By report year: 2020 1,530; 2021 1,593; 2022 1,368; 2023 1,238; 2024 1,329; 2025 1,497; 2026 1,288.
- 108 lines are zero-use reports (Zero Use = N): no application. They are kept and marked `zero_use_report`.
- 335 lines are exact repeats of an earlier line (same permit, month, product, EPA number, commodity and flags).
  They are kept as delivered, with `export_occurrence` > 1. For most permit-years the count without these repeats
  matches the CDPR PUR row count, so they look like export repeats rather than separate uses.
- Commodities: landscape maintenance 6,327; public health 1,531; landscape/park 1,181; rights of way 438;
  rights of way/park 164; blank 110 (mostly zero-use); ditch/bank 48; other 44.

### Placement

Each line is joined to the permit-site export on permit number and report year (nearest permit year when the
report year is missing). A line is placed only when that permit lists **exactly one** PLSS section for the year.
The point is the section centroid from the CDPR San Mateo County PLSS layer. No location was inferred from
names or addresses.

| placement | lines | loc_quality |
|---|---:|---|
| placed, permit site is a specific facility (golf course, cemetery, nursery, one property) | 5,355 | `approx-permit-site-section` |
| placed, permit site described as various / citywide / countywide / rights of way | 2,393 | `low-permit-reference-section` |
| unplaced, permit lists 2 or more sections for the year | 1,987 | (blank) |
| zero-use report, not placed | 108 | (blank) |

Counts include the repeated lines. Without repeats and zero-use reports: placed specific 5,255, placed various
2,243, unplaced multiple sections 1,907. Placed lines fall in 36 sections.

The "various" group is placed at the one section the county lists for the permit, but that section is a
reference point for a citywide or countywide permit, not the place treated. Treat it as low location confidence.
Most unplaced lines are the county mosquito and vector control district permit (1,521 lines, 15-18 sections),
plus Cypress Lawn Cemetery from 2022 (two sections), Rocket Farms and Pacific Nurseries.

Confidence: **high** that each line is a reported monthly use (permit, month, product, commodity) as delivered;
**medium** for location on `approx-permit-site-section` lines (section of the permit site, monthly grain);
**low** for location on `low-permit-reference-section` lines.

## Overlap with CDPR PUR

Read-only aggregate queries on `public.applications` (county San Mateo, source `pur`):

| year | San Mateo PUR rows | mapped |
|---|---:|---:|
| 2020 | 19,524 | 4,893 |
| 2021 | 20,895 | 5,851 |
| 2022 | 18,952 | 4,460 |
| 2023 | 18,689 | 3,623 |
| 2024 | 19,245 | 3,501 |
| 2025 | 20,432 | 3,205 |

CDPR PUR 2025 is loaded for San Mateo; there are no 2026 rows. The 50 monthly-summary permits have 16,683 PUR
rows for 2020-2025, of which **7,061 have no coordinates**. Per permit and year, the PUR row count matches the
monthly-summary use lines without exact repeats for most permits (for example permit 4100113: 128, 101, 124,
117, 109, 138 in both; permit 4100003 2020: 93 in both after removing repeats). So the 2020-2025 monthly lines
are the same reports that CDPR published, mostly without a location.

**Recommendation:** do not insert the monthly lines as new application rows. For 2020-2025, use the permit-site
sections to place existing unmapped PUR rows of these permits (update coordinates and `loc_quality` by
`right(owner,7)` and year), which adds mapped rows without adding applications or pounds. Of the 7,061 unmapped
PUR rows, about 4,571 are on permits placed at a specific site section, about 1,890 on various/reference
sections, and the rest on permits with several sections or mixed by year. Only 2026 lines (1,264 use lines,
959 placed) are not in PUR yet; if loaded as new rows, keep `amount` and `acres` null. Expected new map cells
if placed rows are mapped: up to about 35 (36 placed sections, 1 already a San Mateo cell), compared with the
166 San Mateo cells in `public.applications` today. This is an estimate; cells shared with other counties were
not checked.

## Permit sites (operator IDs and RMPs)

5,371 rows, 199 permits: 3,637 operator-ID rows and 1,734 restricted material permit rows. 4,186 rows carry a
PLSS section. These are permit sites, **not use records**. 3,162 rows are identical to another row once the
dropped free-text columns are removed (the export repeats site rows, and some repeats differed only in the
dropped text); kept as delivered. Used here only to give monthly lines a section.
Classification: permit_site_roster. **Confidence: high** for permit, site and section as delivered.

## Notices of intent

1,760 rows, 27 permits, application dates 2020-04-22 to 2026-12-03. 1,759 rows carry a PLSS section. 83 rows are
exact repeats, kept as delivered. Notices of intent are planned applications, **not reported use**, and are not
counted as applications. Classification: planned_noi. **Confidence: high** for what was noticed; **medium** as a
record of what was applied.

## 2026 restricted material permits

The zip holds 46 PDFs and no nested zip: 24 restricted material permits, 20 restricted material alternatives
worksheets (mostly scans without a text layer) and 2 supplements, 384 pages, covering 24 permits. They are
permit documents, not applications. Their site sections agree with the permit-site export, so they add no
locations. Only an inventory (pages, permit number, sections listed, sha256) is written; the PDFs are not
transcribed because they carry agent names, mailing and physical addresses and phone numbers. Original file
names are not written because some name individuals.

## Privacy

- Operator or permittee names that are individuals: 26 permits, written as `Private individual (withheld)`
  and left out of the roster. Business, agency, ranch, farm, nursery and similar names are kept.
- Dropped columns: monthly summaries `License #`, `License Type`, `Operator` (license holder / applicator);
  permit sites `Location Narrative` and `Site Name` (street addresses); notices of intent `Site Location`,
  `Site Name` (street addresses) and `Applicator Name` (includes individuals).
- The `Search Criteria` sheets, which name the county user who ran each export, are never read.
- Raw delivery files are never committed.

## Load

- `public.applications`: loaded on 2026-12-24.
  - Placed 6,668 existing unmapped 2020-2025 PUR rows at the permit-site section centroid for that permit and year, only where the permit-year lists exactly one section and the row had no coordinates: 4,611 `approx-permit-site-section` and 2,057 `low-permit-reference-section`. Coordinates and `loc_quality` only; no rows or amounts changed. Permit-years with several sections were skipped (393 unmapped PUR rows on these permits).
  - Inserted 959 deduplicated, placed 2026 monthly lines as source `cpra-san-mateo-ag`, app_id `san-mateo-ag:<permit>:<yyyy-mm>:<n>`, date `YYYY-MM-01`, amount and acres null, owner = permittee (business or agency names only in this set). 677 `approx-permit-site-section`, 282 `low-permit-reference-section`.
  - Notices of intent, the permit-site export and the restricted material permits were not loaded.
  - Undo list for the placement: `san-mateo-pur-placement-undo-2026-12.csv` (6,668 app_ids; previous lat, lon and loc_quality were null). The same list is in `public._san_mateo_pur_placement_2026_12`.
  - `map_agg` rebuilt from `public._map_next_stage`: 43,707 to 43,742 cells, 20,011,685 to 20,019,312 mapped rows. Mapped pounds rose by 78,205 lb because placed PUR rows already in the database are now mapped; no pounds were added. `CELLS_KEY` bumped to `v27-san-mateo-ag`.
- Operator names: loaded 2026-12-27 from `../san-mateo-2020-2027.csv` (173 permits; two 6-digit permits, 410007 and 410084, skipped because the owner-id format is ambiguous). 440 operator IDs inserted, none changed. Mapped applications with a named operator: 7 to 31,663 of 33,160.
