# Yolo County Department of Agriculture: non-ag / non-production monthly summaries 2020-2026 (request item 4)

Item 4 of tracker row `yolo-ag-sites`, released by email 2026-12-16: one CalAgPermits Monthly Summary
export (report type `MONTHLY_NON_PROD_AG`, sheet `MonthySummaryResults`), report months January 2020 to
December 2026. Items 1 (permits/sites/commodities) and 3 (NOI list) were sent by the office on
2026-12-14 but did not arrive; item 2 is waiting on a format answer. Neither is in this folder.

Source checksum (sha256) as received:

| File | Bytes | sha256 |
|---|---|---|
| Request_Item_4.xlsx | 10,738,764 | 80a3022603685002ba9ebbc89fbdcdc672363545427feb95c60e042c59005c43 |

The raw workbook is git-ignored and held off-repo. Its `Search Criteria` sheet (which names the county
user who ran the export) is never read.

| File | Rows | What |
|---|---|---|
| `yolo-monthly-summary-nonprod-2020-2026.csv` | 81,483 | one row per product line per monthly report, as exported |
| `../yolo-2020-2026.csv` | 161 | permittee roster, one row per permit number (operator-name loader format) |
| `normalize_summary.json` | | counts by year, dropped columns, CDPR 2025 overlap, roster counts |

Script: `../normalize_yolo_ag.py RAW_DIR [--dpr <CDPR PUR 2025 extract csv>]` (shared helper
`../calagpermits_common.py`, unchanged).

## Columns

Dropped before writing (as for every CalAgPermits monthly export): `License #`, `License Type`,
`Operator`, `SPCB Stamp #` (the license holder, often a pest-control business or a person),
`Submitted By` and `Entered By` (county staff and filer usernames/emails). Kept: permit number,
permittee, report month, zero-use flag, product, EPA registration number, quantity and unit,
number of applications, commodity code/name, treated amount/units, document number, submitted
and time-stamp dates, report status (`Rpt Status`/`Sub Status`) and source. No cell was blanked by the
email/phone/street scrub.

- 65,629 of the lines have no permit number: structural pest control and other licensed-operator
  reports filed under a license rather than a permit (commodity "STRCT PEST CONT" alone is 51,771 lines).
  Their `Permittee` cell holds the business named on the report.
- Report status: 79,450 ACC/DPR (accepted, sent to DPR); the rest are OK/SUB, REJ/DPR, INC/DFT,
  OK/DFT, OK/CTY, INC/CTY and VAL/DPR, kept as delivered. Use ACC/DPR lines only for totals.
- Lines by report year: 2020 11,652; 2021 11,122; 2022 10,631; 2023 10,981; 2024 12,103;
  2025 12,823; 2026 12,171. Rights-of-way lines (commodity "RIGHTS OF WAY" or "RIGHTS WAY/PARK"):
  695 to 929 a year.
- The export's footer says "Total Rows: 89377"; the data sheet holds 81,483 lines. The difference is
  not explained in the release.
- Monthly summaries carry **no site or location**. The office notes locations can be inferred by
  matching the permit (or operator) and commodity to the item 1 permit/site data, which is not in hand.

## Overlap with CDPR PUR 2025

Matched to the CDPR 2025 extract (#26-1234, county 57) on EPA registration number, quantity, unit and
month: 10,575 of the 12,823 lines for 2025 are already in CDPR PUR 2025 (loaded 2026-12-16, #163);
2,248 are not. 2020-2024 were not compared here (CDPR 2020-2024 is on the map); 2026 lines are not in
any CDPR release yet.

## Roster

`../yolo-2020-2026.csv`: permit number and the permittee name, one row per permit (161: 141 with
Yolo's `57` prefix, 20 issued by other counties; 3 of the 57 ids are six-digit). Permit `0000000` (a placeholder account) is left out of the
roster; its lines stay in the monthly file. Agent column blank by convention.

## Load

- **Operator names: loaded 2026-12-16** with `build/enrich_operator_names_scoped.py`'s Yolo statement
  (same SQL, run through the database console): 711 Yolo owner ids matched, **267 new operator names
  inserted, 2 updated** (home-county roster). 3 six-digit roster permits were skipped (Yolo is not a
  six-digit county). Logged in `data/ingest_log.json`. After the load 220,061 of 269,353 mapped Yolo
  applications carry a name (81.7%; the denominator now includes CDPR 2025). `data/operator_coverage.json`
  was not refreshed for one county only, because the PUR 2025 load changed every county's denominator;
  a full `build/gen_operator_coverage.py` refresh is pending.
- **Monthly summary lines: not proposed as application rows** (same rule as `../sacramento-dot/`): they
  have no location, and 2025 lines largely duplicate CDPR PUR 2025. No `map_agg` rebuild or
  `CELLS_KEY` bump follows from this folder.
