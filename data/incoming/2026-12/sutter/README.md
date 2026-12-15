# Sutter County: permit sites and commodities, permit conditions, site conditions, and NOIs (2020-2026)

Sixteen CalAgPermits workbooks from the Sutter County Agricultural Commissioner, received December 2026: one permit-site and commodity workbook (2020 to 2026, all permit years in one file), seven yearly permit-condition workbooks (2020 to 2026), one restricted-material site-conditions workbook (named 2020-2026, see the caveat below) and seven yearly notice-of-intent workbooks (2020 to 2026). Every workbook also carried a `Search Criteria` sheet naming the county user who ran the export; those sheets are not read or committed. Source checksums (sha256) of the workbooks as received:

| Source | sha256 |
|---|---|
| 2020-2026 Site Conditions.xlsx | `cbe221e63e39f2ede2aaf8244c1a113aa287ea9efc11e2b5a998328c56ecce58` |
| 2020to2026.PermitSite.Commod.xlsx | `de1f14e544e6045ee815db4c078014f2bb43637005674252d035e3f472460d30` |
| 2020.PermitConditionsSearchResults.xlsx | `1afefadd6c5c8c83ee475312e5c0e2317b40fd1d30e3032b9ab48d1e955af00b` |
| 2021.PermitConditionsSearchResults (1).xlsx | `c8973caae4a2f4d096f286c05cf6cd3a56b8d336bce4a5383473b7976a30631f` |
| 2022.PermitConditionsSearchResults (2).xlsx | `17488eaa2f8708f89a972b04b9113054b7d57676a263c4daef98d03168faf276` |
| 2023.PermitConditionsSearchResults (3).xlsx | `b4f2bdd37ce77280e72e3439a50b46c94ac616de02154990edd92cf1d6b06901` |
| 2024.PermitConditionsSearchResults (4).xlsx | `6c0bc61de0e3dd6310fa43780da3ff86bc961bb0e55cf25390c1c18054dc113a` |
| 2025.PermitConditionsSearchResults (4).xlsx | `0cc80b6c1085dca19dd4d1d174436543954a4bfd761652f5507b03ff8416512f` |
| 2026.PermitConditionsSearchResults (6).xlsx | `8f6362766c0380475cf348c90617a250f86931d7e1d19dfc96716617b8d2d4cb` |
| 2020.NoticeOfIntent.xlsx | `73f12e7b275b5fd1cf1d38a16fe0c1f8c78fa50c6b92c5318c9394008acdf7ec` |
| 2021.NoticeOfIntent.xlsx | `46efb2b21eceb71755a111493f12b2fde238b4fe96a6f531e53b78713143092b` |
| 2022.NoticeOfIntent.xlsx | `098fe389b0b34e375d9881ef868c0010e3869d3fc1891ab55c7a2399c13da055` |
| 2023.NoticeOfIntent.xlsx | `7ddf7b7ad1b9fe5b266a8bd452be2f823b3b5ee8a95a2bccc7d81ad7bb88f784` |
| 2024.NoticeOfIntent.xlsx | `6fb88f08a6c414a74d1449711ae05c1f21e1252a5de1141ba45fbec5833594d9` |
| 2025.NoticeOfIntent.xlsx | `6311518ec8beab61636402a4d0308feb28e3105a4cea32b815223e06829ac78c` |
| 2026.NoticeOfIntent.xlsx | `1a9e731bfa063f80ebc665eb8660cfaa62ca05ff4ade419799a144abb293837b` |

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map. These are permits, conditions and planned applications, not use records: there are no pounds applied and no application-date use reports in this delivery.

## Files here

| File | Rows in | Rows out | Permits | By year (permit year; NOIs by application year) |
|---|---|---|---|---|
| `sutter-permit-sites.csv` | 135,342 | 135,342 | 1,072 | 2020: 18,206, 2021: 16,367, 2022: 15,555, 2023: 17,092, 2024: 23,065, 2025: 22,313, 2026: 22,744 |
| `sutter-permit-conditions.csv` | 27,126 | 27,087 | 1,104 | 2020: 3,445, 2021: 4,033, 2022: 3,805, 2023: 3,508, 2024: 3,772, 2025: 4,143, 2026: 4,381 |
| `sutter-rmp-site-conditions.csv` | 5,845 | 5,841 | 416 | 2019: 9, 2020: 5,831, 2021: 1 |
| `sutter-notice-of-intent.csv` | 57,979 | 57,978 | 579 | 2020: 9,136, 2021: 7,200, 2022: 5,944, 2023: 9,265, 2024: 8,362, 2025: 9,494, 2026: 8,566, no date: 11 |

Per-workbook row counts, duplicate counts and dropped columns are in `normalize_summary.json`.

## How duplicates were handled

Rows are compared on the whole raw row (every column, including the contact and staff columns that are dropped on output), so two rows that differ only in a dropped column are never merged. A raw row seen earlier, in the same workbook or an earlier workbook of the same kind, is removed.

- **Across workbooks: none.** No raw row appears in more than one of the seven yearly permit-condition workbooks or more than one of the seven yearly NOI workbooks. The yearly NOI workbooks do carry a few rows dated in a neighbouring year (for example 9 rows dated 2020 in the 2021 file); none of them repeats a row in the other file, on the whole row or on permit, site, date, EPA registration number, product, quantity and document number. The permit-site and site-conditions exports are single workbooks.
- **Within a workbook: 44 exact duplicate rows removed.** 39 permit-condition rows (all in the yearly condition workbooks), 4 site-condition rows and 1 NOI row. The permit-site workbook has none.
- **Not removed.** Rows that repeat on permit, site, product and quantity but differ somewhere in the raw row are real separate lines (for example one NOI document listing several products) and are kept. After the dropped columns are removed no kept-column duplicates remain in any file.
- The permit-condition and permit-site exports describe the same permit versions from two angles (7,456 permit-year-version combinations appear in both; the conditions list has 108 more, with no site rows). They are separate files and are not merged.

## What each file is

- `sutter-permit-sites.csv`: permitted sites and listed commodities by permit version: no products, pounds or application dates. 130,222 rows are restricted-material permits (952 permits) and 5,120 are operator-ID permits (201 permits); 81 permits appear under both. Location is the PLSS section the county lists (M, T, R, S) and every row has one; no coordinates are added. One permit holds 32,383 rows (24%) and the next two 15,301 and 5,715, so row counts are not a measure of local activity. **Confidence: section-level permit locations.**
- `sutter-permit-conditions.csv`: one row per permit version and condition code (general, dormant, phenoxy, 3 CCR 6426, NOI submission, operator ID and similar). Conditions are permit rules, not use. No location. 89 rows have a blank condition code. **Confidence: permit-level conditions only.**
- `sutter-rmp-site-conditions.csv`: restricted-material permit sites with the condition code attached to each (rice-field, runoff, leaching, school and fumigation codes). Section-level location on every row. **Confidence: section-level; conditions only.**
- `sutter-notice-of-intent.csv`: notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Section-level location (meridian, township, range, section) on every row; 55,248 rows name a product with an EPA registration number and 57,975 give a quantity. **Confidence: planned, section-level; not use.**

## Caveats

- **Site conditions do not cover the file name.** The workbook is named 2020-2026 but its rows are permit year 2020 (5,831), 2019 (9) and 2021 (1), with effective dates from 2019-05-13 to 2020-01-01. Site-level conditions for 2021 to 2026 are not in this delivery.
- **NOI end date.** Application dates run 2020-01-01 to 2026-10-26; 11 rows (4 permits) have no application date. The permit-site export has effective dates from 2020-01-01 to 2026-11-30 (expirations to 2026-12-31) and the condition export to 2026-12-08, so late-2026 permits are partial.
- **Nonstandard permit numbers (kept as delivered).** The roster has 1,102 permits; 59 of them are 7 characters ending in a letter (A, H, N, R, G, Q), mostly an H, A or N suffix. They are kept as written. A use record's owner id may or may not carry the suffix, so whether they join is not known from these files and nothing is guessed. 99 roster permits start with something other than 51 (58: 34, 04: 28, 06: 11, 31: 8, 34: 6, 57: 6, 11: 3, 43, 48 and 50: 1 each); they are kept as delivered and tagged with this county, and the files do not say whether a prefix other than 51 is another issuing county or a local numbering series. 5 permits in the site-conditions export and 12 in the NOI export have no permit-site row.
- **Letter case.** A few ids differ only in the case of the trailing letter between exports; the roster stores them upper-case once, and the data files are as delivered.
- **Name variants.** Operator names vary across years and exports for some permits (spelling, case, a spouse or business added). The roster keeps the name on the latest permit year, as the shared helper does for the other counties. 1 permit has no operator name anywhere and is not in the roster. The one roster row whose type reads as the site-conditions permittee label comes from the site-conditions export (its latest year); the other types come from the permit export.
- **No test accounts** were found by name or id.
- **Withheld names.** 2 permit numbers had a permittee name that matches, or may match (same first initial and surname), a county export user. Their names are blanked in every file (96 permit-site, 73 permit-condition, 1 site-condition and 15 NOI rows) and the permits are left out of the roster. No permittee name is a street address.

## Privacy

Dropped from the committed files: agent name, mailing and physical address, phone, alternate phone, cell, fax and email, and the issuing officer (permit exports); applicator name, license number, license type and address, the submitted-by, entered-by and reviewed-by users, and the free-text environmental-changes, mitigation and time-waiver fields (NOIs); and Location Narrative and Site Name (permit-site and site-condition exports) and Site Location and Site Name (NOIs), which are free-text site descriptions that can hold street addresses and parcel numbers. The trailing unnamed empty column is not written. No cell in a kept column matched an email, phone or street-address pattern. Operator (permittee) names are kept, as in the other county rosters; many are individual growers.

## Reproduce

`python data/incoming/2026-12/normalize_sutter.py <raw folder>` (the raw workbooks are git-ignored and stay off-repo). It uses the shared helper's existing readers, column drops and `site_conditions` kind from the Calaveras change; no helper code is changed here.

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster `data/incoming/2026-12/sutter-2020-2026.csv`. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it. The permit-site, condition and NOI files are reference data; loading them as site or planned-application tables would need a separate decision.
