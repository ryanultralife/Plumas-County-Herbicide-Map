# Sonoma County: permit sites and NOIs

Two CalAgPermits workbooks from the Sonoma County Agricultural Commissioner, received 2026-12-10: PermitSearchResults (permit sites and commodities; permit years 2017-2028, almost all 2020-2026) and NoticeOfIntent (2020-2026). An earlier Sonoma roster is at `data/incoming/2026-08/sonoma-2020-2026.csv`; this one adds the 2026 permits and leaves the agent column blank.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `sonoma-permit-site-commodity.csv` | 52,274 | 52,274 | 1,232 | 2017: 1, 2018: 148, 2019: 193, 2020: 6,390, 2021: 7,043, 2022: 7,766, 2023: 7,950, 2024: 7,473, 2025: 6,777, 2026: 7,741, 2027: 790, 2028: 2 |
| `sonoma-notice-of-intent-2020-2026.csv` | 801 | 801 | 42 | 2020: 45, 2021: 24, 2022: 46, 2023: 55, 2024: 51, 2025: 224, 2026: 356 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/sonoma-2017-2028.csv`, 1,241 permits; by issuing-county prefix 49: 1224, 28: 13, 21: 1, 11: 1, 58: 1, 23: 1. Permits issued by other counties are operators working local ground and are kept, tagged with this county.

## What each file is

- `sonoma-permit-site-commodity.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `sonoma-notice-of-intent-2020-2026.csv`: Notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Location is the PLSS section (Meridian, Township, Range, Section). **Confidence: planned, section-level.**

## Privacy

Dropped from every committed file: Agent Name, Alternate Phone, Applicator Address, Applicator License #, Applicator License Type, Applicator Name, Cell, City, Email, Entered By, Environmental Changes, Fax, Issuing Officer, Location Narrative, Mailing Address, Mitigation Notes, Phone, Phys. City, Phys. State, Phys. Zip, Physical Add. 1, Physical Add. 2, Reviewed By, Site Location, Site Name, State, Submitted By, Time Waiver Reason, Zip. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.
Cells in kept columns that matched an email, phone or street-address pattern were blanked: sonoma-permit-site-commodity.csv Operator:street (4).

## Reproduce

`python data/incoming/2026-12/normalize_sonoma.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
