# San Diego County AWM roadside program: monthly summary use reports (2021-2026)

Released by the County of San Diego (Agriculture, Weights and Measures), received 2026-12-14. One CalAgPermits monthly summary workbook for permit 37N0343, rights-of-way use (commodity 40), March 2021 to October 2026, run 2026-12-04.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `san-diego-pw-monthly-summary-2021-2026.csv` | 364 | 364 | 1 | 2021: 65, 2022: 54, 2023: 69, 2024: 56, 2025: 69, 2026: 51 |

Operator roster for `build/enrich_operator_names.py`: `data/incoming/2026-12/san-diego-pw-2021-2026.csv` (1 permit).

## What it is

Monthly totals per product: product name, EPA registration number, quantity in ounces, number of applications, commodity. 24 distinct product names, 4,484 applications reported. 67 of the 68 months from 2021-03 to 2026-10 appear (2022-01 has no line; the export does not say whether that is zero use or a missing report). Units are given only as "Ounce" (fluid or dry is not stated, and the largest line is a glyphosate concentrate), so **pounds of active ingredient are not derived here**. **Confidence: reported use, county-level only.** No site, road, section or coordinates, so the lines cannot become map dots.

## Overlap with CDPR PUR 2025

Matched on registration number, quantity, unit and month against the CDPR 2025 PUR extract (records request #26-1234). All 69 lines dated 2025 are in the CDPR extract. The other 295 lines (2021-2024 and 2026) are not in any extract on file. Counts only; nothing was removed.

## Privacy

Dropped: License #, License Type, Operator, SPCB Stamp # and the contact columns the shared helper always drops. The other files in the delivery (a no-spray list of residents with names and addresses, a route priority list, a county policy) are not committed; see `../pw-reports-triage.md`.

## Reproduce

`python data/incoming/2026-12/normalize_san_diego_pw.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]`

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared, so no `map_agg` rebuild or `CELLS_KEY` bump follows.
