# Tuolumne County: operator-ID and restricted-material permit sites, and NOIs

Three CalAgPermits workbooks from the Tuolumne County Agricultural Commissioner, received 2026-12-11: `Operator IDs_Sites_Commodities` (operator-ID permit sites and commodities; permit years 2020-2026), `RMP_Sites_Commodities` (restricted-material permit sites and commodities; permit years 2019-2026, almost all 2020-2026) and `NOI` (notices of intent; application dates 2020-01-12 to 2026-06-30). The county's search criteria for the restricted-material export list an in-effect date range of 1/1/2020 to 12/31/2026; 1 row carries permit year 2019 (effective 2019-11-06, expiring 2020-12-31), and it is kept as delivered. The county reports that it has no restricted-material permit conditions that list sites, and no location detail for non-production use reports, so no conditions or monthly-summary files are included here.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `tuolumne-oin-permit-sites.csv` | 6,877 | 6,877 | 80 | 2020: 269, 2021: 936, 2022: 294, 2023: 940, 2024: 2,092, 2025: 1,324, 2026: 1,022 |
| `tuolumne-rmp-permit-sites.csv` | 14,042 | 14,042 | 19 | 2019: 1, 2020: 5,370, 2021: 2,091, 2022: 3,894, 2023: 609, 2024: 848, 2025: 458, 2026: 771 |
| `tuolumne-notice-of-intent.csv` | 112 | 112 | 9 | 2020: 18, 2021: 26, 2022: 27, 2023: 26, 2024: 9, 2025: 4, 2026: 2 |

Rows in = rows out: nothing is filtered. The operator-ID export includes 9 exact duplicate rows (beehive operator IDs with no site or section listed, repeated as delivered); they are kept. 26 operator-ID rows have no site ID and no PLSS township, range or section; they are kept as delivered. The restricted-material export is dominated by one timber permit issued by another county (13,848 of 14,042 rows), and the operator-ID export by one federal forest permit (5,385 of 6,877 rows).

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/tuolumne-2019-2026.csv`, 93 permits; by issuing-county prefix 55: 91, 34: 1, 52: 1. The two permits issued by other counties are operators working local ground and are kept, tagged with this county. 6 permits appear in both site exports. 3 permits list more than one operator name across years; the roster keeps the name on the latest permit year, as the shared helper does for the other counties. 4 operator IDs are written with a hyphen (`55-0497`, `55-1006`, `55-3334`, `55-4988`) and are kept as delivered; the name loader strips punctuation before matching, so these 6-digit keys become `0550497` and similar and are unlikely to join to a use record.

## What each file is

- `tuolumne-oin-permit-sites.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `tuolumne-rmp-permit-sites.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `tuolumne-notice-of-intent.csv`: Notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Location is the PLSS section (Meridian, Township, Range, Section). **Confidence: planned, section-level.**

## Privacy

These exports carry fewer contact columns than most: the site exports have no agent, address, phone or email columns, and the NOI export has no applicator columns. Dropped from the committed files: Location Narrative and Site Name (site exports), Site Location and Site Name (NOI export). These are free-text site descriptions, and some hold street addresses: Location Narrative matched a street-address pattern on 333 operator-ID rows and 67 restricted-material rows, Site Name on 130 and 15 rows, and Site Location on 19 NOI rows. The trailing unnamed empty column in both site exports is not written. The `Search Criteria` sheet (it names the county user who ran the export) and export footer lines are never read into the output or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.
Cells in kept columns that matched an email, phone or street-address pattern: none.
No permittee name is withheld: none is named after a street address (including ordinal street names), and none matches the county user named on the `Search Criteria` sheet.

## Reproduce

`python data/incoming/2026-12/normalize_tuolumne.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
