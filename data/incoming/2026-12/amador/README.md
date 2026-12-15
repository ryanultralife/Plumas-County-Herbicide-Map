# Amador County: permit sites, NOIs, restricted-material permit list and monthly summary

CalAgPermits workbooks from the Amador County Agricultural Commissioner: `Permits 2020-2026` (operator-ID and restricted-material permit sites and commodities in one workbook, told apart by the Permit Type column), `NOI` (notices of intent, 2020-2026) and `Restricted Materials 2020 - 2026` (one row per restricted-material permit and year), received 2026-12-14, plus the monthly summary received 2026-12-10 (already described in the first version of this folder) and a 2-page PDF of permit-condition text that is reference only and is not read or committed. Source checksums (sha256) of the files as received:

| Source | sha256 |
|---|---|
| 1Permits 2020-2026.xlsx | `322c91d0179dc14f0a978f65e2e48d44790bbac33284018a720331d032d92927` |
| NOI Amador 2020-2026.xlsx | `53480b570dd740bd017e75ddcc62445698595ea09cbf12150a63af40f657855b` |
| Restricted Materials 2020 - 2026.xlsx | `8caeebfae41d88eb3401994cb5fa88e2ac2d895898a49e1cdc5499179773917f` |
| MonthySummaryResults.xlsx | `71fc6189e4e15ad9714ef71c389b0198cc2c7710256afa99bc56d948c1ad3716` |
| 2026 permit condition request.pdf | `704c527fb75cc17cb76485485afcd49688bd476a703bd1113098a32190f700fb` |

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `amador-permit-sites.csv` | 7,482 | 7,482 | 303 | 2020: 1,397, 2021: 1,754, 2022: 931, 2023: 1,024, 2024: 845, 2025: 785, 2026: 746 |
| `amador-notice-of-intent.csv` | 230 | 230 | 11 | 2020: 17, 2021: 52, 2022: 60, 2023: 58, 2024: 20, 2025: 15, 2026: 8 |
| `amador-rmp-permit-list.csv` | 151 | 151 | no permit number in the export (46 distinct permittee names) | 2020: 31, 2021: 26, 2022: 24, 2023: 25, 2024: 15, 2025: 18, 2026: 12 |
| `amador-monthly-summary-2022-2026.csv` | 52 | 52 | 1 | 2022: 14, 2023: 6, 2024: 16, 2025: 8, 2026: 8 |

Rows in = rows out: nothing is filtered. Years are the permit year for the permit-site and permit-list exports, the application year for the NOIs and the report year for the monthly summary.

- **Permit sites.** 3,954 rows are restricted-material permits (28 permits) and 3,528 are operator-ID permits (291 permits); 16 permits appear under both types, so there are 303 distinct permit numbers. Effective dates run 2018-10-22 to 2026-11-13 and expiration dates up to 2026-12-31. Every row has a township, range and section (Mount Diablo meridian, T04N-T08N, R09E-R16E); there are no beehive or other redacted rows. One permit issued by another county (prefix 09, a timber company) holds 2,454 of the 7,482 rows (33%), so row counts are not a measure of local activity. Three rows belong to a county test account (permit 9999999); they are kept as delivered and the test account is left out of the roster. 2 permit numbers are not 7 digits (they end in a letter) and are kept as delivered. No exact duplicate rows.
- **NOIs.** 11 permits; application dates run 2020-01-15 to 2026-08-20. Every row has township, range and section (T05N-T08N, R09E-R15E) and every permit also appears in the permit-site export. Restricted-material flag: 114 Cal, 15 Both, 101 None. One permit number ends in a letter and is kept as delivered. No exact duplicate rows.
- **Restricted-material permit list.** One row per permit and year with permit type, dates, employee and field-worker flags and the permittee name. The export has no permit-number column, so it cannot feed the roster or be tied to site rows without matching on names, which is not done here. Two rows are the county test account and are kept as delivered.
- **Monthly summary.** Unchanged from the first delivery (see below).

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/amador-2022-2026.csv`, 302 permits (test account 9999999 left out); by issuing-county prefix 03: 294, 39: 2, 05: 2, 34: 2, 09: 2. Permits issued by other counties are operators working local ground and are kept, tagged with this county. 0 permittee names were withheld: none matched a county export user or looked like a street address. Many permittees are individual landowners; their names are kept as in the other county rosters, and their addresses, phones and agents are not.

## What each file is

- `amador-permit-sites.csv`: Permit sites and commodities (operator-ID and restricted-material permits, one row per site and commodity). Township/range/section give a location at section level; there are no coordinates. These are permit sites, not use records. **Confidence: high for permit, operator and section; medium as a statement of where pesticides were actually applied (permitted site, not use).**
- `amador-notice-of-intent.csv`: Notices of intent filed before restricted-material or non-agricultural applications: permit, site number, section, product, EPA registration number, quantity, treated area and date. Planned applications, not reported use. **Confidence: high for what was noticed, medium as a record of what was applied.**
- `amador-rmp-permit-list.csv`: Restricted-material permit holders by year. **Confidence: county-level only, no location and no permit number.**
- `amador-monthly-summary-2022-2026.csv`: Monthly summary reports (non-production use such as rights-of-way, landscape and structural): product quantity per permit, month and commodity. No site or section, so they cannot become map dots. **Confidence: county-level only, no location.**

## Permit-condition PDF (not committed)

A 2-page county table of general permit conditions (name and text): phenoxy herbicides (no application from March 16 to October 15 within two miles of a cultivated commercial vineyard of another owner without county approval), general drift minimization for ground and aircraft equipment, aluminum and magnesium phosphide burrow fumigation, limited neonicotinoid use during bloom, the notice-of-intent requirement for non-agricultural applications, possession of the permit and NOI contents. It carries no site, permit or condition-code-per-site rows, so it does not fit the site-conditions layout used for Calaveras. It stays off the repo as reference text; the permit-site export has no condition columns to join it to.

## Overlap with CDPR PUR 2025

Monthly summary lines were matched against the CDPR 2025 PUR extract (records request #26-1234; see `../pur2025-statewide`) on permit number, EPA registration number, product quantity, unit and month. Matches are counted, not removed. The CDPR extract covers 2025 only, so 2024 and 2026 lines always show as not in CDPR; 2024 for this county is already on the map from CDPR's `pur2024.zip`, and CDPR has not released 2026. The permit-site, NOI and permit-list files hold no use quantities by date, so no overlap check applies.

| File | Mode | Lines by year (in CDPR 2025 / not) |
|---|---|---|
| `amador-monthly-summary-2022-2026.csv` | monthly | 2022 not in CDPR: 14; 2023 not in CDPR: 6; 2024 not in CDPR: 16; 2025 in CDPR: 8; 2026 not in CDPR: 8 |

## Privacy

Dropped from every committed file: agent names, mailing and physical addresses, phones, faxes and emails, applicator name, license and address, Submitted By, Entered By and Reviewed By, Issuing Officer, and the free-text Location Narrative, Site Name and Site Location columns (street addresses, road descriptions, parcel numbers); for the monthly summary also License #, License Type, Operator and SPCB Stamp #. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO, Yuba and Calaveras archives.

## Reproduce

`python data/incoming/2026-12/normalize_amador.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV (7-character ids; two end in a letter). No application rows are prepared in this folder (permit sites, NOIs and the permit list are not use records), so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
