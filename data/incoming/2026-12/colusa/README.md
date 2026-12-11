# Colusa County: permit sites, NOIs and monthly summaries

Three CalAgPermits workbooks from the Colusa County Agricultural Commissioner, received 2026-12-10: Permit Search (permit sites and commodities, permit years 2020-2026; three 2020 rows, the rest 2021-2026), Notice of Intent (2021-2026) and Monthly Summary (2021-2026). A few monthly rows carry a malformed or blank Month/Year and are kept as delivered.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `colusa-2020-2026-permit-site-commodity.csv` | 144,782 | 144,782 | 730 | 2020: 3, 2021: 35,338, 2022: 22,756, 2023: 24,199, 2024: 18,302, 2025: 20,144, 2026: 24,040 |
| `colusa-notice-of-intent-2021-2026.csv` | 45,575 | 45,575 | 400 | 2021: 6,805, 2022: 3,047, 2023: 8,325, 2024: 8,643, 2025: 9,261, 2026: 9,484, none: 10 |
| `colusa-monthly-summary-2021-2026.csv` | 16,366 | 16,366 | 73 | 2021: 1,975, 2022: 2,088, 2023: 2,855, 2024: 2,998, 2025: 3,279, 2026: 3,080, none: 91 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/colusa-2020-2026.csv`, 734 permits; by issuing-county prefix 06: 667, 11: 31, 57: 16, 51: 6, 04: 4, 60: 4, 58: 2, 34: 1, 45: 1, 31: 1, 50: 1. Permits issued by other counties are operators working local ground and are kept, tagged with this county.

## What each file is

- `colusa-2020-2026-permit-site-commodity.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `colusa-notice-of-intent-2021-2026.csv`: Notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Location is the PLSS section (Meridian, Township, Range, Section). **Confidence: planned, section-level.**
- `colusa-monthly-summary-2021-2026.csv`: Monthly summary reports (non-production use such as rights-of-way, landscape and structural): product quantity per permit, month and commodity. No site or section, so they cannot become map dots. **Confidence: county-level only, no location.**

## Overlap with CDPR PUR 2025

Each line was matched against the CDPR 2025 PUR extract (records request #26-1234; see `../pur2025-statewide`) on permit number, EPA registration number, product quantity, unit and date (month for monthly summaries; no date where the export has none). Matches are counted, not removed. The CDPR extract covers 2025 only, so 2024 and 2026 lines always show as not in CDPR; 2024 for this county is already on the map from CDPR's `pur2024.zip`, and CDPR has not released 2026.

| File | Mode | Lines by year (in CDPR 2025 / not) |
|---|---|---|
| `colusa-monthly-summary-2021-2026.csv` | monthly | 12 not in CDPR: 1; 1 not in CDPR: 1; 2021 not in CDPR: 1,975; 2022 not in CDPR: 2,088; 2023 not in CDPR: 2,855; 2024 not in CDPR: 2,998; 2025 in CDPR: 2,542; 2025 not in CDPR: 737; 2026 not in CDPR: 3,080; 5 not in CDPR: 2; undated, not in CDPR: 87 |

## Privacy

Dropped from every committed file: Agent Name, Applicator Address, Applicator License #, Applicator License Type, Applicator Name, City, Entered By, Environmental Changes, License #, License Type, Location Narrative, Mailing Address, Operator, Phone, Phys. City, Phys. State, Phys. Zip, Physical Add. 1, Physical Add. 2, SPCB Stamp #, Site Location, Site Name, State, Submitted By, Zip. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.
One permittee name is withheld (8 rows blanked, permit left out of the roster) because it matches a county user named on the export's Search Criteria sheet.

This roster supplements the existing `colusa-walnutmap` ArcGIS source in `build/enrich_operator_names.py`.

## Reproduce

`python data/incoming/2026-12/normalize_colusa.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
