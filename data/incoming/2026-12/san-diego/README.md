# San Diego County: permit sites, RMP site pesticides, RMP permit conditions and NOIs, 2021-2026

Twenty-four CalAgPermits workbooks from the San Diego County Agricultural Commissioner (Weights and Measures), received 2026-12-14: for each of 2021-2026, `NoticeOfIntent`, `PermitSiteCommodities` (operator-ID and restricted-material permit sites with commodities), `RMP Permit Conditions` and `RMP SiteCommoditiesPesticides` (restricted-material permit sites with the pesticides listed on each). Each workbook has one data sheet only (no `Search Criteria` sheet came with this delivery). Source checksums (sha256) as received:

| Source | sha256 |
|---|---|
| 2021 NoticeOfIntent.xlsx | `1a2db9f61c58dcc8e34ab96a5c60b0ae6892485f479efb35fab6cc73208fa1e0` |
| 2021 PermitSiteCommodities.xlsx | `7b9733d71b4946e909b9264404523494afa0ce122b6b9b8c5da89ae595164cc8` |
| 2021 RMP Permit Conditions.xlsx | `5de01a8903b568a85e1ca7d9937b4231041fd02943eb38077eb9b874b473b23a` |
| 2021 RMP SiteCommoditiesPesticides.xlsx | `e9c8dc35f37f7d313fbaf17aadc75241f2c13a181aa5c2134a5101d0f0f2e2b1` |
| 2022 NoticeOfIntent.xlsx | `1a5ec9a7a3bd2b99c7780e37a4c7abfd97db80ee723609b26a1a465b73843a42` |
| 2022 PermitSiteCommodities.xlsx | `fe7b2539640ba155223aa0d52803cbe5923f4053cfb2becf49d9d8517fdb0fcd` |
| 2022 RMP Permit Conditions.xlsx | `0ca30d63d6003add89fe4eba8c2a8dc4479c1ced8318b971bc253cb95cb8be83` |
| 2022 RMP SiteCommoditiesPesticides.xlsx | `069233cb7713a37fa42cf40a87a01d533284e4789cc84cb0e3db93890bb14ff9` |
| 2023 NoticeOfIntent.xlsx | `aab4b8ce4282148099436e31902ef5ccf9341180393ec5794ca38a459420f4bd` |
| 2023 PermitSiteCommodities.xlsx | `a8a1a1ee7a28595be601c153ccb3e1fb97bcff656ebefff88495152c4dbe2d58` |
| 2023 RMP Permit Conditions.xlsx | `2d8780eb2c5b559e326e33dbc0ae626f25b319023584bd8f11c7e978ab85006e` |
| 2023 RMP SiteCommoditiesPesticides.xlsx | `4b7abd68b95304bd8c6d307fa56177c8220d73208b34ca0cfc4fff7c599b6224` |
| 2024 NoticeOfIntent.xlsx | `f98ef70c9d17f6d62c4f36d7596f65de5c1bbaa4735e3b60721d26026d2d3e92` |
| 2024 PermitSiteCommodities.xlsx | `c44b218c20945a7f4d1d2a1bccb826799cf975f73de69c552e6bb621ad92efd9` |
| 2024 RMP Permit Conditions.xlsx | `425409b8a2f677ac0a53bc2b8c41b6a5d6e72e52e5215eb6f9b2dacd2f35df1f` |
| 2024 RMP SiteCommoditiesPesticides.xlsx | `8f7ef11a2773803719153e0a1221f527fd480d7034bfd49b3cde5ec52ae2d66b` |
| 2025 NoticeOfIntent.xlsx | `e0c84385fa83818963f8236a3b54a62096c1597a0c8420fc2021c0cdb36b0aea` |
| 2025 PermitSiteCommodities.xlsx | `5cd4920a18a51fbec23ad95d683fe70cd46e9c401f0cee93a429fb23a907848c` |
| 2025 RMP Permit Conditions.xlsx | `d99ff73f67360d7b972cee05a200e874b415aa537b092c9736046a01fc352400` |
| 2025 RMP SiteCommoditiesPesticides.xlsx | `69bd55ddbbac2fb60b604de46e70be25248d6cf5537368c2eb2d2058c7dabc68` |
| 2026 NoticeOfIntent.xlsx | `08de3e9ab78ac5451760d1711db5aa0a4a9c6b585a41d4a2c9e410e8eb19d0f0` |
| 2026 PermitSiteCommodities.xlsx | `21a97390295c58ee08c23fddeb48b3b087c8253678d720d40e8439f0dd2bcb97` |
| 2026 RMP Permit Conditions.xlsx | `29c57acdd9aad392335b54d16af512d8d03a223ec834fcd7f9a6ec6687ac3947` |
| 2026 RMP SiteCommoditiesPesticides.xlsx | `02bb6c505c401ad6b46968ba3b7f05a58f27c14f8d275a203651f7aaa87efd88` |

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By permit year (application year for NOIs) |
|---|---|---|---|---|
| `san-diego-permit-sites.csv` | 26,537 | 26,391 | 1,434 | 2021: 4,297, 2022: 4,463, 2023: 4,321, 2024: 4,458, 2025: 4,332, 2026: 4,520 |
| `san-diego-rmp-site-pesticides.csv` | 27,727 | 13,145 | 163 | 2021: 2,560, 2022: 2,739, 2023: 2,287, 2024: 1,933, 2025: 1,768, 2026: 1,858 |
| `san-diego-rmp-permit-conditions.csv` | 4,230 | 3,263 | 229 | 2021: 564, 2022: 581, 2023: 544, 2024: 488, 2025: 536, 2026: 550 |
| `san-diego-notice-of-intent.csv` | 11,004 | 11,004 | 119 | 2021: 829, 2022: 901, 2023: 573, 2024: 517, 2025: 3,233, 2026: 4,951 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/san-diego-2021-2026.csv`, 1,439 permits (1,286 operator-ID, 153 restricted-material by the type on the latest permit year). The 119 NOI permits are all already in the site exports, so the NOIs add no roster rows.

## How the overlapping workbooks were combined

1. **Yearly workbooks do not overlap.** Each workbook holds one permit year (NOIs: one application year; every NOI date falls in its workbook's year). Rows are stacked.
2. **Exact duplicates.** Rows identical in every delivered column (including the free-text columns dropped below) are collapsed: 146 in the permit-site export, 15 in the site-pesticide export, none in the other two.
3. **Versions of one permit year (RMP site-pesticide and permit-condition exports only).** These exports carry every saved version of a permit as a full set of rows, so versions of the same permit year overlap. Per permit and permit year only the current version is kept: the highest-numbered version with status Issued, else the highest-numbered version that is not a violation record. Removed: site-pesticide export 14,392 superseded-version rows, 174 violation-record rows (version -1, copies of sites already in another version) and 1 row of a newer draft version that was not issued; permit-condition export 940, 22 and 5. 121 and 148 permit years had more than one version. Where no version was Issued (12 and 19 permit years) the latest non-violation version is kept with its delivered status (Revised, InRevision or In Progress), so the status column must be read; one permit year that has only a violation record keeps it. The permit-site export has one version per permit year and needed no version step.
4. **Permit-site export vs site-pesticide export.** Both list the restricted-material permit sites; the second adds pesticide, formulation, method, applicator type and pest. After steps 1-3, 6,268 permit-year-site keys (permit, year, site id, M, T, R, S) are in both, 370 are only in the permit-site export and 37 only in the site-pesticide export. Both files are written because they carry different columns; use the permit-site file for the site list and the pesticide file for what is listed on each site.

## What each file is

- `san-diego-permit-sites.csv`: Permitted sites and listed commodities, not use records (no products, pounds or application dates). 18,006 rows are operator-ID permits (1,327 permits) and 8,385 are restricted-material permits (221 permits); 114 permits appear under both types. Effective dates run 2018-01-01 to 2026-12-03 and expiration dates up to 2026-12-31. Location is the PLSS section the county lists (M, T, R, S); no coordinates are added. 25,768 rows (97.6%) have a full section; the other 623 have no section, no commodity and no site status, and are kept with blank location. Row counts are not a measure of local activity: the largest permit holds 1,793 rows (6.8%). **Confidence: section-level permit locations.**
- `san-diego-rmp-site-pesticides.csv`: restricted-material permit sites with the pesticide, formulation, method, applicator type (a code such as PCB or Operator, not a name) and target pest listed on each. Pesticides are what the permit lists, not what was applied. All 13,145 rows have a PLSS section; 11,172 name a pesticide (1,973 do not). Effective dates run 2021-01-01 to 2026-10-20. **Confidence: section-level; permit listing only.**
- `san-diego-rmp-permit-conditions.csv`: restricted-material permits with the condition code, name and type attached to each (permit rules, not use). No site or location is in this export. 229 permits. **Confidence: permit-level conditions only.**
- `san-diego-notice-of-intent.csv`: notices of intent: applications the permittee planned, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Application dates run 2021-01-05 to 2026-12-31, so 58 rows are dated after this delivery and are plans only. Review status: 10,623 Approved, 377 Denied, 4 blank. Location is the PLSS section (Meridian, Township, Range, Section): 11,001 of 11,004 rows have one; 3 do not. 77 distinct EPA registration numbers. **Confidence: planned use, section-level.** The 2023 export has five extra columns (Toxic To Bees, Registration Expired, Electronic NOI Submittal Waiver, Time Waiver Issued and a waiver-reason column that is dropped); in the stacked file they are blank for the other years.

## Join caveats

- **Nonstandard permit numbers (kept as delivered).** In the roster 1,411 of 1,439 ids start with 37 (this county); 28 start with another issuing county's code (33: 11, 30: 10, 19: 3, and 36, 13, 39, 07 one each) and are operators working local ground, kept and tagged with this county. 9 ids are only 6 characters (7 start with 30, 1 with 33, 1 with 37); the loader pads to 7, and the correct padded value is not known from these files, so none is guessed. Ids carry a type letter after the county code (for example 37N, 37P, 37R), which the loader keeps.
- **Letter case.** Some NOI rows write the type letter in lower case (1,072 rows, for example 37p0074); the NOI file keeps them as delivered and the roster upper-cases ids (the loader does the same).
- **Same name under two ids.** 7 names appear under two roster ids. Both rows are kept and no ids are merged.
- **Name variants.** 62 permits list more than one operator name across years or sites (spelling, trade name or a change of permittee). The roster keeps the name on the latest permit year.
- **Names containing the word TEST.** The shared roster helper drops any name containing the word TEST as a test account. One real permittee (two permits, 41 site rows) has that word in its name, so the script masks it while the helper runs. No test accounts were found otherwise.
- **Operator names are already partly loaded.** The county's public permit-field layer already feeds `operator_names` for San Diego (96.7% of applications named in `data/operator_coverage.json`); this roster adds permits the layer lacks and is expected to move coverage by a small amount.

## Privacy

Dropped from the committed files: agent name, mailing and physical address columns, issuing officer, the free-text Location Narrative, Site Name and Site Location (they hold street addresses, parcel numbers and licence numbers), and in the NOI export applicator name, licence number and type, applicator address, Submitted By, Entered By, Reviewed By, Environmental Changes, Mitigation Notes and the time-waiver reason. The trailing unnamed empty column is not written. Cells in kept columns that matched an email, phone or street-address pattern: none. Permittee names withheld: 0 (none matched a name in the Issuing Officer or Reviewed By columns, and none looked like a street address). Names in Submitted By and Entered By (dropped) equal 31 permittee names; those are permittees' own web submissions or an agent's business name, not county staff, so they are not withheld. Operator (permittee) names are kept, as in the other county rosters; many are individual growers, and a few hundred are written as LAST, FIRST.

## Reproduce

`python data/incoming/2026-12/normalize_san_diego.py <raw folder>` (raw workbooks are git-ignored and stay off-repo). It uses the shared helper as it is on main and does not change it.

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.

---

## Supplemental CPRA #26-7881 direct-submitted NOIs (2021–2025)

A supplemental release from the San Diego County Agricultural Commissioner (CPRA #26-7881) containing **274** direct-submitted Notice of Intent (NOI) files (272 PDFs totaling **963** PDF pages, plus 1 `.docx` and 1 `.doc`; 965 total document pages). These are NOIs submitted directly to the County (paper/PDF DPR PR-ENF-126X forms, monthly multi-site pest-control schedules, internal AWM IPC 3 CCR 6618(b)(1) memos, CalAgPermits web printouts, and County AWM-217 phone forms) rather than exclusively through CalAgPermits.

**Classification:** `reference_or_monitoring_only` (planned notices of intent). **Not loaded** (`loaded: false`) and **not loadable into `public.applications`**, because NOIs record planned applications rather than confirmed pesticide use reports.

### Files added

| File | Description |
|---|---|
| `san-diego-noi-direct-26-7881.csv` | 1,698 normalized NOI records extracted from the 274 files (one row per NOI form page or per agency/permit block on multi-site monthly schedules). |
| `san-diego-noi-direct-manifest.csv` | Privacy-scrubbed manifest of all 274 source files with SHA-256 checksums, page counts, extraction methods, document types, row counts, and confidence labels. |
| `noi_direct_normalize_summary.json` | Machine-readable QA, OCR coverage, overlap, and privacy redaction summary (`loaded: false`). |
| `../normalize_san_diego_noi_direct.py` | Reproducible normalizer script (byte-for-byte deterministic on rerun). |

### Extraction, overlap, and confidence summary

- **Extraction & OCR coverage:** Of the 272 PDFs (963 pages), 70 were extracted from embedded text/AcroForm widgets only, 195 via Tesseract OCR (with automatic orientation correction for rotated scans), and 7 via mixed text+OCR (176 text pages, 789 OCR pages including stamped scans and the 1 DOCX + 1 DOC). Confidence breakdown across the 1,698 rows: **62 high**, **1,605 medium**, **31 low** (1 row flagged `needs_transcription`; the `.doc` file is a duplicate of its paired PDF whose form textboxes are extracted in the PDF row).
- **Overlap with `san-diego-notice-of-intent.csv`:** 38 unique `37X####` permit numbers were extracted (all 38 match `san-diego-permit-sites.csv`). Of those, **32** also appear in the CalAgPermits NOI export (`1,136` permit-overlap rows + `8` exact `WEB...` document-number matches), while **6** are **net-new permits** (`37N0343`, `37N1223`, `37R0009`, `37R0891`, `37R6302`, `37R7202`) accounting for **520** rows not present in the CalAgPermits NOI export. 50 rows are marked `Denied` (including no-RMP/expired-RMP denials).
- **Privacy scrubbing:** Private individual grower/landowner names are withheld as `Private landowner (withheld)` (17 rows); business, public agency, school district, park, golf course, cemetery, and ranch/farm entity names are retained. All individual applicator/PCA/QAL/QAC names and license numbers, county staff names and reviewer initials, street addresses, phone/fax numbers, emails, and raw filenames containing personal surnames are stripped (240 manifest labels redacted). Raw delivery files are never committed.
