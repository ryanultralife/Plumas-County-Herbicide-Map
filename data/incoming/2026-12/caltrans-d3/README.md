# Caltrans District 3 chemical usage, work orders 2020-01-01 to 2026-12-06 (CPRA R056711)

Source: Caltrans District 3 "Chemical Usage Report", the response to public-records request R056711
(225-page PDF, 3,577 work orders, 10,033 product/quantity lines). The PDF itself is not in the repo;
the normalizer takes its path as an argument. **Staged only, nothing is loaded.** Loading waits for the
database IO budget and the owner's review of this PR.

`python build/normalize_caltrans_d3.py <path-to-pdf>` rewrites everything in this folder
(one request to Caltrans' public SHN_Postmiles service on first run, cached under `data/raw/caltrans/`).

| file | what |
|---|---|
| `caltrans-d3-2020-2026.csv` | 10,033 rows in the `applications` staging schema (`COLS` of `build/ingest_pur_statewide.py`) |
| `caltrans-d3-placement.csv` | sidecar keyed by `app_id`: postmile range as printed, mid postmile, placement method and confidence, product amount in ounces as printed, Caltrans' own lbs-AI figure, vegetation-control reason code |
| `part_ai_map.csv` | Caltrans part number -> product label -> active ingredient(s) from the CDPR product registry (how matched is in `match`) |
| `caltrans-d3-operator.csv` | one `operator_names` row so the map shows "CALTRANS DISTRICT 3" for owner `CALTRANS-D3` |
| `normalize_summary.json` | counts, parse checks, placement stats |

## Row grain and fields
- One row per product quantity line (a work order that tank-mixes three products is three rows; 106 product lines
  carry a second quantity row and become two rows). `app_id = cpra:caltrans-d3:<work order>:<part>:<n>`.
- `source` = `cpra-caltrans-d3`, `owner` = `CALTRANS-D3`, `land_type` = `roadside`, `status` = `completed`,
  `date` = the work-order date printed on the product line, `activity` = the EFIS activity code as printed,
  `project` = `Caltrans work order <no>`, `method` blank (the report does not say how it was applied).
- `acres` = the work order's treated acres, put on the first row of each work order only so acres are not
  multiplied by the number of products.
- The report's free-text comment column is not copied (it names staff). Nothing in these files names a person.

## Dates and counts
| year | rows | lb AI (Caltrans figure, products with an AI) |
|---|---|---|
| 2020 | 1,884 | 33,969 |
| 2021 | 1,675 | 38,746 |
| 2022 | 1,629 | 49,845 |
| 2023 | 1,429 | 38,069 |
| 2024 | 1,198 | 34,481 |
| 2025 | 1,150 | 29,137 |
| 2026 (to Dec 6) | 1,068 | 29,609 |

Counties (rows): Sacramento 2,887, Butte 1,756, Sutter 997, Yolo 910, Colusa 743, Placer 698, Yuba 604,
Nevada 603, Glenn 516, El Dorado 319. Sierra County has none. County is the county the postmile was placed in;
for the 731 unplaced rows it is the first county in the road's code.
Every work order has at least one product line (no labor-only rows). Parse failures: 0 (checks in the summary).

## Placement ("roadside segment, approximate")
Caltrans' SHN_Postmiles polylines carry the postmile as the M value. Each work order's from/to postmile
(with its prefix R, T, M, L, D, C) is mapped to the county/route/prefix segment and the point at the **midpoint
of the postmile range** is interpolated (average of the two carriageways). When the two ends have different
prefixes the two end points are averaged. A postmile within 0.1 mi of a segment end is snapped to it.
Nothing is geocoded from text.

| `confidence` in the sidecar | rows |
|---|---|
| `approx-segment-midpoint` (range 5 postmile miles or less) | 3,307 |
| `approx-segment-midpoint+county-ambiguous` (two-county road, both counties cover the postmile; first county kept) | 285 |
| `low-mixed-prefix` (ends on different prefixes) | 469 |
| `low-long-range-midpoint` (range over 5 miles; a single point stands for a long stretch) | 5,241 |
| unplaced: no postmile (maintenance yards, park-and-rides, rest areas) | 91 |
| unplaced: postmile not on the SHN layer (gaps, or a prefix the layer lacks) | 640 |

9,302 of 10,033 rows (92.7%) are placed. Unplaced rows keep blank lat/lon and are loaded without a map point.
The point is one location for a whole stretch of road, so it is useful for a county/corridor view, not for
"was this spot sprayed". The map should say so wherever these rows are shown.

**Decision (owner, on #77): these rows stay on the map**, drawn as "location approximate" and not hidden.
The flag travels as `applications.loc_quality` (new nullable text column) -> `map_agg.n_approx` (rows in the cell with
`loc_quality like 'low-%'`) -> `index.html`. Values written for this load are the sidecar `confidence` of each placed row;
the `low-` ones are `low-long-range-midpoint` (5,241 rows) and `low-mixed-prefix` (469), 5,710 rows in all. The
`approx-segment-midpoint` rows (range 5 miles or less) are written too but are not drawn as approximate.
A map cell is drawn as a dashed hollow ring with a "Location approximate" tooltip when at least half of its rows are
approximate; any cell with at least one such row gets a "Location approximate" line in its popup. The map key explains the ring.

## Amounts
- `amount` = the pounds of active ingredient **Caltrans reports** on that line (unit `lbs`); this script computes no
  pounds. The product amount as printed (ounces, `product_amount`/`product_unit`) is in the sidecar.
- Adjuvants, spreaders and drift retardants have no active ingredient, so `amount` and `active_ingredient` stay blank
  (same rule as `normalize_pur2024.py`); Caltrans' figure for them is a product weight, kept only in
  `lbs_ai_reported`. 2,160 rows; 7,873 rows carry an amount, 253,856 lb AI (Caltrans reports 293,262 lb across all lines).
- Active ingredient comes from the CDPR product registry (`part_ai_map.csv`). A product with several AIs is
  labeled with the largest-percent one, the rest are in `ai_all`; Caltrans' lb figure is for the whole product.
- Lbs per ounce differs between lines of the same part by more than 5% for 7 parts (summary key
  `lbs_per_oz_spread_over_5pct`); the printed figure is kept as is.

## Overlap with data already on the map (checked on the aggregates only)
In the 11 District 3 counties `map_agg` holds sources `pur` and `facts` only; no `cpra-*` source, no Caltrans
operator name (only El Dorado County DOT and Caltrans District 6) and no `3400047` permit suffix among the top owners.
`roadside` land type is 15 rows (Butte 2025, Nevada 2026, none Caltrans). Caltrans may also report to counties
through CDPR PUR, so some 2020-2024 work could appear a second time there; `applications` was not scanned to
check. Before loading, run the owner-suffix check once against the `pur` rows for these counties.

## Load later (not now)
**Apply order: migration, load, flag, rebuild, swap.** These SQL files are kept in `sql/` in this folder, not in `supabase/migrations`, so that merging this PR cannot run them against the database. Nothing below has been run; `data/incoming/2026-12/caltrans-d3/sql/20261208000000_applications_loc_quality.sql`
and `20261208000100_map_agg_n_approx_swap.sql` are in the repo but **not yet applied**.
0. Run the owner-suffix overlap check above against the `pur` rows for the 11 counties and report it before writing anything.
1. Owner review and merge of this PR.
2. Apply `data/incoming/2026-12/caltrans-d3/sql/20261208000000_applications_loc_quality.sql` (adds the nullable `loc_quality` column; no rewrite).
3. `python build/normalize_caltrans_d3.py <pdf>` (or use the committed CSV), then
   `python data/incoming/2026-12/pur2024-statewide/gen_sql_batches.py caltrans-d3-2020-2026.csv <outdir> caltrans`.
4. Staging, batches, then the insert (`on conflict (app_id) do nothing`) as in `../pur2024-statewide`.
5. Write the flag: `python gen_loc_quality_sql.py <outdir2>` (this folder) and run the batch(es). It updates by primary key
   (`app_id`), so there is no table scan, and it is safe to repeat. Do this before the rebuild, or the new cells show 0 approximate rows.
6. Insert `caltrans-d3-operator.csv` into `operator_names`; `build/gen_operator_coverage.py`.
7. Build `map_agg_next` once with `../pur2024-statewide/map_agg_next_onescan.sql` (now also emits `n_approx`; same output as
   `supabase/map_aggregate.sql`), then apply `data/incoming/2026-12/caltrans-d3/sql/20261208000100_map_agg_n_approx_swap.sql` (it refuses to run if
   `map_agg_next` lacks `n_approx`). Refresh `juris_agg` and `app_samples`, add an `ingest_log.json` entry.
8. `CELLS_KEY` is already `map_agg:v21-approx:n,lbs,acres,c,ai,src,owners,meth,n_approx` (set by the PR that added the flag); bump it again
   only if the data changes after that. Until step 7 the page asks for `n_approx`, gets an error, and falls back to the previous column
   set (`v20-pur2022`), so the map keeps working with no approximate styling.
