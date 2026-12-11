# Ventura County: operator-ID and restricted-material permits (request #26-5467)

One CalAgPermits Permit Search workbook from the Ventura County Agricultural Commissioner (request #26-5467), received 2026-12-10: current operator-ID and restricted-material permits, one row per permit, permit years 2020-2026. The monthly PUR PDFs, spray logs and practice documents from request #26-5484 are not processed here.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `ventura-2020-2026-permits.csv` | 1,188 | 1,188 | 1,188 | 2020: 36, 2021: 25, 2022: 79, 2023: 87, 2024: 138, 2025: 190, 2026: 633 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/ventura-2020-2026.csv`, 1,187 permits; by issuing-county prefix 56: 1167, 19: 10, 42: 3, 36: 2, 27: 2, 33: 2, 15: 1. Permits issued by other counties are operators working local ground and are kept, tagged with this county.

## What each file is

- `ventura-2020-2026-permits.csv`: Permit-level records only (permit type, year, status, operator). No sites, locations or use. **Confidence: permit roster only.**

## Privacy

Dropped from every committed file: Agent Name, Alternate Phone, Cell, City, Email, Fax, Issuing Officer, Mailing Address, Phone, Phys. City, Phys. State, Phys. Zip, Physical Add. 1, Physical Add. 2, State, Zip. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.
Cells in kept columns that matched an email, phone or street-address pattern were blanked: ventura-2020-2026-permits.csv Operator:street (1).

## Reproduce

`python data/incoming/2026-12/normalize_ventura.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
