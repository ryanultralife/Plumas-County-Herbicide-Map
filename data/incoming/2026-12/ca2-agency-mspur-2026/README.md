# Agency monthly pesticide use summaries, CA-2 batch (loaded 2026-12-28)

486 rows with 34,967.694 lb of active ingredient were inserted into `public.applications` from the agency use
reports below. Every inserted row is one product line. None has a usable site or section, so all are
`loc_quality = unmapped-countywide` with no coordinates and no county centroid is invented. `map_agg`,
`juris_agg` and `app_samples` hold only mapped rows, so they were not refreshed and `CELLS_KEY` stays at v31.

Raw releases stay outside git.

## Files

- `sources.py` reads the cleaned releases in the neighbouring folders into one line shape.
- `normalize_ca2_mspur.py` writes `ca2-inserted-rows.csv`, `ca2-operator-names.csv` and `normalize_summary.json`.
- `pur-line-matches.csv` lists each source line that matches a CDPR PUR line on permit or contractor, report month, registration number and quantity. Each CDPR line is used once per release.
- `dpr-ai-rates.csv` holds the CDPR pounds of all active ingredients per unit of product. Multi-ingredient rates were scaled from the earlier main-ingredient rate by the PUR 2024 `PROD_CHEM` percents. Five registration numbers written without a suffix use the suffixed CDPR registration named in `basis`.
- `contractor_use.sql` is the definition of the private contractor table only.
- New cleaned inputs: `../kings-pw/kings-pw-mspur-2021-2026.csv` (163 lines), `../rcfcwcd/rcfcwcd-mspur-2020-2026.csv` (362 lines from 77 monthly report PDFs) and `../san-benito-cwd/sbcwd-completion-notice-2026-03-20.csv` (6 lines transcribed from a scanned contractor completion notice).

## Results

| Item | County | Source | Lines | In CDPR PUR | Inserted | lb AI | Other skips |
|---|---|---|---:|---:|---:|---:|---|
| amador-pw-roadside | Amador | `cpra-amador-pw` | 52 | 44 | 8 | 1,024.13 |  |
| kings-pw-herbicide | Kings | `cpra-kings-pw` | 163 | 136 | 27 | 335.74 |  |
| sac-dot-roadside | Sacramento | `cpra-sac-dot` | 391 | 330 | 60 | 4,888.04 | 1 probable duplicate |
| sd-dpw-roadside | San Diego | `cpra-sd-dpw` | 364 | 313 | 51 | 4,327.97 |  |
| shasta-ag | Shasta | `cpra-shasta-ag` | 288 | 243 | 30 | 56.19 | 15 overlaps cpra shasta ag dpw |
| shasta-rss | Shasta | `cpra-shasta-redding-spray` | 56 | 44 | 12 | 539.60 |  |
| midpen-herbicide | Santa Clara | `cpra-midpen` | 19 | 3 | 5 | 33.35 | 8 zero use, 3 in cpra san mateo ag |
| sac-dwr-drainage | Sacramento | `cpra-sac-dwr` | 193 | 148 | 39 | 534.33 | 6 zero use |
| butte-pw-roadside | Butte | `cpra-butte-pw` | 110 | 98 | 9 | 1,483.93 | 3 draft |
| glenn-pw-roadside | Glenn | `cpra-glenn-pw` | 92 | 68 | 20 | 1,730.80 | 4 draft |
| mariposa-pw-roadside | Mariposa | `cpra-mariposa-pw` | 16 | 0 | 16 | 985.97 |  |
| paradise-roadside | Butte | `cpra-paradise-pw` | 7 | 0 | 7 | 1,010.91 |  |
| rcfcwcd-herbicide | Riverside | `cpra-rcfcwcd` | 362 | 345 | 17 | 4,698.27 |  |
| sj-pw-roadside | San Joaquin | `cpra-sj-pw` | 87 | 67 | 15 | 0.0031 | 5 rejected |
| stanislaus-pw-roadside | Stanislaus | `cpra-stanislaus-pw` | 283 | 172 | 111 | 8,637.73 |  |
| yuba-water-herbicide | Yuba | `cpra-yuba-water` | 57 | 28 | 19 | 727.48 | 10 left for nevada county |
| yolo-ag-roadside | Yolo | `cpra-yolo-ag` | 71 | 35 | 35 | 3,880.11 | 1 cross file duplicate |
| sbcwd-canal-herbicide | San Benito | `cpra-sbcwd` | 6 | 0 | 5 | 73.15 | 1 no registration fertilizer |

## Conventions

- `app_id` is `source:YYYY-MM:document:line`, so a rerun produces the same ids.
- Months are dated on the first of the month, as CDPR dates monthly summaries. The San Benito notice keeps its own date.
- Pounds follow the statewide CDPR loads: the sum of every active ingredient, with the heaviest ingredient kept as the name. Adjuvants (150 rows) have no ingredient and no amount. Inert, zero-use, rejected and draft lines are dropped. Live totals are being restated; the loaded rows still carry the earlier main-ingredient pounds. CDPR overlap matching uses permit or contractor, month, registration number and product quantity, not pounds, so the pound-rule change does not change which lines match. `101563-168-AA` is absent from the PUR 2024 product file, so that rate stays at the earlier main-ingredient value.
- Monthly summaries record no application method, so method is blank. The San Benito notice records Ground.
- `reported_applications` and the product quantity are kept in the CSV only.
- 20 operator names were added where the operator id had none; existing names were left as they were. The inserted ids are recorded privately so the load can be undone.

## Item notes

- Mariposa: the two copies of the January 2026 report were loaded once.
- Midpen: the San Mateo lines already in `cpra-san-mateo-ag` were skipped.
- Paradise: the contractor is an individual, so the public owner names only the town department. A spreader noted only in a report comment was not added.
- Riverside flood control: WEB233815415 is headed October 2022 but was filed for October 2023 and matches CDPR October 2023. Daily task pages that break down the same totals, and the annual aquatic reports, were not loaded.
- Sacramento DOT: WEB264316092, a second March 2026 report repeating the April 2026 quantity and application count, was skipped as a probable duplicate. The 2024 lines for the water resources permit that appear in both Sacramento files are matched to the same CDPR lines.
- San Benito: the 2020-2024 workbook lines are already CDPR rows. The unregistered fertilizer line on the 2026 notice was left out, matching how CDPR records the June 2025 notice. The notice gives a varied location on a site not among the district's permit sites, so it is unmapped. Ten lines from the July and November 2025 notices had no CDPR match and were held for review instead of loaded.
- San Joaquin: eleven accepted October-December 2021 rodent-bait lines have no CDPR line for the permit and were added.
- Shasta: 15 2026 Department of Agriculture monthly lines cover the same month and product as the loaded Public Works spray log and were skipped. Redding Spray Service lines for 2022-2025 were matched to CDPR lines.
- Stanislaus: the 57 2025 lines exist in the CDPR 2025 release but were not loaded for Stanislaus. Each cites its CDPR id in `project`. Skip or replace these rows if CDPR 2025 is loaded for Stanislaus later.
- Yolo: the 35 monthly summary export lines match CDPR. The scanned PUR-form lines fill months CDPR lacks; one January 2021 Reign line repeated by the export was skipped. From the right-of-way workbook only the December 2021 Esplanade EZ line is new. Two 2022 lines use the June date on the PUR form rather than the workbook's January date.
- Yuba Water: the 10 Nevada County 2026 lines are left for the Nevada County agriculture workbook load. That load and the Yolo County agriculture load should skip any line already present under these `cpra-` sources for the same permit, month and product.

## Contractor details

Contractor names, license numbers and types for these releases are stored in `staging.contractor_use`, which has
row-level security on, no policies and no public grants. 109 rows cover both new lines and lines already in CDPR
PUR; 99 link to a `public.applications` `app_id`. No addresses are stored and no contractor table contents are
committed.

## Still open

Scanned timecards in Glenn, activity packets in Paradise, spray logs in Sacramento Water Resources and spray
sheets in San Joaquin remain to be transcribed. The San Diego daily treatment forms describe the same use as the
monthly summaries and are for later placement only. `data/county_summary.json` was not rebuilt in this change.
