# North Carolina Department of Agriculture and Consumer Services (NCDA&CS): Closed Pesticide Investigations and Citizen Inquiries, 2020-2026 (released 2026-12-23)

- Source: North Carolina Department of Agriculture and Consumer Services (NCDA&CS), Structural Pest Control and Pesticides Division, public records response (`IRtbl2020toPresentClosed.xlsx`).
- Source file SHA-256: `851fd4ef4055582ac0b591b32b16e56c40a136846ee5d44058e400a934e86f81` (543,441 bytes).
- Request row: `nc-ncdacs-pesticide-records` in `data/records_requests.json`.
- Received: 2026-12-23.
- Raw workbook is held outside git and is not committed.

**Status: document-only, not mappable.** Zero rows were staged in `staging.*` and zero rows were loaded into `public.*`. Neither the California map nor the North Carolina staging map changed.

## What the release is

A single-sheet Excel workbook (`Irtbl`) with 1,079 closed case rows spanning 2020-2026 (plus 1 row dated 2019 in `DATEINIATE` with a 2020 citizen-inquiry number):

| Metric | Count / Value |
|---|---|
| Total closed cases | 1,079 |
| Formal investigations (`YYYY-NNN`) | 437 |
| Citizen inquiries (`CI-YY-NNN`) | 642 |
| Cases with herbicide in `CLASSIFIC` | 411 (390 herbicide-only, 21 multi-class) |
| Cases with lab samples taken (`NOFSAMPLES > 0`) | 236 |
| Cases with civil penalty assessed (`CIVILPENAL > 0`) | 151 |
| Total civil penalties parsed | $203,704.00 |
| Distinct normalized county entries | 107 (96 NC counties, 5 multi-county pairs, 4 town/city entries as reported, 1 blank, plus 1 `New Brunswick` mapped to `Brunswick`) |

Note on `DATEINIATE` year parsing: 4 rows had malformed or out-of-range initiation date strings (e.g., 3-digit years such as `01/06/201`, `04/16/201`, `08/24/206`) and fell back to the case year encoded in `IRNUMBER`.

## Why nothing was staged

This export is an enforcement and complaint-tracking log, not a pesticide application dataset:
- No application quantities (no pounds of active ingredient, product gallons/ounces, or acres treated).
- No application coordinates, parcels, or PLSS sections (county and complainant address only).
- Many records are unsubstantiated complaints, withdrawn complaints, no-detect lab results, "no pesticides used" findings, or licensing, dealer, storage, spill, vandalism, and disposal cases rather than documented pesticide applications.

## Privacy and withheld fields

The source workbook contains extensive personal data and free-text narratives. None of the following fields are extracted or committed:
- Complainant names, street addresses, cities, ZIP codes, and home/business phone numbers
- Inspector names and IDs
- Violator/individual names, company names, company street addresses, and license numbers
- Free-text remarks, initial allegations, case summaries, lab analysis notes, violation descriptions, action narratives, and status comments

Only aggregate counts by year, county, county-year, and structured category codes are committed here:
- `ncda-cs-counts-by-year.csv`
- `ncda-cs-counts-by-county.csv`
- `ncda-cs-counts-by-county-year.csv`
- `ncda-cs-counts-by-category.csv`
- `normalize_summary.json`
- `../normalize_ncda_cs_investigations.py`: builds the aggregate CSVs and summary JSON from the raw workbook.
