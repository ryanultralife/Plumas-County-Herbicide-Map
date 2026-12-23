# Caltrans District 12 chemical usage, work orders 2020-01-01 to 2026-12-15 (CPRA R056701-120426)

Source: Caltrans District 12 "Chemical Usage Report", the response to public-records request R056701-120426
(390-page PDF, Oracle BI Publisher, run 12/17/2026 6:34 AM; "Work Order Date between 01/01/2020 and 12/15/2026",
Resp. District = 12). Same report layout as the District 3 release (R056711), on a narrower page. The PDF itself is
not in the repo; the normalizer takes its path as an argument.

| Source file | sha256 |
|---|---|
| CPRA_Chemical_Usage_Report__8_.pdf | 3fb9f9e24b67c0c92eff4ab4d3c12aa1e622f3769e61664f5bd4973aa955cf5c |

`python build/normalize_caltrans_d12.py <path-to-pdf>` rewrites everything in this folder except this README
(one request to Caltrans' public SHN_Postmiles service for District 12 on first run, cached under `data/raw/caltrans/`).
It is `build/normalize_caltrans_d3.py` with the District 12 page geometry, postmile layer and file names, plus two
placement fallbacks described below.

| file | what |
|---|---|
| `caltrans-d12-2020-2026.csv` | 17,989 rows in the `applications` staging schema, plus `loc_quality` as the last column |
| `caltrans-d12-placement.csv` | sidecar keyed by `app_id`: roadway, postmile range as printed, mid postmile, placement method and confidence, product amount in ounces as printed, Caltrans' own lbs-AI figure, vegetation-control reason code |
| `part_ai_map.csv` | Caltrans part number -> product label -> active ingredient(s); the District 3 map plus 13 District 12 parts |
| `caltrans-d12-operator.csv` | one `operator_names` row so the map shows "CALTRANS DISTRICT 12" for owner `CALTRANS-D12` |
| `normalize_summary.json` | counts, parse checks, placement stats |

## Row grain and fields
- One row per product quantity line. 4,785 work orders, 17,907 product lines, 17,989 quantity rows (82 product lines
  carry a second quantity row). `app_id = cpra:caltrans-d12:<work order>:<part>:<n>`.
- `source` = `cpra-caltrans-d12`, `owner` = `CALTRANS-D12`, `land_type` = `roadside`, `status` = `completed`,
  `date` = the work-order date as MM/DD/YYYY (same format as the loaded District 3 rows), `activity` = the EFIS activity
  code as printed, `project` = `Caltrans work order <no>`, `method` blank (the report does not say how it was applied).
- `acres` = the work order's treated acres, only when the unit is ACRE, on the first row of each work order only.
  4,749 rows carry acres (14,103.4 acres).
- Every row is in Orange County. 51 rows are on roadway `12-ORA/LA-605` (I-605 at the Orange/Los Angeles county line);
  they are labeled Orange from the first county in the roadway code, and their point is the midpoint of a stretch that
  crosses the line (confidence `low-mixed-prefix`).
- The report's free-text comment column is not copied (it names staff). Nothing in these files names a person.

## Dates and counts
| year | rows | lb AI (Caltrans figure, products with an AI) |
|---|---|---|
| 2020 | 3,505 | 10,511.7 |
| 2021 | 2,755 | 7,268.4 |
| 2022 | 2,799 | 7,300.5 |
| 2023 | 3,225 | 8,701.4 |
| 2024 | 2,271 | 6,783.3 |
| 2025 | 1,713 | 5,660.4 |
| 2026 (to Dec 15) | 1,721 | 4,905.8 |
| total | 17,989 | 51,131.6 |

Work-order dates run 2020-01-02 to 2026-12-15. Parse checks: 0 duplicate work orders; 2 quantity rows flagged because the
pounds column is blank, both the rubber weed-barrier tile part 6840-00387 (not a pesticide, amount left blank).
The text of the PDF lists 17,907 part numbers, matching the parsed product lines.

## Placement ("roadside segment, approximate")
As for District 3: Caltrans' SHN_Postmiles polylines carry the postmile as the M value. Each work order's from/to
postmile (with its prefix) is mapped to the county/route/prefix segment and the point at the midpoint of the postmile
range is interpolated. When the two ends have different prefixes the two end points are averaged. Nothing is geocoded
from text.

District 12 additions (`place_d12`): the printed postmile prefix often differs from the prefix on the layer (for example
SR-22 written without a prefix where the layer uses R). When the printed prefix does not resolve, every prefix the route
carries in District 12 is tried; if both ends are found and the candidate placements agree within 0.25 mile, the row is
placed at their average with confidence `low-prefix-mismatch` (1,229 rows). If the midpoint falls in a gap of the layer
but both ends are on it, the average of the two end points is used (`low-gap-endpoint-average`; none needed here).
Placed rows rose from 16,684 to 17,913 with these fallbacks.

| `confidence` (= `loc_quality`) | rows |
|---|---|
| `approx-segment-midpoint` (range 5 postmile miles or less) | 12,671 |
| `low-long-range-midpoint` (range over 5 miles) | 3,274 |
| `low-prefix-mismatch` (printed prefix not on the layer; other prefix used) | 1,229 |
| `low-mixed-prefix` (ends on different prefixes) | 726 |
| `low-snapped` | 13 |
| unplaced: no postmile (maintenance yards, park-and-rides, rest areas) | 62 |
| unplaced: postmile not on the SHN layer (SR-55 postmile 0) | 14 |

17,913 of 17,989 rows (99.6%) are placed; 5,242 placed rows carry a `low-` label and count toward `map_agg.n_approx`.
Unplaced rows keep blank lat/lon and no `loc_quality`. Placed points span lat 33.396 to 33.936, lon -118.098 to -117.521.
The point is one location for a stretch of road, useful for a county or corridor view, not for "was this spot sprayed".

## Amounts
- `amount` = the pounds of active ingredient Caltrans reports on that line (unit `lbs`). Adjuvants, spreaders and
  drift retardants have no active ingredient, so `amount` and `active_ingredient` stay blank; the 2 rubber-tile rows are
  non-chemical. 13,225 rows carry an amount, 51,131.6 lb AI; Caltrans reports 67,640.5 lb across all lines.
- 51,131.6 lb on all rows; 50,952.9 lb on the 17,913 placed rows; 178.7 lb on unplaced rows.
- Active ingredient comes from `part_ai_map.csv`: 67 parts (51 pesticide, 15 adjuvant, 1 non-chemical). The 13 parts not
  in the District 3 map were matched on the product name as printed against CDPR PUR product names already loaded.
- Lbs per ounce differs between lines of the same part by more than 5% for 15 parts (summary key
  `lbs_per_oz_spread_over_5pct`); the printed figure is kept as is.

## Overlap with data already in the database
Before this load there were no `cpra-caltrans-d12` rows and no owner `CALTRANS-D12`.
Orange County state PUR holds monthly rights-of-way summary rows (site code 40) with no operator id and no coordinates:
3,877 rows, 2020-2025, 137,590 lb. These include Caltrans' own monthly reports to CDPR, but also other rights-of-way users.
Compared by year and active ingredient (2020-2025, 78 year/ingredient pairs that District 12 reports):
- Close matches (within 5% or 1 lb): 20 pairs. Examples: isoxaben 2023 District 12 1,124.3 lb vs PUR 1,122.0;
  fluazifop-P-butyl 2023 228.8 vs 228.5; chlorsulfuron 2022 45.3 vs 45.6; oxyfluorfen 2020 305.0 vs 306.2;
  oxadiazon 2020 95.2 vs 95.1; oryzalin 2021 8.8 vs 8.8. Monthly Gallery (isoxaben) figures for February 2023 also match
  within 0.2 lb.
- Much larger in PUR: glyphosate (isopropylamine salt) PUR is about 1.5 to 2.4 times District 12 each year
  (2020 13,751 vs 6,015 lb); diquat PUR 389-1,141 lb a year vs District 12 18-55 lb; triclopyr butoxyethyl ester and
  aminopyralid are also larger in PUR.
So the District 12 report is largely the same Caltrans use that PUR already stores as unmapped monthly summaries, while
the PUR rights-of-way rows also cover other users. Because the PUR rows have no map point, they are not in `map_agg`,
and loading the placed District 12 rows does not add duplicate dots on the map. It does mean the Orange County panel,
which lists all rows by source, shows the same Caltrans use twice: once without location under PUR and once with
location under `cpra-caltrans-d12`. District 3 was loaded on the same basis (PUR monthly Caltrans rows unmapped).
The 2026 District 12 rows (1,721) have no CDPR 2026 release to compare with.

## Load (2026-12-22)
All 17,989 rows were inserted into `public.applications` complete, including `loc_quality`, with
`on conflict (app_id) do nothing` (12 batches). The operator row `CALTRANS-D12` / `CALTRANS DISTRICT 12` was added to
`public.operator_names`.

`map_agg` was rebuilt without a full rebuild: the full one-pass build of `map_agg_next`
(`../pur2024-statewide/map_agg_next_onescan.sql`) stopped when the database restarted during the build. Instead, the
1,577 map cells that hold placed District 12 rows were recomputed from `public.applications` with the same expressions
as `supabase/map_aggregate.sql`, and every other cell was copied unchanged from the live `map_agg` into `map_agg_next`,
which was then swapped in as in `build/backfill_pur_method.py --refresh-map`. The recomputation was checked on the 2
cells that already existed by recomputing them without the District 12 rows: every column matched the live cell.
Cells outside the 1,577 were identical before and after. `juris_agg` and `app_samples` were refreshed afterwards.

| | before | after |
|---|---|---|
| `map_totals` mapped applications | 19,993,356 | 20,011,269 (+17,913) |
| `map_totals` cells | 42,090 | 43,665 (+1,575) |
| `map_totals` lb | 951,903,033 | 951,953,986 (+50,953) |
| Orange County cells in `map_agg` | 148 | 1,723 |
| `map_agg.n_approx` (all cells) | 5,710 | 10,952 (+5,242) |

1,577 cells hold District 12 rows: 1,575 new cells and 2 existing Orange County cells that gained rows. The 17,913 placed
rows carry 50,952.9 lb; the 76 unplaced rows (178.7 lb) are stored without a map point. `CELLS_KEY` in `index.html` was
bumped from `v22-pur2025` to `v23-caltrans-d12` because the mapped cells changed.

## Confidence
- High: row parsing (product lines match the PDF text count; work orders unique), dates, products and Caltrans' lb figures.
- Medium: active-ingredient labels for the 13 parts matched by product name.
- Medium to low: locations. 12,671 rows are midpoint placements over 5 miles or less; 5,242 are low-confidence
  (long range, mixed prefix, prefix mismatch, snapped). The 51 I-605 county-line rows are labeled Orange by roadway code.
