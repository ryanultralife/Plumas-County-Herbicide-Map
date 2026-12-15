# Calaveras County: operator-ID and restricted-material permit sites, site conditions, and NOIs

Three CalAgPermits workbooks from the Calaveras County Agricultural Commissioner, received 2026-12-14: `Operator IDs_RMPs_Sites_Commodities` (operator-ID and restricted-material permit sites and commodities in one workbook, told apart by the Permit Type column), `RMP_Sites_Conditions` (restricted-material permit sites with one row per condition code) and `NOI` (notices of intent), plus a 9-page PDF of permit-condition text that is reference only and is not read or committed. Source checksums (sha256) of the workbooks and PDF as received:

| Source | sha256 |
|---|---|
| NOI.xlsx | `25b11ce2324746385d5de50acaa5c6edaa1a6ade06c1bab1996920724015c13b` |
| Operator IDs_RMPs_Sites_Commodities.xlsx | `444b4d216fab2e6e1f08fe4fabd10841f7d3c47a1e15a496f14b126690e423e5` |
| RMP_Sites_Conditions.xlsx | `7fba120ff91b7b9ee7dff655dc569ccab97f7d6a49dccc00cbc0ac4856302ace` |
| Restricted Materials Permit Site Conditions.pdf | `1f8098f6b47e89636c36a6310c2ed80323f9660ab0fa087b5878984527a40509` |

County context: the county says it has no site or location details that link its monthly summary use reports to a location, so no monthly-summary file is included and no use record can be placed from these exports. Beehive site locations are redacted under Food and Agricultural Code section 29041.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `calaveras-permit-sites.csv` | 14,855 | 14,855 | 404 | 2017: 4, 2018: 140, 2019: 98, 2020: 2,317, 2021: 1,390, 2022: 4,249, 2023: 1,471, 2024: 2,121, 2025: 888, 2026: 2,175, 2027: 2 |
| `calaveras-rmp-site-conditions.csv` | 3,343 | 3,343 | 39 | 2018: 1, 2019: 8, 2021: 11, 2022: 28, 2023: 11, 2024: 3, 2025: 33, 2026: 3,248 |
| `calaveras-notice-of-intent.csv` | 373 | 373 | 14 | 2020: 55, 2021: 121, 2022: 91, 2023: 32, 2024: 32, 2025: 20, 2026: 22 |

Rows in = rows out: nothing is filtered. Years are the permit year for the two site exports and the application year for the NOIs.

- **Permit sites.** 12,472 rows are restricted-material permits (58 permits) and 2,383 are operator-ID permits (364 permits); 18 permits appear under both types, so there are 404 distinct permit numbers. Effective dates run 2017-05-09 to 2026-12-10 and expiration dates up to 2028-12-31; the 2 rows with permit year 2027 are effective 2026-11-13 and 2026-12-10. One timber permit (the 6-digit ID described below) holds 11,819 of the 14,855 rows (80%), so row counts are not a measure of local activity. 69 rows are exact duplicates in the kept columns and are kept as delivered. The 23 rows with no PLSS township, range or section are all beehive sites, consistent with the redaction above; they are kept with blank location.
- **Site conditions.** Condition codes by row: BURROW (Burrowing Pest Conditions) 1,701, PHENOXY (Phenoxy Conditions) 1,602, PARAQUAT (Paraquat Conditions) 22, BAITS (Restricted Bait Conditions) 17, Chlorpyrifos 1. The same timber permit holds 3,182 of 3,343 rows (all BURROW and PHENOXY); the other 38 permits hold 161 rows (PHENOXY 88, BURROW 33, PARAQUAT 22, BAITS 17, Chlorpyrifos 1). Effective dates run 2018-12-07 to 2026-10-21. 1,970 rows duplicate another row in the kept columns, because the free-text site columns that told them apart are dropped; they are kept as delivered. Every permit here also appears in the permit-site export. The PDF holds the condition text for these five codes only (it has no site list); the code and name columns are the only part carried here.
- **NOIs.** Application dates run 2020-07-29 to 2026-12-04. 282 of the 373 rows belong to one animal-premise permit issued by another county (prefix 24). 2 rows have no permit number, no site and no location (fumigant products, 2023); they are kept as delivered and cannot be tied to a permittee. 1 row is an exact duplicate in the kept columns.

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/calaveras-2017-2027.csv`, 403 permits (360 operator-ID, 43 restricted-material by the type on the latest permit year). By leading two digits of the permit number: 05: 389, 39: 9, 50: 2, 24: 1, 34: 1, 29: 1; see the join caveats for the odd ones.

## What each file is

- `calaveras-permit-sites.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. **Confidence: section-level permit locations.**
- `calaveras-rmp-site-conditions.csv`: Restricted-material permit sites with the condition code and name attached to each. Conditions are permit rules, not use. Location is the PLSS section. **Confidence: section-level permit locations; conditions only.**
- `calaveras-notice-of-intent.csv`: Notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Location is the PLSS section (Meridian, Township, Range, Section). **Confidence: planned, section-level.**

## Join caveats

- **Nonstandard permit numbers (kept as delivered).** 14 of 403 roster permits are not 7 digits starting with 05. One is 5 digits and one is 6 digits (the timber permit); neither will match the last 7 characters of a use record's owner id unless a loader pads or maps them, and the correct padded value is not known from these files, so none is guessed. The other 12 are 7 digits with another issuing county's prefix (39: 9, 50: 1, 34: 1, 24: 1) and are operators working local ground; they are kept and tagged with this county. No hyphenated ids appear in this delivery.
- **Same name under two ids.** 6 names appear under two different permit numbers (for example a 05 id and a 39 or 50 id, or an id written without its leading zero). Both rows are kept; the files do not say whether they are the same permit written two ways, and no ids are merged.
- **Name variants.** 28 permits list more than one operator name across years or sites (spelling, case, trade name, or a change of permittee). The roster keeps the name on the latest permit year, as the shared helper does for the other counties; 2 permit-site rows have a blank operator name and cannot be used for naming.
- **Test account.** One county test account (4 operator-ID rows, permit year 2023) is left out of the roster; its rows stay in the site file as delivered.

## Privacy

Dropped from the committed files: Location Narrative and Site Name (both site exports), Site Location and Site Name (NOI export). These are free-text descriptions that hold street addresses, road descriptions, parcel numbers and licence numbers: Location Narrative matched a street-address pattern on 1,211 permit-site rows and 37 condition rows, Site Name on 55 and 4 rows, and Site Location on 28 NOI rows (Site Name on 2). The trailing unnamed empty column in the two site exports is not written. These exports have no agent, address, phone, email, applicator or issuing-officer columns. Only the data sheet in each workbook was delivered (no `Search Criteria` sheet, so no county user is named), and no export footer lines were present. Operator (permittee) names are kept, as in the SLO, Yuba, Humboldt and Tuolumne archives; many are individual growers.
Cells in kept columns that matched an email, phone or street-address pattern: none.
Permittee names withheld: 0. None is named after a street address (including ordinal street names). Because no `Search Criteria` sheet or issuing-officer column came with this delivery, names could not be compared with the county's export user; no match was found by inspection of the roster, but that check is not complete.

## Reproduce

`python data/incoming/2026-12/normalize_calaveras.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo). The shared helper gained a `site_conditions` export kind (the conditions workbook headers its permit column `Permit #`) and an optional roster-only exclusion list; existing county scripts are unchanged.

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
