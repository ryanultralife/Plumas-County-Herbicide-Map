# Mariposa County Agricultural Commissioner, request 26-1793

Prepared 2026-12-30 for the 2026-12-31 data PR. **Not loaded.** Tracker id: `ca-mariposa-ag-pesticide-use-roster`.
Raw releases stay outside git.

Two separate groups of accepted 2026 rows are ready for `public.applications`. Do not add them together.

| Kind | Source | Rows | lb active ingredient | Mapped | Unmapped |
|---|---|---:|---:|---:|---:|
| Individual permit use reports (agricultural workbook) | `cpra-mariposa-ag-pur` | 60 | 276.801627 | 60 | 0 |
| Monthly summaries (non-agricultural workbook) | `cpra-mariposa-ag-mspur` | 1,012 | 2,220.619419 | 0 | 1,012 |

The 60 permit use reports are to be stored on 2026-12-31. They will appear on the map only at the later
rebuild. Storing them does not itself change any existing total or aggregate.

## Files

- `mariposa-2026-permit-use-reports-ready.csv` and `mariposa-2026-permit-use-reports_pending_insert.sql`: accepted individual permit use reports.
- `mariposa-2026-monthly-summary-ready.csv` and `mariposa-2026-monthly-summary_pending_insert.sql`: accepted non-agricultural monthly summaries only.
- `mariposa-2026-held-not-accepted.csv`: new 2026 rows that are not yet accepted. They are not loaded and not included in totals.
- `mariposa-2026-held-awaiting-county.csv`: 10 rows held until the county answers questions about units or possibly repeated documents. They are separate from the other not-yet-accepted rows, not loaded and not included in totals.
- `mariposa-permit-use-reports-all-years.csv` (1,120 lines) and `mariposa-monthly-summary-all-product-lines.csv` (7,834 lines): all product lines for review, kept separate by kind. Only rows with `include_in_totals = yes` contribute to a prepared total, and only to the total for their own kind. These files are not load files.
- `mariposa-pca-recommendations-planned.csv` and `mariposa-pca-recommendations_pending_insert.sql`: separate planned use.
- `line-decisions.csv`, `counts-by-year-file.csv` and `normalize_summary.json`: a decision for every workbook row and the resulting counts.
- `dpr-ai-rates.csv`, `odd-values.csv`, `amount-withheld.csv`, `manufacturing-use-screen.csv`, `source-manifest.csv`.
- `agency-questions-draft.md`, `tracker-draft.json`, `ingest-log-draft.json`: drafts; the questions have not been sent and the tracker and log drafts have not been applied.

`source_row` is the Excel row number on the data sheet, including the header as row 1: agricultural workbook,
sheet `PermitUseReport`; non-agricultural workbook, sheet `MonthySummaryResults`.

## Counts by year and file

| Year | File | Rows | Product lines | Matched | New | Undecided | Ready | Held, not accepted | Held, awaiting county |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2019 | ag | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2019 | nonag | 256 | 236 | 0 | 0 | 256 | 0 | 0 | 0 |
| 2020 | ag | 472 | 472 | 472 | 0 | 0 | 0 | 0 | 0 |
| 2020 | nonag | 1316 | 1046 | 1046 | 0 | 270 | 0 | 0 | 0 |
| 2021 | ag | 174 | 174 | 174 | 0 | 0 | 0 | 0 | 0 |
| 2021 | nonag | 1401 | 1047 | 1047 | 0 | 354 | 0 | 0 | 0 |
| 2022 | ag | 156 | 156 | 156 | 0 | 0 | 0 | 0 | 0 |
| 2022 | nonag | 1449 | 1060 | 1060 | 0 | 389 | 0 | 0 | 0 |
| 2023 | ag | 102 | 102 | 102 | 0 | 0 | 0 | 0 | 0 |
| 2023 | nonag | 1525 | 1104 | 1104 | 0 | 421 | 0 | 0 | 0 |
| 2024 | ag | 93 | 93 | 91 | 0 | 2 | 0 | 0 | 0 |
| 2024 | nonag | 1512 | 1081 | 1081 | 0 | 431 | 0 | 0 | 0 |
| 2025 | ag | 62 | 62 | 62 | 0 | 0 | 0 | 0 | 0 |
| 2025 | nonag | 1625 | 1151 | 1149 | 0 | 476 | 0 | 0 | 0 |
| 2026 | ag | 61 | 61 | 0 | 61 | 0 | 60 | 1 | 0 |
| 2026 | nonag | 1483 | 1109 | 16 | 1089 | 378 | 1012 | 71 | 10 |
| Total |  | 11687 | 8954 | 7560 | 1150 | 2977 | 1072 | 72 | 10 |

The totals row counts workbook lines only; it does not combine pounds.

The non-agricultural export was filtered on timestamp, so it includes 256 reports for 2019. Agricultural rows in this
table are counted by Application End Date, the date used to match CDPR. Five agricultural rows (2025; rows 636, 637,
654, 909 and 910) start and end in different months; each matches CDPR on its end date.

The agricultural workbook's filename says MSPUR, but its Search Criteria sheet says Report Type `PUR`. Its rows are
individual permit use reports and are prepared as such.

## Comparison with the database

Read-only comparison covered Mariposa County (county code 22): 9,808 CDPR PUR rows for 2020-2025 and 16 January 2026
Mariposa Public Works rows (`cpra-mariposa-pw`). There were no Mariposa rows in `staging.pending_applications`.

Matching follows `../madera-ag-2026-12-29/README.md`, `../ca1-county-ag-2026/README.md` and
`../ca2-agency-mspur-2026/README.md`: one to one on county, operator permit or license, month and product, then
quantity. Each database row is matched at most once. 41 matches use the same county and permit with an adjacent
permit-year prefix. All 16 loaded Mariposa Public Works rows match this release.

The other 33 Mariposa-named 2026 rows are `cpra-moreno-valley-mariposa`: Mariposa Landscapes, Inc. working for the
City of Moreno Valley in Riverside County. This release has no rows from that contractor and no overlapping month,
product and quantity combination with those rows.

Undecided rows:

- 2,733: no product line; zero-use or empty report.
- 236: 2019 report outside the compared 2020-2026 database coverage.
- 4: possible duplicate within the 2026 release; held in `mariposa-2026-held-awaiting-county.csv` until the county answers.
- 2: same operator, month and product in database, but quantity or one-to-one match differs.
- 2: draft report.

No undecided row is loaded. No pre-2026 row is proposed for loading or for `staging.pending_applications`.
The 2019 rows are outside the requested period; the database has no 2019 CDPR PUR rows for Mariposa. 2019 pounds are
left blank because no 2019 rate was used.

The four possible duplicates are November 2026 lines repeated by the same operator in documents WEB264429614 and
WEB264429673: non-agricultural rows 2797, 5279, 10107 and 10546 repeat rows 2796, 5278, 10100 and 10545. Both documents are OK/SUB.
All eight rows of both documents are in `mariposa-2026-held-awaiting-county.csv` until the county answers. None is loaded. Non-agricultural rows 6075 and 6076 (June 2020) are identical in the county file,
but each matches a separate CDPR row, so both are counted as matched.

## Method

- Individual permit use reports follow the field conventions of `../sonoma-ag-2026-12-30/normalize_sonoma_ag.py`:
  `record_type = permit_use_report` and `project = Permit use report`. `date` is the Application Start Date when
  it falls in the same year, otherwise the Application End Date. The original start and end dates are also kept in the
  CSV. `product` is the name in the county workbook, `method` is the reported application method, and `land_type`
  is classified from the commodity.
- Permit use reports are placed with `lib.plss_centroid` from Meridian, Township, Range and Section.
  All 60 ready permit use reports use the true CDPR section center and are labeled
  `loc_quality = section-centroid`, as in the newer Sonoma preparation. Madera's stored permit use reports use the
  same centroid method but leave `loc_quality` empty. No site name, site location or address is used.
- Monthly summaries have `record_type = monthly_summary`. Dates are the first of the month, `project` starts with
  `MSPUR`, and `method` is blank. All are `unmapped-countywide` with no coordinates.
- The two kinds have separate files and sources. Madera used one source for both and distinguished them by the
  `Permit use report` or `MSPUR` label in `project` and by `pur` or `mspur` in `app_id`. These rows keep both of
  those distinctions and also use separate source keys, because `public.applications` has no `record_type` column.
- Acres are kept only when the treated area was reported in acres.
- `amount` is the sum of all active ingredients in pounds, following `scraper/pur_pounds.py`; `active_ingredient`
  is the heaviest ingredient. 2026 rows use CDPR 2025 rates, preferring rates already in the repository. Earlier
  years use that year's CDPR archive.
- Permit use report rates: 59 CDPR 2025, 1 CDPR 2025 converted from gallons. Monthly summary rates: 1,005 CDPR 2025, 2 CDPR 2025 converted from gallons, 4 CDPR 2025 restated to all active ingredients, 1 CDPR 2024 product table. Where no rate is available, pounds are
  blank. Historical lines without a rate are not loaded.
- Adjuvants with no active ingredient have a blank amount: 7 permit use reports and
  66 monthly summaries.
- Carbon dioxide: 6 ready monthly summaries (non-agricultural 10463-10468) are IGI Carbon Dioxide reported in
  pounds. The existing factor of 0.999 lb per lb is unchanged, giving 42.2577 lb,
  included in the monthly-summary total only.
- Zero-use and no-product lines and the two draft lines are not loaded. Only accepted (ACC) reports are loaded or
  included in totals; all ready rows are ACC/DPR.

## Held: not yet accepted

These new 2026 rows are in `mariposa-2026-held-not-accepted.csv`, outside the load SQL and all totals. Their pounds
below are for reference only.

| Status | Permit use reports | Monthly summaries | Rows | lb active ingredient | Rows without pounds |
|---|---:|---:|---:|---:|---:|
| OK/SUB | 0 | 59 | 59 | 20.921542 | 4 |
| OK/CTY | 1 | 12 | 13 | 9.643027 | 0 |

No accepted report exists for the same operator and month as any of these 72 rows.

Madera differs from this handling. Its committed input for 2026 monthly summaries includes 38 OK/SUB lines
(26.00 lb) and 35 REJ/DPR lines. The database has 8,157 Madera 2026 monthly summaries, the same number as all of its
2026 monthly-summary input lines. Eight other Madera monthly summaries had been skipped as superseded by an accepted
report. Madera had no OK/CTY lines in that input. It allowed submitted but unaccepted reports when no accepted report
covered the same operator and period. The newer Sonoma preparation holds such reports outside totals, as is done here.

## Held: awaiting county answers

The 10 rows below are in `mariposa-2026-held-awaiting-county.csv`, separate from the 72 not-yet-accepted rows above. They are not loaded and are excluded from
every prepared pounds total until the county answers. In `line-decisions.csv` and
`mariposa-monthly-summary-all-product-lines.csv` their `disposition` is `held_awaiting_county`. The `status` column
describes the application record and does not indicate whether a row is ready to load.

| Non-agricultural rows | Reason | Rows | Known lb active ingredient | Rows without pounds |
|---|---|---:|---:|---:|
| 5192 | July 2026, Aquamaster, 1,728 pints: confirm the unit | 1 | unknown | 1 |
| 2688 | April 2026, Fastrac All-Weather Blox, 1,650 ounces: confirm the unit | 1 | unknown | 1 |
| 2796, 2797, 5278, 5279, 10100, 10107, 10545, 10546 | November 2026, every row of documents WEB264429614 and WEB264429673: confirm whether the documents are separate or repeated | 8 | 21.405812 | 0 |

The 21.405812 lb is for reference only. It adds all eight rows, including both copies of each of the four repeated
pairs; each document accounts for half, 10.702906 lb. Four of these eight rows were previously in the
not-yet-accepted file (previously 76 rows, now 72), and four were undecided possible duplicates.
The comparison counts still classify the four possible duplicates as undecided.
These eight remain not yet accepted (OK/SUB), in addition to awaiting the county's answer.

## Manufacturing use

Product lines were checked against `mfg_ref_sw` in the CDPR 2020-2024 product tables. One exact registration is flagged:
non-agricultural row 8651, June 2020, Stabilized Diazinon MG8 (100-524-AA), 352 ounces, 21.922521 lb active
ingredient in CDPR (`pur:2020:4364775`). It is already in the database and is not loaded again.
Some other lines share a base registration with a differently suffixed, flagged revision; their exact registrations
are not flagged. No ready row is flagged.

## Odd values

The values below were checked against the original workbooks. The workbooks contain no formulas, comments or hidden
rows. No negative or zero quantities were found.

| File | Row | Date | Columns | Finding |
|---|---:|---|---|---|
| ag | 354 | 2024-05-21 | Quantity Used; Quantity Units | County workbook says 10 ounces; corresponding CDPR PUR row says 10 gallons |
| ag | 355 | 2024-06-04 | Quantity Used; Quantity Units | County workbook says 10 ounces; corresponding CDPR PUR row says 10 gallons |
| nonag | 2688 | 2026-04-01 | Quantity Used; Quantity Units | 1,650 ounces of rodent bait, far above this operator's other Fastrac reports |
| nonag | 5192 | 2026-07-01 | Quantity Used; Quantity Units | 1,728 pints (216 gallons) across 3 applications is the largest Aquamaster quantity in either workbook |
| nonag | 1234 | 2024-03-01 | Submitted Date | Submitted Date 2023-04-16 precedes the March 2024 use month; Time Stamp Date is 2024-04-16 |
| nonag | 4615 | 2023-06-01 | Submitted Date | Submitted Date 2006-06-07 precedes the June 2023 use month; Time Stamp Date is 2023-07-05 |
| nonag | 4004 | 2026-12-01 | Month/Year; Time Stamp Date | December 2026 report has a timestamp of 2025-01-22; no product is listed |

Non-agricultural rows 5192 and 2688 are classified as new but are held in `mariposa-2026-held-awaiting-county.csv` until the county answers, and their pounds are blank
in `mariposa-monthly-summary-all-product-lines.csv`. Agricultural rows 354 and 355 (2024 Glystar K-Plus) are unchanged and remain undecided; the existing state records stay as they are. The other odd
values concern dates only; those rows are not loaded either. See `agency-questions-draft.md`.

## Planned use

The six adviser PDFs contain eight recommendations and 40 product lines. The 2026 PDF has three separate
recommendations. They are prepared only for `staging.planned_use` as `pca_recommendation`, with no applied pounds
and no coordinates. They are not applications and are excluded from every application total.
The two 2024 PDFs and the first 2025 PDF repeat recommendations already saved in
`../mariposa-pw/mariposa-pca-recommendations-2023-2024.csv`. The first recommendation was written on November 6, 2023
and expired December 31, 2024.

## Privacy

The ready rows use organization names as owners instead of permit or license identifiers. Other operators are
`Private individual (withheld)` (38 permit use reports and 1 monthly summary).
5 ready monthly summaries have no operator name in the workbook; their owner is blank. Only WEB
document numbers are retained from the workbooks. Personal names, contacts, licenses, permit numbers, addresses,
site names and free text are omitted.

Madera's committed input file contains permit numbers, and its loaded rows store organizations' permits as
`20[yy][permit]`. The newer Sonoma preparation keeps those identifiers out of committed files. This release publishes
no permit or license identifiers, which is stricter than Madera and consistent with Sonoma.

The permit-number prefix of the six recommendation PDF filenames is omitted from the recorded filenames. A branch number that also appears as a license number is omitted from one company's name.

## Database and map effects

Each pending SQL file only inserts accepted 2026 rows under its own new source. Neither changes existing California
rows. Storing the rows needs no rebuild: `public.applications` has no user triggers, and `map_agg`,
`juris_agg` and `app_samples` are materialized views. `map_totals()` reads `map_agg`. Existing totals and
aggregates therefore stay unchanged when the rows are stored, and `CELLS_KEY` stays as it is.

The 60 permit use reports are stored on 2026-12-31 and appear on the map only when the aggregates are
rebuilt later. The monthly summaries have no coordinates and are excluded by those map aggregates. The live map_agg reads from the table public._map_next_stage, so refreshing map_agg alone will not add these rows: the later rebuild must first update _map_next_stage from public.applications, then refresh the aggregates. Add the log entries
only when the later rebuild is live. The statewide repair can remain paused until then.
When CDPR publishes 2026 PUR, reconcile and replace these county rows after review so the same use is not counted twice.

**Confidence: high** for the matched CDPR rows, the accepted 2026 rows and the section placement; **moderate** for the
held submitted rows and for the explanations suggested for odd values.
