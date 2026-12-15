# Placer County Department of Public Works: monthly summary use reports (2020-2026)

Released by Placer County, received 2026-12-14 (first batch). One CalAgPermits monthly summary workbook, rights-of-way use (commodity 40), run 2026-12-11.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `placer-pw-monthly-summary-2020-2026.csv` | 61 | 61 | 1 | 2020: 18, 2021: 8, 2022: 8, 2025: 14, 2026: 13 |

## What it is

Monthly totals per product: product, EPA registration number, quantity in ounces, number of applications. 13 product names, 5,828 applications reported. Months present: 2020 (Mar-Apr, Jun-Oct), 2021 (Feb-Mar, Jul), 2022 (Feb-Mar, May), 2025 (Jan-Apr), 2026 (Mar-Apr); absent months are not shown as zero use. The 38 lines for 2020-2022 carry **no permit number** in the export (permit 312005A appears only on the 23 lines for 2025-2026), so they cannot be joined to an operator id. Units are "Ounce" only, so **pounds are not derived**. **Confidence: reported use, county-level only**, no site or coordinates.

## Overlap

- With CDPR PUR 2025 (#26-1234): all 14 lines dated 2025 are in the extract; 2020-2022 and 2026 are not.
- With the Placer agricultural commissioner monthly summary in `../placer`: all 27 lines for 2025-2026 repeat lines there (same document number, product, registration number, quantity and month). Only the 34 lines for 2020-2022 are new. Counts only; nothing was removed.

## Privacy

Dropped: License #, License Type, Operator, SPCB Stamp #, Submitted By, Entered By. The Search Criteria sheet (it names a county staff user) is never read. The "No Spray Agreements by Address" document in the same delivery contains residents' personal details and is **not** transcribed or committed. Handwritten daily reports (applicator names) and the other files are described in `../pw-reports-triage.md` only.

## Reproduce

`python data/incoming/2026-12/normalize_placer_pw.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]`

## Load (pending IO recovery)

No roster (permit 312005A is already in `placer-2024-2026.csv`) and no application rows, so no `enrich_operator_names` run, `map_agg` rebuild or `CELLS_KEY` bump follows. Reference file only.
