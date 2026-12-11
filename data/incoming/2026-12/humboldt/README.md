# Humboldt County: permit sites and NOIs (request #26-1935)

Two CalAgPermits workbooks from the Humboldt County Agricultural Commissioner (request #26-1935), received 2026-12-10: Permits, Sites, and Commodities Extract (permit sites and commodities; permit years 2019-2027, mostly 2020-2026) and Notices of Intent Extract (application dates 2020-03-21 to 2026-08-10). The county's search criteria list an issued-date range of 1/1/2020 to 12/31/2026 for the permit export; 24 rows carry permit year 2019 and 1,550 carry permit year 2027, and they are kept as delivered.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `humboldt-permit-site-commodity.csv` | 37,824 | 37,824 | 524 | 2019: 24, 2020: 5,617, 2021: 5,338, 2022: 5,124, 2023: 5,205, 2024: 5,131, 2025: 4,934, 2026: 4,901, 2027: 1,550 |
| `humboldt-notice-of-intent.csv` | 75 | 75 | 5 | 2020: 4, 2021: 6, 2022: 8, 2023: 14, 2024: 12, 2025: 16, 2026: 15 |

Rows in = rows out: nothing is filtered. The permit export includes 3 rows for a 4-digit test permit ("Test account"), which are kept in the site file but left out of the roster. 213 permit-site rows have no PLSS meridian, township, range or section; they are kept as delivered.

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/humboldt-2019-2027.csv`, 522 permits; by issuing-county prefix 12: 521, 29: 1. The one permit issued by another county is an operator working local ground and is kept, tagged with this county. 25 permits list more than one operator name across years or sites; the roster keeps the name on the latest permit year, as the shared helper does for the other counties.

## What each file is

- `humboldt-permit-site-commodity.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `humboldt-notice-of-intent.csv`: Notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Location is the PLSS section (Meridian, Township, Range, Section). **Confidence: planned, section-level.**

## Privacy

These exports carry fewer contact columns than most: the permit export has no agent, address, phone or email columns, and the NOI export has no applicator columns. Dropped from the committed files: Location Narrative, Site Location, Site Name (free-text site descriptions; some hold street addresses or parcel lists). The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read into the output or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.
Cells in kept columns that matched an email, phone or street-address pattern: none.
One permittee name is withheld (6 rows blanked, permit left out of the roster) because it is an LLC named after a street address. The shared street-address pattern does not catch it because of the ordinal in the street name, so the permit is listed in the normalizer's withhold set.
No permittee name matches the county user named on the `Search Criteria` sheets.

## Reproduce

`python data/incoming/2026-12/normalize_humboldt.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
