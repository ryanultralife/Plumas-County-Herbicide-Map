# Madera County Agricultural Commissioner use reports, 2022-2026 (loaded 2026-12-29)

100,431 2026 use rows with 6,574,599.22 lb of active ingredient were inserted into `public.applications` as
`cpra-madera-ag`. 833 late-filed 2022-2025 rows are held in `staging.pending_applications` as
`cpra-madera-ag-late-filed` under `batch = 'madera-ag-2026-12-29'`.

| Group | Where | Rows | Section location | Unmapped | lb AI |
|---|---|---:|---:|---:|---:|
| 2026 permit use reports | `public.applications` | 92,274 | 92,274 | 0 | 6,351,326.04 |
| 2026 monthly summaries | `public.applications` | 8,157 | 0 | 8,157 | 223,273.18 |
| Late-filed 2022-2025 | `staging.pending_applications` | 833 | 752 | 81 | 17,261.39 |

No existing application row was changed. `map_agg`, `juris_agg` and `app_samples` were not refreshed and
`CELLS_KEY` is unchanged, so `map_totals()` stays at 43,933 cells, 20,041,309 rows and 952,227,036 lb. The 92,274
located rows join the map at the rebuild that follows the statewide repair. Until then the earlier Madera years sit
on the old approximate section points, a median 4.8 km from the CDPR centroids used here. This load has no
`data/ingest_log.json` entry yet; it is logged when that rebuild puts the rows on the map.

The statewide repair covers CDPR PUR rows for 2020-2025 and earlier county sources, and each apply or undo step is
limited to one source and year, so these rows under their own source are outside it. The public map reads only the
materialized views, and no public view or function returns coordinates from `public.applications`.

Tracker id: `ca-madera-ag-pesticide-use-roster`. The county sent no 2020 or 2021 workbooks. Raw releases stay
outside git.

## Files

- `madera-input-lines.csv.gz`: the selected lines. `source_row` is the row number in that workbook's data sheet. Only WEB and 8-digit document numbers are kept. License numbers, addresses, submitter names, site names and free text are left out.
- `normalize_madera_ag.py` writes `madera-inserted-rows.csv` and `madera-pending-rows.csv` to the git-ignored `data/raw/county-pur/madera/` and writes `normalize_summary.json`.
- `load_records.py` writes SQL batches that insert the 2026 rows, replace this batch's staging rows and add operator names.
- `line-decisions.json` accounts for every one of the 505,267 lines.
- `dpr-ai-rates.csv`, `site-codes.csv` and `amount-withheld.csv` are described below.

Source checksums (sha256) as received:

| Workbook | Bytes | sha256 |
|---|---:|---|
| 2022 Madera County MonthySummaryResults.xlsx | 1,603,643 | b63b33daa5c201655063445c39ea845ae380dbd8076465e9aa2a06945e50d293 |
| 2022 Madera County PURs.xlsx | 23,117,759 | c7ce717af32376e74948bf42d5c3bd0741e86e839a5c68e567e8a80f6f77f9a7 |
| 2023 Madera County MonthySummaryResults.xlsx | 1,607,059 | 88268aaba8e11e310788517e6c62d2f57430bb33c9fcf970cae03cd582f6fc42 |
| 2023 Madera County PURs.xlsx | 22,791,327 | d1ae32f1c9c812e3d3c0cae029f2a3d1df6dcfcb2cba421aa93df56fd4b80287 |
| 2024 Madera County MonthySummaryResults.xlsx | 1,744,214 | 841285bc1cd0d6ad61eba5e6aaffb37e9c2af6ac42009eb9abe64b068f05cf6f |
| 2024 Madera County PURs.xlsx | 24,189,008 | 4b570bc4c4bcf46720a79d70d3e391261c46fb92f2a552e46b37a79abcffaeab |
| 2025 Madera County MonthySummaryResults.xlsx | 1,809,382 | 393c9a7a722481f9253eb6625e8a5bc438060612e94f900dbd83b37f846ba5ec |
| 2025 Madera County PURs.xlsx | 25,583,163 | 03f7d8969e03d6d5998f181fdc2d96b6c06c16ef4d8c9ef50696634b101c10b5 |
| 2026 Madera County MonthySummaryResults.xlsx | 1,752,740 | 831783f971a6c8164190f35beb9d99d01c5d65af1a97831173f79f173559f2d4 |
| 2026 Madera County PURs.xlsx | 24,259,493 | 1f45d7728e6b90a4221db1c0c2e0d6baa5aec184e31663bb71380df9bdef7c0c |

## Which lines are loaded or staged

The rules are those of `../ca1-county-ag-2026/README.md`.

- **2026 lines** are new because no CDPR PUR release covers 2026. `public.applications` had no 2026 Madera rows before this load.
- **Report status.** Of the 2026 rows, 97,683 are accepted. 2,182 OK/SUB, 136 OK/DPR and 430 REJ/DPR lines are kept where no accepted report covers the same operator and period; 161 such lines are superseded and skipped. Draft, incomplete, error and zero-use lines are dropped.
- **Pre-2026 lines** were compared with the CDPR PUR rows for Madera County (county code 20) only, one to one on operator (permit or license), month and product, then quantity. 400,371 lines are already in CDPR PUR.
- **Late-filed lines.** 833 lines from 2022-2025 qualified: no line of the document matched, the operator had no CDPR PUR rows that month, the document was filed more than 150 days late, and no nearby CDPR rows could be the same use. A lookup limited to those operator-months found none of them in `public.applications`. 84 other unmatched pre-2026 lines are left out as `pre2026_unresolved`, and 2 unmatched lines with status VLT are left out.
- **Other sources.** The 30 Caltrans 2026 lines are kept, because no Caltrans work orders for Madera are loaded. No Forest Service use was found in the release. The 12 River Partners 2026 lines are the same reports as the unloaded `../madera-mcfcwca/` release, so that release should not be loaded separately.

## Conventions

- `app_id` is `source:YYYY-MM:file-tag:source_row`.
- `owner` is `20[yy][permit]` as in CDPR PUR. Permittee names are not copied from the workbooks. 574 of the 618 new 2026 permit ids were given the name already on file for the same permit; no existing name was changed. License-only operators carry their business name, and one individual is shown as "Private individual (withheld)".
- `amount` is the sum of all active-ingredient pounds and the named ingredient is the heaviest. 99,056 of the 2026 rows use the CDPR 2025 rate for the same registration and unit. 1,375 rows for 90 registration-unit pairs with no CDPR 2025 use take the rate from the county export's own AI-1 to AI-15 columns (`county_export_ai`). Both use `scraper/pur_pounds.py`. 25,306 adjuvant rows have no ingredient and no amount, including 1,568 Activator 90 rows that the county export weights but CDPR does not.
- Located rows sit on the CDPR centroid of the reported section (`lib.plss_centroid`, 709 sections in 2026). None of those centroids falls in a lake cell. Monthly summaries are `unmapped-countywide`.
- Acres are kept only when the treated area was reported in acres.

## Checks

- CDPR 2025 has 106,893 Madera applications with 6,438,776 lb of active ingredient. For January to July, 2026 has 81,700 rows and 5,813,418 lb against 81,813 applications and 5,572,384 lb in 2025. Sulfur, mineral oil and glyphosate lead in both years.
- All 869 rates shared with `../ca1-county-ag-2026/dpr-ai-rates.csv` agree within 1%. Applied to 76,218 CDPR 2025 Madera applications, the rates give 6,298,081 lb against 6,298,738 lb in CDPR.
- **Manufacturing use.** Products were checked against the manufacturing-use flag (`mfg_ref_sw`) in the CDPR 2020-2024 product tables. Two are flagged. Brandt Organics Umbrella (29 rows) is an adjuvant with no amount. MaxPure Crop 100 (5 REJ/DPR rows, 481.7 lb) was reported as a 0.3 gallon per acre ground spray on pistachios. Both are kept as reported. 21 registrations are not in the 2024 product table, and none of their names suggests a manufacturing-use product.

## Values to review

- One REJ/DPR line (WEB263631123, 2026-05-04) reports 703 gallons of Movento on 150 acres, while the same report has 7.03 gallons of Luna Experience. The amount is withheld and the reported quantity stays in the CSV and in `project`.
- Seven rows (Drexel Suffa Supreme and Tetris SG reported in gallons) keep an ingredient with a blank amount because no rate is available.
- Two accepted July 2026 reports (17471834 and 17471835) each use 24 gallons of Suppress Herbicide EC per acre. The same operator used 1.2 gallons per acre on the same two blocks in March 2026 and 3 in 2025, and the statewide CDPR 2025 median is 1.4. Both amounts are withheld in the same way as the Movento line.
- 2026 counts fall after July. CDPR 2025 shows a similar seasonal drop, though the 2026 months from August on run lower.

## After the repair

The next map rebuild picks up the 2026 rows. Insert the 833 late-filed `insert` rows from
`staging.pending_applications` into `public.applications` with `on conflict (app_id) do nothing` before that
rebuild. Once the rebuild is live, add the Madera entry to `data/ingest_log.json` with `build/log_ingest.py`
(`--county Madera --kind applications --request ca-madera-ag-pesticide-use-roster`). The 2026 rows must be replaced
when 2026 CDPR PUR is published.

**Confidence: high** for the 2026 accepted lines and for the CDPR matching; **moderate** for the late-filed lines and
for the lines that are not yet accepted.
