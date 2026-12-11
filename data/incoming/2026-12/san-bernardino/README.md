# San Bernardino County: RMP and OIN permit sites, and the department's own monthly summaries

Three CalAgPermits workbooks from San Bernardino County Agriculture/Weights & Measures, received 2026-12-10: `RMP locations` (restricted-material permit sites, permit years 2025-2027), `OIN locations` (operator-ID permit sites, 2024-2028) and the department's own monthly summary (permit 3600010, rights-of-way, 2020-2026). The PDFs and zip archives in the same release are not processed here. An earlier roster is at `data/incoming/2026-08/sanbernardino-2020-2026.csv`.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `san-bernardino-rmp-permit-sites.csv` | 1,508 | 1,508 | 138 | 2025: 1, 2026: 1,298, 2027: 209 |
| `san-bernardino-oin-permit-sites.csv` | 849 | 849 | 177 | 2024: 5, 2025: 221, 2026: 400, 2027: 164, 2028: 59 |
| `san-bernardino-awm-monthly-summary-2020-2026.csv` | 532 | 532 | 1 | 2020: 75, 2021: 84, 2022: 91, 2023: 68, 2024: 75, 2025: 76, 2026: 63 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/san-bernardino-2024-2028.csv`, 315 permits; by issuing-county prefix 36: 311, 19: 2, 33: 2. Permits issued by other counties are operators working local ground and are kept, tagged with this county.

## What each file is

- `san-bernardino-rmp-permit-sites.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `san-bernardino-oin-permit-sites.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `san-bernardino-awm-monthly-summary-2020-2026.csv`: Monthly summary reports (non-production use such as rights-of-way, landscape and structural): product quantity per permit, month and commodity. No site or section, so they cannot become map dots. **Confidence: county-level only, no location.**

## Overlap with CDPR PUR 2025

Each line was matched against the CDPR 2025 PUR extract (records request #26-1234; see `../pur2025-statewide`) on permit number, EPA registration number, product quantity, unit and date (month for monthly summaries; no date where the export has none). Matches are counted, not removed. The CDPR extract covers 2025 only, so 2024 and 2026 lines always show as not in CDPR; 2024 for this county is already on the map from CDPR's `pur2024.zip`, and CDPR has not released 2026.

| File | Mode | Lines by year (in CDPR 2025 / not) |
|---|---|---|
| `san-bernardino-awm-monthly-summary-2020-2026.csv` | monthly | 2020 not in CDPR: 75; 2021 not in CDPR: 84; 2022 not in CDPR: 91; 2023 not in CDPR: 68; 2024 not in CDPR: 75; 2025 in CDPR: 76; 2026 not in CDPR: 63 |

## Privacy

Dropped from every committed file: Agent Name, Alternate Phone, Cell, City, Email, Entered By, Fax, License #, License Type, Location Narrative, Mailing Address, Operator, Phone, Phys. City, Phys. State, Phys. Zip, Physical Add. 1, Physical Add. 2, SPCB Stamp #, Site Name, State, Submitted By, Zip. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.

## Reproduce

`python data/incoming/2026-12/normalize_san_bernardino.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
