# Sonoma County Agricultural Commissioner use reports, 2026

Prepared December 30, 2026 for the December 31 data batch. Nothing in this folder has been loaded.
County request 26-1369, tracker `ca-sonoma-ag-pesticide-use-roster`.

The county files stay outside git, in the December 30 release. Row files and the load inputs stay in the git-ignored `data/raw/county-pur/sonoma/`. The load SQL carries owner ids, so it is written outside the repo.

No committed file here holds an operator, permittee, license or applicator name, a permit number, a license number or a site id.

## Files

- `normalize_sonoma_ag.py` reads `PURs 2026.xlsx` and `MSPURs 2026.xlsx` and writes the 2026 rows, the monthly summary and the decision counts.
- `late_filed_sonoma.py` applies the Madera late-filing tests to the 2020-2025 permit reports.
- `make_load_sql.py` writes the guarded insert batches, the checks and the undo SQL outside git.
- `build_card_and_outliers.py` writes `card_data.json` and `outliers_for_county.md`.
- `normalize_summary.json`, `line-decisions.json`, `sonoma-2026-monthly-summary.json`, `amount-withheld.csv`, `card_data.json`, `outliers_for_county.md`.

## 2026 permit use reports

`PURs 2026.xlsx` has 68,429 lines. Application dates run from 2026-01-01 through 2026-12-23.

| Decision | Lines | Treatment |
| --- | ---: | --- |
| Accepted | 64,596 | Loaded |
| OK/SUB, OK/CTY or OK/DPR, no accepted report for the same operator and period | 984 | Loaded, labeled not yet accepted |
| REJ/DPR, no accepted report for the same operator and period | 684 | Loaded, labeled not yet accepted |
| Accepted repeat that differs only by commodity | 78 | Loaded, unsettled |
| Superseded by an accepted report | 507 | Not loaded |
| Duplicate resubmission | 623 | Not loaded |
| Same document entered again | 3 | Not loaded |
| Draft | 708 | Not loaded |
| Incomplete or error | 246 | Not loaded |

Loaded: 66,342 rows, 2,422,755.76 lb of active ingredient. 48,705 rows have pounds and 17,637 do not: 17,290 adjuvant-only, 312 with no conversion rate, and 35 whose amount is withheld. Every loaded row is on the centroid of its reported section, labeled `section-centroid`.

| Status group | Rows | Pounds |
| --- | ---: | ---: |
| Accepted | 64,596 | 2,404,348.23 |
| Not yet accepted | 984 | 12,737.67 |
| Rejected, no accepted report | 684 | 5,667.97 |
| Unsettled commodity repeat | 78 | 1.89 |

The 78 unsettled lines are included. Without them the total is 66,264 rows and 2,422,753.87 lb.

A sample of the OK/SUB lines and the REJ/DPR lines was read line by line. Each sampled line has a date, a section, a product, a quantity and a unit, like an accepted line.

## Repeats

Accepted lines were grouped by permit, site, date, registration, quantity and treated area, using report ids, line numbers, times and entry dates.

- 1,235 extra accepted lines differ in document or time. They are treated as separate applications and kept.
- 84 accepted lines are identical except for the start, end or entry time. They are kept as separate timed applications.
- 3 lines repeat the same document with the same times and differ only by the entry timestamp. They are dropped as duplicates.
- 78 lines differ only by commodity, for example parsley and arugula. They are kept and marked unsettled.

The earlier overlap check counted 820 repeated accepted lines. That count used a different duplicate key, and this pass did not reproduce it exactly. The classes above are the ones used for loading.

## Pounds

Pounds are the sum of every active ingredient. Adjuvant-only rows stay blank. Product weight is not used.

Rates come from the repo `dpr-ai-rates.csv` tables where those tables have the registration and unit. Where they do not, the median all-ingredient rate seen for the same registration and unit in Sonoma CDPR PUR is used, labeled `cdpr2025_sonoma_observed` or `cdpr2020_2024_sonoma_observed`. That fallback is not a repo rate table. It covers 6,491 loaded rows. 312 loaded rows still have no rate and stay blank. If the batch must use repo rate tables only, those 6,491 rows should be blanked before loading.

## Amounts to check

The screen lists a line when its product per acre is at least 20 times the median for the same registration and unit in the county's accepted 2025 permit reports. Units were checked first. No amount was changed or dropped.

- 35 lines stay in the data as reported, and their pounds are left out of the totals: 37,075.36 lb. They are listed in `outliers_for_county.md`.
- 10 lines report 0.1 acre or less. The amount itself is small, so those pounds stay in the totals. They are listed as treated-area questions.
- Sulfur dust, 10,191 lb on 430 acres, sheet row 52489, is about 23.7 lb per acre. That is in line with the other sulfur dust reports, so it stays in the totals.

PureSpray Green 340 gallons on 4.84 acres and Roundup PowerMax 3 248.64 gallons on 5.18 acres are in the withheld set. For the Roundup line, and for three Surmise 5 lines and one Cayuse Plus line, reading the gallons as fluid ounces would put the rate near the 2025 median. The reported unit was not changed.

## Monthly summaries

`MSPURs 2026.xlsx` has 13,057 lines, covering January through December 2026. December has 23 lines.

Accepted summaries: 11,139 rows, 90,815.70 lb, January through November. These are a countywide summary only. They are never placed as points and never added to application totals or map totals.

Not yet accepted, with no accepted summary for the same operator and month: 1,031 rows, 9,307.08 lb, January through December. They are kept separate and are not in the accepted summary.

Left out: 116 draft, 15 incomplete or error, 13 superseded, 740 zero-use, and 3 manufacturing-use rows. The manufacturing-use rows are accepted and are screened out by the CDPR 2023 product flag.

## Late-filed 2020-2025 reports

Of the accepted county lines that do not match CDPR, 429 qualify as late-filed under the Madera tests: no line of the document matched, the permit had no CDPR rows that month, the report was filed more than 150 days after the application, and no nearby CDPR rows could be the same use. They total 11,846.65 lb, all on section centroids: 2020 67, 2021 77, 2022 99, 2023 90, 2024 96. They are written for `staging.pending_applications` as `cpra-sonoma-ag-late-filed`, batch `sonoma-ag-2026-12-30`, and are not inserted into `public.applications`.

Held, not in the pending SQL:

- permit has CDPR rows that month: 114
- filed within 150 days: 196
- document partly in CDPR: 41
- nearby CDPR rows: 12

## Load

The 2026 rows are a new source, `cpra-sonoma-ag`, in `public.applications`. The first batch stops if that source already has rows. Each insert uses `on conflict (app_id) do nothing`. No existing row is changed and no aggregate is rebuilt.

`owner` is `49` plus the two-digit year plus the permit, as in CDPR. Those ids are only in the git-ignored load input and in the SQL written outside the repo.

Undo deletes only `source = 'cpra-sonoma-ag'` for 2026 and this batch's pending rows.

These 2026 rows are replaced when the state publishes 2026 pesticide use.

The log entry waits for the map rebuild that picks these rows up.

**Confidence: high** for the accepted 2026 lines and the section placement. **Moderate** for the not-yet-accepted and rejected lines, the commodity repeats, and the late-filed lines. **Moderate** for pounds that use the Sonoma CDPR observed rates rather than a repo rate table.
