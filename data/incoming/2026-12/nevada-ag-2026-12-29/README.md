# Nevada County Agricultural Commissioner, expanded release C008653-121426

Loaded 2026-12-29. Tracker id: `nevada-ag-pur-2024`. Raw releases stay outside git.

The County released three expanded CalAgPermits workbooks on 2026-12-29. They extend the December 17 exports,
loaded in `../ca1-county-ag-2026/`, back to January 2020. Only lines that are new are loaded here, under the same
rules as that batch.

6 new 2026 rows with 95.90 lb of active ingredient were inserted into `public.applications` as
`cpra-nevada-ag-2026-12-29`, all `unmapped-countywide`. No existing application row was changed, no aggregate was
refreshed and `CELLS_KEY` is unchanged.

## Files

| File | Rows | Contents |
|---|---:|---|
| `nevada-input-lines.csv` | 33 | New use lines selected from the two use workbooks |
| `line-decisions.json` | | Accounts for every line in the two use workbooks |
| `dpr-ai-rates.csv` | 24 | Pounds of all active ingredients per product unit, by CDPR year |
| `site-codes.csv` | 11 | CDPR site names |
| `revised-lines.csv` | 1 | Product correction to a line loaded earlier |
| `normalize_nevada_ag.py` | | Builds the rows below and `normalize_summary.json` |
| `nevada-inserted-rows.csv` | 6 | Rows inserted into `public.applications` |
| `nevada-pending-rows.csv` | 27 | Late-filed pre-2026 rows held for after the statewide repair |
| `nevada-pending-revisions.csv` | 1 | The product correction, held the same way |
| `notices-of-intent.csv` | 12 | Notices of intent, planned use |
| `staging.sql` | | Staging definitions |
| `load_records.py` | | Writes the SQL that loads these files |

`source_row` is the row number in the workbook's data sheet.

| Input | Workbook | Bytes | sha256 |
|---|---|---:|---|
| nevada-mspur | `MonthySummaryResults__4_.xlsx` | 3,509,168 | fbd9ffe675713109b2a93c0d2c95d034d205e228721235e98aa21c33c8c4a8b0 |
| nevada-pur | `PermitUseReport__3_.xlsx` | 842,290 | 6cc0e8f37b6d6a21e031d3b01d623842484036a339a043d5a7607a0214e41385 |
| notices of intent | `NoticeOfIntent__1_.xlsx` | 13,195 | ee683587e6e2f8f5862817ff4062ed4c9561adb13335ea30b9c92fbb1cbc6aa9 |

## What changed

### Monthly summary

28,934 lines for January 2020 through December 2026, against 13,519 for 2024-2026 before.

- 15,602 lines for 2020-2023 are new to this release.
- 13,310 lines are the December 17 lines. 74 of them moved from PND/DPR to ACC/DPR with no other change.
- The 209 draft lines in the December 17 export are left out of this one. None had been loaded.
- 22 lines were filed after December 17: 16 zero-use reports and 6 use lines.

### Permit use report

4,381 lines for 2020 through 2026. This export combines the December 17 permit use report (675 lines) and
production-ag monthly summary (1,081 lines), and adds the Violation Permit, Pre-plant, Restricted and RMP columns.

- 2,629 lines for 2020-2023 are new to this release.
- 1,752 lines are December 17 lines. 9 pending lines are now accepted.
- The 4 undated incomplete drafts from the earlier production-ag export are absent.
- WEB263657141, a July 23, 2026 line of 15.95 oz on 3 acres of wine grapes, was rejected by CDPR as Topsin M
  Fungicide (4581-322-AA). It is now OK/DPR as Topsin M WSB Fungicide (8033-125-AA-70506). Both are 70%
  thiophanate-methyl, so the pounds stay 0.70 lb. The correction is held with the pending rows below.

### Notices of intent

12 notices for 2020-2025, against 3 before. The 3 earlier notices are unchanged.

## Line decisions

| Decision | Monthly summary | Permit use report |
|---|---:|---:|
| Already in the December 17 export | 13,310 | 1,752 |
| 2020-2023, in CDPR PUR | 13,240 | 2,554 |
| 2020-2023, zero use | 2,327 | |
| 2020-2023, draft | | 49 |
| 2020-2023, incomplete or error | 16 | 4 |
| 2020-2023, unresolved | 6 | 8 |
| 2020-2023, late filed, staged | 13 | 14 |
| New 2026, zero use | 16 | |
| New 2026, inserted | 6 | |

2020-2023 lines were matched to CDPR PUR one to one on county, operator, month and product, then quantity, as in
`../ca1-county-ag-2026/`. 15,790 match exactly and 4 match on month and product. Five VLT/DPR lines match CDPR PUR
exactly. The 16 Yuba Water Agency lines for 2021-2023 and the 108 Caltrans lines are all in CDPR PUR. No other
earlier load covers the selected lines.

Of the 14 unresolved lines, 6 monthly lines repeat earlier reports for the same operator and month (WEB223509474
and WEB244037802). 8 permit use report lines correspond to CDPR PUR rows under a different registration, with one
dated differently. None is loaded.

## New 2026 rows

BrightView Golf Maintenance filed March and April 2026 reports on 2026-12-28 (4 lines), and Stevenson Pest Control
filed November 2026 on 2026-12-23 (2 lines). Neither has an accepted report for those months, so the submitted
lines are loaded. The new source keeps them apart from `cpra-nevada-ag`.

The largest line is 19.42 gallons of Resolute 4FL over 7 applications in April (76.97 lb of prodiamine). The same
operator reported 9.5 and 13 gallons of a comparable prodiamine product in single applications in 2024 and 2025,
and CDPR 2025 has other reports of this size, so it is kept.

## Held for after the statewide repair

The statewide repair of coordinates and pounds in `public.applications` is paused. Rows for the years it covers,
and corrections to existing rows, are prepared in `staging.pending_applications` and are not in any total. Load
them after the repair is finished.

- 27 late-filed rows with 20.62 lb of active ingredient, as `cpra-nevada-ag-late-filed`. 14 are mapped 2020
  permit use report rows (18.19 lb) and 13 are unmapped monthly rows for 2022-2023 (2.43 lb).
- They meet the `../ca1-county-ag-2026/` rule: no line of the document matches CDPR PUR, the operator has no CDPR
  PUR rows that month, the report was filed more than 150 days late, and no nearby CDPR rows could be the same use.
- 2020: five vineyard reports for July and August (WEB223385467, WEB223385470, WEB223385471, WEB223385472,
  WEB223385474), entered by the County on 2022-03-31.
- 2022: Orkin Pest Control West Sacramento, November and December (WEB244038121, WEB244038115), filed 2024-12-16.
- 2023: WEB244039152 for December, filed 2024-12-20.
- The WEB263657141 product correction is held as `replace_product` against `cpra-nevada-ag:2026-07:prodag:1039`.

To load after the repair, insert the `insert` rows into `public.applications` with `on conflict (app_id) do
nothing`, apply the `replace_product` row to its existing `app_id`, and link the 9 `staging.contractor_use`
records marked `unlinked_pending_after_repair`.

## Pounds and placement

Pounds are the sum of all active ingredients, computed with `scraper/pur_pounds.py` from CDPR use of the same
registration and unit. Pre-2026 lines use that year's CDPR archive and 2026 lines use CDPR 2025. Saf-T-Side has
only ounce reports in 2023, so its gallon rate is 128 times the ounce rate. The heaviest ingredient names the row.
Two Vintre adjuvant rows have no ingredient or amount. No selected product is flagged as manufacturing-use.

Sections are placed on true CDPR centroids with `lib.plss_centroid`. Fields otherwise follow
`../ca1-county-ag-2026/`.

## Carbon dioxide

The six carbon dioxide lines asked about on 2026-12-29 are unchanged in the new monthly summary, and the County
has not replied to that question. The three liter-reported rows keep a blank amount, and the conversion factor is
unchanged. The 2020-2023 lines include no carbon dioxide.

## Notices of intent

All 12 notices are planned use in `staging.planned_use` under the new category `notice_of_intent`, including the
3 from December 17 that had not been stored. They are outside application totals. Each is placed on its CDPR
section centroid. Chemicals are the active ingredients of the named product in the 2024 CDPR product table.

On every notice, Quantity Used repeats the figure in the application rate, so it is kept only as reported and is
not treated as a total. One notice was denied and one has an error status; both are kept with their status.

## Contractor records

12,285 contractor and license records for the new lines are in `staging.contractor_use` (batch
`nevada-ag-2026-12-29`), following `../ca1-county-ag-2026/`. 12,266 are linked to an `app_id`.

## Privacy

Private individuals are shown as "Private individual (withheld)". No license numbers, staff names, contacts,
addresses, free text or raw files are committed.
