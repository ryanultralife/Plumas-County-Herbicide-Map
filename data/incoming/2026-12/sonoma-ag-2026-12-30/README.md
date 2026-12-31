# Sonoma County Agricultural Commissioner use reports, 2026

Prepared December 30, 2026 for the December 31 data batch. Nothing in this folder has been loaded.
County request 26-1369, tracker `ca-sonoma-ag-pesticide-use-roster`.

The county files stay outside git, in the December 30 release. Row files and the load inputs stay in the git-ignored `data/raw/county-pur/sonoma/`. The load SQL carries owner ids, so it is written outside the repo.

No committed file here holds an operator, permittee, license or applicator name, a permit number, a license number or a site id.

## Files

- `normalize_sonoma_ag.py` reads `PURs 2026.xlsx` and `MSPURs 2026.xlsx` and writes the 2026 rows, the monthly summary and the decision counts.
- `late_filed_sonoma.py` applies the Madera late-filing tests to the 2020-2025 permit reports.
- `make_load_sql.py` writes the guarded insert batches, the checks and the undo SQL outside git.
- `test_rates.py` applies the conversion rates to state Sonoma records and writes `rate-test.json`.
- `build_card_and_outliers.py` writes `card_data.json` and `outliers_for_county.md`.
- `normalize_summary.json`, `line-decisions.json`, `sonoma-2026-monthly-summary.json`, `amount-withheld.csv`, `card_data.json`, `outliers_for_county.md`.

## 2026 permit use reports

`PURs 2026.xlsx` has 68,429 lines. The totals and the main load count accepted reports only. Accepted permit use reports cover January 1 to November 24, 2026. Reported volume drops sharply after July, so the later months are probably incomplete.

| Decision | Lines | Treatment |
| --- | ---: | --- |
| Accepted | 64,596 | Main load |
| OK/SUB, OK/CTY or OK/DPR, no accepted report for the same operator and period | 984 | Held in staging, outside totals and map |
| REJ/DPR, no accepted report for the same operator and period | 684 | Held in staging, outside totals and map |
| Accepted repeat that differs only by commodity | 78 | Main load, counted as reported |
| Superseded by an accepted report | 507 | Not loaded |
| Duplicate resubmission | 623 | Not loaded |
| Same document entered again | 3 | Not loaded |
| Draft | 708 | Not loaded |
| Incomplete or error | 246 | Not loaded |

Accepted headline: 64,674 rows, 2,404,337.56 lb of active ingredient. 47,437 rows have pounds and 17,237 do not: 16,932 adjuvant-only, 267 with no conversion rate, 7 with inconsistent observed rates, and 31 whose amount is withheld. Every accepted row is on the centroid of its reported section, labeled `section-centroid`.

| Accepted group included in the headline | Rows | Pounds |
| --- | ---: | ---: |
| Accepted | 64,596 | 2,404,335.67 |
| Accepted reports matching another accepted report except for the crop or site | 78 | 1.89 |

These 78 reports are counted as reported.

| Held outside the headline, in `staging.pending_applications` | Status reason | Rows | Pounds | Rows without pounds |
| --- | --- | ---: | ---: | ---: |
| Not yet accepted | `sonoma_2026_not_yet_accepted` | 984 | 12,737.67 | 177 |
| Rejected, no accepted replacement | `sonoma_2026_rejected_no_accepted_report` | 684 | 5,667.97 | 230 |

A sample of the OK/SUB lines and the REJ/DPR lines was read line by line. Each sampled line has a date, a section, a product, a quantity and a unit, like an accepted line.

## Repeats

Accepted lines were grouped by permit, site, date, registration, quantity and treated area, using report ids, line numbers, times and entry dates.

- 1,235 extra accepted lines differ in document or time. They are treated as separate applications and kept.
- 84 accepted lines are identical except for the start, end or entry time. They are kept as separate timed applications.
- 3 lines repeat the same document with the same times and differ only by the entry timestamp. They are dropped as duplicates.
- 78 lines are accepted reports that match another accepted report except for the crop or site, for example parsley and arugula. They are counted as reported.

The earlier overlap check counted 820 repeated accepted lines. That count used a different duplicate key, and this pass did not reproduce it exactly. The classes above are the ones used for loading.

## Pounds

Pounds are the sum of every active ingredient. Adjuvant-only rows stay blank. Product weight is not used.

Rates come from the repo `dpr-ai-rates.csv` tables where those tables have the registration and unit. Where they do not, the median all-ingredient rate seen for the same registration and unit in Sonoma CDPR PUR is used, labeled `cdpr2025_sonoma_observed` or `cdpr2020_2024_sonoma_observed`. These are product-composition rates of the same kind as the Madera rates. 6,104 accepted rows use them. Another 7 accepted rows are blank because their observed rates are inconsistent, and 267 accepted rows have no rate and stay blank.

The named ingredient is the heaviest active ingredient for the registration, taken from the state product chemistry table and state use records. Every prepared row with pounds has an ingredient, including the late-filed rows and monthly summaries.

### Rate test

All rates were applied to the state 2025 Sonoma records, as for Madera. Details are in `rate-test.json`.

| State 2025 records | Rows | Calculated lb | State lb | Difference lb |
| --- | ---: | ---: | ---: | ---: |
| All converted, repo and observed | 70,548 | 2,429,867.29 | 2,429,866.18 | +1.11 |
| Repo rates | 59,849 | 2,235,854.52 | 2,235,853.00 | +1.52 |
| Observed rates only | 10,699 | 194,012.77 | 194,013.18 | -0.41 |
| All state records, including blanked and no-amount rows | 94,625 | 2,429,867.29 | 2,429,888.21 | -20.91 |

Most observed 2025 rates were derived from these same records. The fallback rates from 2020-2024, applied to 17,742 state records from those years, give 581,262.81 lb against 581,262.78 lb in the state data.

An observed rate is blanked when any state observation for the same registration and unit differs from its median by more than 5%. Of 2,142 observed pairs, 14 were blanked. No replacement amount is estimated.

| Registration | Unit | Product | Minimum | Median | Maximum | 2026 application rows | 2026 monthly summary rows |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 100-1306-ZA | ML | OPTIGARD FLEX LIQUID | 0.00100465 | 0.00266233 | 0.00432 | 0 | 0 |
| 1021-1199-AA | GA | PYROCIDE FOGGING FORMULA 7067 FOR ULV MOSQUITO ADULTICIDING | 2.1 | 7.38033 | 7.38066 | 0 | 0 |
| 1021-1815-AA | OZ | EVERCIDE ESFENVALERATE 6.4% CS | 0.00424533 | 0.00425422 | 0.016 | 0 | 1 |
| 2724-304-AA-50809 | OZ | ZOECON GENCOR 5E | 0.0394857 | 0.0395076 | 0.0421154 | 0 | 0 |
| 275-18-AA | LB | DIPEL BIOLOGICAL INSECTICIDE WETTABLE POWDER | 0.032 | 0.032 | 0.237 | 0 | 0 |
| 279-3177-ZC | ML | BASELINE INSECTICIDE | 0.0003744 | 0.00053352 | 0.000533988 | 0 | 0 |
| 36029-24-AA | GR | GOPHER GETTER TYPE 2 BAIT BY WILCO | 1.1e-07 | 1.1e-07 | 1.16667e-07 | 0 | 0 |
| 524-537-ZA | OZ | ROUNDUP WEATHERMAX HERBICIDE | 0.0305 | 0.0431117 | 0.0431117 | 1 | 0 |
| 53575-54-AA | PT | ISOMATE VMB | 0 | 0.905618 | 0.906178 | 0 | 0 |
| 56336-57-AA | OZ | CHECKMATE VMB-XL | 0.00538101 | 0.00538125 | 0.00577137 | 0 | 0 |
| 56336-82-AA | OZ | CELADA VMB 180 | 0.00603575 | 0.0060361 | 0.00635635 | 6 | 0 |
| 62577-15-AA-89459 | GR | ECOPCO WP-X WATER SOLUBLE POUCHES | 0.000132813 | 0.000185516 | 0.000354167 | 0 | 0 |
| 8033-114-AA-279 | OZ | ENDZONE INSECTICIDE STICKER | 0.0022 | 0.00275 | 0.0055 | 0 | 0 |
| 8033-36-AA-70506 | GR | ASSAIL 30SG INSECTICIDE | 0.0006 | 0.00065 | 0.0007 | 0 | 0 |

Rates above are lb of active ingredient per unit. No late-filed pending row uses a blanked pair.

The repo tables were also compared with Sonoma state records. 55 of 1,689 repo pairs have a Sonoma observation more than 5% from the median; most are non-agricultural products. Only two appear in the Sonoma 2026 or late-filed application rows: Pyganic Crop Protection EC 1.4 II (1021-1771-AA, OZ) and Dipel Pro DF (73049-39-ZA, OZ). Repo rates were kept unchanged. The pairs are listed in `rate-test.json`.

## Amounts to check

The screen lists a line when its product per acre is at least 20 times the median for the same registration and unit in the county's accepted 2025 permit reports. Units were checked first. No amount was changed or dropped.

- 35 lines stay in the data as reported, and their pounds are withheld. They are listed in `outliers_for_county.md`. Of these, 31 are accepted reports in the headline (29,777.38 lb withheld), and 4 are rejected reports held outside the headline (7,297.99 lb withheld). None are in the not-yet-accepted group.
- 10 lines report 0.1 acre or less. The amount itself is small, so the pounds are retained in their own group: 2 on accepted reports and 8 on rejected reports held outside the headline. They are listed as treated-area questions.
- Sulfur dust, 10,191 lb on 430 acres, sheet row 52489, is about 23.7 lb per acre. That is in line with the other sulfur dust reports, so it stays in the totals.

PureSpray Green 340 gallons on 4.84 acres and Roundup PowerMax 3 248.64 gallons on 5.18 acres are in the withheld set. For the Roundup line, and for three Surmise 5 lines and one Cayuse Plus line, reading the gallons as fluid ounces would put the rate near the 2025 median. The reported unit was not changed.

## Monthly summaries

`MSPURs 2026.xlsx` has 13,057 lines, covering January through December 2026. December has 23 lines.

Accepted summaries: 11,139 rows, 90,815.58 lb, January through November. These are a countywide summary only. They are never placed as points and never added to application totals or map totals.

Not yet accepted, with no accepted summary for the same operator and month: 1,031 rows, 9,307.08 lb, January through December. They are kept separate and are not included in any total.

Left out: 116 draft, 15 incomplete or error, 13 superseded, 740 zero-use, and 3 manufacturing-use rows. The manufacturing-use rows are accepted and are screened out by the CDPR 2023 product flag.

## Late-filed 2020-2025 reports

Of the accepted county lines that do not match CDPR, 429 qualify as late-filed under the Madera tests: no line of the document matched, the permit had no CDPR rows that month, the report was filed more than 150 days after the application, and no nearby CDPR rows could be the same use. They total 11,846.65 lb, all on section centroids: 2020 67, 2021 77, 2022 99, 2023 90, 2024 96. They are written for `staging.pending_applications` as `cpra-sonoma-ag-late-filed`, batch `sonoma-ag-2026-12-30`, and are not inserted into `public.applications`.

Held, not in the pending SQL:

- permit has CDPR rows that month: 114
- filed within 150 days: 196
- document partly in CDPR: 41
- nearby CDPR rows: 12

## Load

The CDPR input directory must also contain `CHEMICAL_2023.txt` and `PROD_CHEM_2023.txt`, copied from the CDPR 2023 lookup tables, for active-ingredient names.

Accepted 2026 rows are a new source, `cpra-sonoma-ag`, in `public.applications`. The 1,668 other 2026 rows go to `staging.pending_applications` as `cpra-sonoma-ag-held`, with a separate `hold_reason` for each group. The 429 late-filed rows go to the same staging table as `cpra-sonoma-ag-late-filed`. Neither staged source is counted in totals or shown on the map.

| File | Expected rows |
| --- | ---: |
| `sonoma_main_001.sql` | 8,840 |
| `sonoma_main_002.sql` | 8,758 |
| `sonoma_main_003.sql` | 8,751 |
| `sonoma_main_004.sql` | 8,680 |
| `sonoma_main_005.sql` | 8,664 |
| `sonoma_main_006.sql` | 8,485 |
| `sonoma_main_007.sql` | 8,695 |
| `sonoma_main_008.sql` | 3,801 |
| `sonoma_2026_held.sql` | 1,668 |
| `sonoma_late_filed.sql` | 429 |

Each load file is one transaction. It stops without changing anything if it is run again or if any of its app ids already exist, and it checks the row count and pounds before committing. No existing row is changed and no aggregate is rebuilt. `sonoma_checks.sql` is read-only and raises an error if the loaded groups differ from the expected counts or pounds.

`owner` is `49` plus the two-digit year plus the permit, as in CDPR. Those ids are only in the git-ignored load input and in the SQL written outside the repo.

`sonoma_undo.sql` deletes only `source = 'cpra-sonoma-ag'` for 2026 and this batch's held and late-filed staging rows. It stops if none of those rows remain or if their counts are unexpected.

These 2026 rows are replaced when the state publishes 2026 pesticide use.

The log entry waits for the map rebuild that picks these rows up.

**Confidence: high** for the accepted 2026 lines and the section placement. **Moderate** for the commodity repeats and the late-filed lines. **High** for pounds converted with tested rates; the observed pairs with inconsistent rates are blank.
