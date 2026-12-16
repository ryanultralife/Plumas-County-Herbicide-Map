# Mendocino County: permit sites and commodities, restricted-material permit conditions, and NOIs (2020-2026)

Three CalAgPermits workbooks from the Mendocino County Agricultural Commissioner, received December 2026, each covering 1/1/2020 to 12/15/2026. Every workbook also carried a `Search Criteria` sheet naming the county user who ran the export; those sheets are not read or committed. Source checksums (sha256) of the workbooks as received:

| Source | Data sheet | sha256 |
|---|---|---|
| Permit Site Commodities Export 1-1-2020 to 12-15-2026.xlsx | PermitSiteCommSearchResults | `16f993032264e3b34c390858929a2e5d51ae49ed3359651d5610874eb38e4b75` |
| RM Permits Site Conditions Export 1-1-2020 to 12-15-2026.xlsx | PermitConditionsSearchResults | `ac6f9238b852abc4ba36e27ff9c0dd500a65a16f167a4d57c8a534f5e77aab37` |
| Notices Of Intent 1-1-2020 to 12-15-2026.xlsx | NoticeOfIntent | `c79f028ee544b530fd1bf233d1271c607712aca25c396ddf0fd2f676b5f8224a` |

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map. These are permit sites, permit conditions and notices of intent (planned applications), not use records: there are no pounds-applied use reports in this delivery.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `mendocino-permit-sites.csv` | 2,609 | 2,609 | 640 | permit year 2019: 4, 2020: 90, 2021: 195, 2022: 155, 2023: 79, 2024: 173, 2025: 638, 2026: 1,275 |
| `mendocino-permit-conditions.csv` | 29 | 29 | 19 | permit year 2019: 3, 2021: 3, 2022: 1, 2023: 2, 2024: 11, 2025: 2, 2026: 7 |
| `mendocino-notice-of-intent.csv` | 59 | 59 | 6 | application year 2020: 21, 2021: 19, 2022: 10, 2023: 3, 2024: 2, 2025: 0, 2026: 4 |

No exact duplicate rows were found in any workbook, and no two rows became identical after the dropped columns were removed, so nothing was removed. Dropped columns and counts are in `normalize_summary.json`.

Operator roster for `build/enrich_operator_names.py --only incoming_local`: `data/incoming/2026-12/mendocino-2020-2026.csv`, 641 permits, names only, agent column blank. By issuing-county prefix: 23 (Mendocino) 637, 49: 2, 54: 1, 58: 1. By permit type label: Op-Id 622, RMP 18, NOI permittee 1. 643 distinct permit numbers appear across the three files; the 2 withheld permits below are left out.

## Notes and anomalies

- **File name vs content.** The workbook named "RM Permits Site Conditions Export" has the `PermitConditionsSearchResults` sheet: one row per restricted-material permit and condition code, with no site or location columns. It is written as `mendocino-permit-conditions.csv`, the same layout as the Sutter permit-conditions file. 5 of its 29 rows are "Custom" conditions with blank condition code and name; they are kept as delivered. 3 of its 19 permits (all restricted-material) are not in the permit-site export.
- **Permit sites.** 2,493 rows are operator-ID permits and 116 are restricted-material permits. Issue dates run 2020-01-01 to 2026-12-10, effective dates from 2019-01-01, expiration dates up to 2028-12-31. The 4 rows with permit year 2019 are multi-year permits still in effect in 2020. Commodities are led by forest/timberland (1,125 rows), wine grapes (632) and cannabis (358).
- **NOIs.** 59 rows cover 58 document numbers (one document lists two product lines) from 6 permits; one permit accounts for 39 rows. Report status is OK 41, INC 12, ERR 6; 4 rows are drafts (Sub Status DFT), kept as delivered. Two draft rows have no product. Most rows are rodenticide or other baits; herbicide rows are few (paraquat, a broadleaf turf herbicide, one aquatic algaecide). There are no 2025 NOIs. Application dates run 2020-02-13 to 2026-11-02.
- **Nonstandard permit numbers (kept as delivered).** Of the 641 roster permits, 543 are 7 digits, 55 are 6 digits plus a trailing letter (for example `230199A`), and 43 are 6 digits. A PUR owner id ends in the permit as 7 characters, so the 6-digit ids and possibly the letter-suffixed ids will not line up with the last 7 characters unless the loader knows how Mendocino ids are written in PUR. The mapping is not known from these files, so none is guessed; confirm with a read-only check of Mendocino PUR owner ids at load time. 4 permits carry another county's prefix (49, 54, 58) and are kept, tagged with this county.
- **Meridian.** 3 permit-site rows use meridian H (Humboldt) rather than M (Mount Diablo); they are kept as delivered.
- **No test accounts** were found by name or id. Names beginning "TESTA" are a surname.

## Mappability

- Permit sites: all 2,609 rows have meridian, township, range and section (section level; no coordinates). 2,518 distinct permit-year-site combinations.
- NOIs: 58 of 59 rows have meridian, township, range and section; the one row without is a draft.
- Permit conditions: no location columns, so county level only.
- Nothing here is an application record, so there are no application rows to map.

## Confidence

High for permit number, operator name and PLSS section as delivered by the county. Medium as evidence of where pesticides were applied, because permits and notices of intent show permitted sites and planned applications, not confirmed use. Low for the NOI set as a picture of county activity: 59 rows from 6 permits is a small subset.

## Withheld names

2 permit numbers had permittee names withheld. One business name is the street address of its site (street-address business name). One ranch name shares the surname of a county issuing user, and the agent on that permit carries the same surname, so a staff match could not be ruled out. Their names are blanked in the permit-site file (2 rows) and the permits are left out of the roster. Neither permit appears in the conditions or NOI files.

## Privacy

Dropped from the committed files: agent name, physical address, city, state, zip and the issuing officer (permit-site and permit-condition exports); applicator license number, the reviewed-by user and the free-text environmental-changes field (NOIs); and Location Narrative, Site Name and Site Location, which are free-text site descriptions that hold street addresses. This delivery names the physical address column `Physical Address`; it is added to the drop set in `normalize_mendocino.py`, and the shared helper is unchanged. The trailing unnamed empty column is not written. No cell in a kept column matched an email, phone or street-address pattern, and no physical address or issuing-officer value from the source appears in the committed files. Operator (permittee) names are kept, as in the other county rosters; many are individual growers.

## Reproduce

`python data/incoming/2026-12/normalize_mendocino.py <raw folder>` (the raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster `data/incoming/2026-12/mendocino-2020-2026.csv`, after checking how the 6-digit and letter-suffixed permit ids appear in Mendocino PUR owner ids. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it. The permit-site, condition and NOI files are reference data; loading them as site or planned-application tables would need a separate decision.
