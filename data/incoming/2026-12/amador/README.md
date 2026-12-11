# Amador County: monthly summary (2022-2026)

One CalAgPermits Monthly Summary workbook from the Amador County Agricultural Commissioner, received 2026-12-10: 52 rows for one permit, 2022-2026.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `amador-monthly-summary-2022-2026.csv` | 52 | 52 | 1 | 2022: 14, 2023: 6, 2024: 16, 2025: 8, 2026: 8 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/amador-2022-2026.csv`, 1 permits; by issuing-county prefix 03: 1. Permits issued by other counties are operators working local ground and are kept, tagged with this county.

## What each file is

- `amador-monthly-summary-2022-2026.csv`: Monthly summary reports (non-production use such as rights-of-way, landscape and structural): product quantity per permit, month and commodity. No site or section, so they cannot become map dots. **Confidence: county-level only, no location.**

## Overlap with CDPR PUR 2025

Each line was matched against the CDPR 2025 PUR extract (records request #26-1234; see `../pur2025-statewide`) on permit number, EPA registration number, product quantity, unit and date (month for monthly summaries; no date where the export has none). Matches are counted, not removed. The CDPR extract covers 2025 only, so 2024 and 2026 lines always show as not in CDPR; 2024 for this county is already on the map from CDPR's `pur2024.zip`, and CDPR has not released 2026.

| File | Mode | Lines by year (in CDPR 2025 / not) |
|---|---|---|
| `amador-monthly-summary-2022-2026.csv` | monthly | 2022 not in CDPR: 14; 2023 not in CDPR: 6; 2024 not in CDPR: 16; 2025 in CDPR: 8; 2026 not in CDPR: 8 |

## Privacy

Dropped from every committed file: Entered By, License #, License Type, Operator, SPCB Stamp #, Submitted By. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.

## Reproduce

`python data/incoming/2026-12/normalize_amador.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
