# Solano County: permits, sites and commodities; permit conditions; NOIs (2020-2026)

Three CalAgPermits workbooks from the Solano County Agricultural Commissioner, received 2026-12-10: Permits, Sites, Commodities (134,819 site rows; delivered through the county's file-share folder), Permits, Conditions and Notice of Intent, all 2020-2026. Solano had no county roster in the repo before this.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `solano-2020-2026-permit-site-commodity.csv` | 134,819 | 134,819 | 567 | 2020: 18,403, 2021: 23,215, 2022: 17,723, 2023: 20,205, 2024: 16,631, 2025: 21,621, 2026: 17,021 |
| `solano-2020-2026-permit-conditions.csv` | 16,297 | 16,297 | 625 | 2020: 3,358, 2021: 2,669, 2022: 2,259, 2023: 2,191, 2024: 2,045, 2025: 1,930, 2026: 1,845 |
| `solano-notice-of-intent-2020-2026.csv` | 10,382 | 10,382 | 147 | 2020: 1,420, 2021: 1,402, 2022: 1,313, 2023: 1,043, 2024: 1,358, 2025: 2,059, 2026: 1,787 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/solano-2020-2026.csv`, 631 permits; by issuing-county prefix 48: 555, 57: 42, 28: 6, 34: 5, 49: 4, 51: 4, 39: 3, 04: 2, 43: 2, 50: 2, 03: 1, 31: 1, 11: 1, 58: 1, 44: 1, 47: 1. Permits issued by other counties are operators working local ground and are kept, tagged with this county.

## What each file is

- `solano-2020-2026-permit-site-commodity.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `solano-2020-2026-permit-conditions.csv`: Conditions attached to each permit (code, name, type). No locations or use. **Confidence: permit roster only.**
- `solano-notice-of-intent-2020-2026.csv`: Notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Location is the PLSS section (Meridian, Township, Range, Section). **Confidence: planned, section-level.**

## Privacy

Dropped from every committed file: Agent Name, Alternate Phone, Applicator Address, Applicator License #, Applicator License Type, Applicator Name, Cell, City, Email, Entered By, Environmental Changes, Fax, Issuing Officer, Location Narrative, Mailing Address, Mitigation Notes, Phone, Phys. City, Phys. State, Phys. Zip, Physical Add. 1, Physical Add. 2, Reviewed By, Site Location, Site Name, State, Submitted By, Time Waiver Reason, Zip. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.

## Reproduce

`python data/incoming/2026-12/normalize_solano.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
