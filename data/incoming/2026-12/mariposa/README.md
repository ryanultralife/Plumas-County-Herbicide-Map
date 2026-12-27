# Mariposa County Department of Agriculture: permit sites, restricted-material permits and NOIs (request #26-1705)

Released 2026-12-16 on the county records portal: 25 files (3 CalAgPermits workbook exports, 21 redacted restricted-material permit PDFs, and one 1-page statement on non-production records). The raw files are **not in git**; they are held off-repo and identified by SHA256 in `mariposa-file-manifest.csv`.

**Operator names loaded 2026-12-27** (47 operator IDs, 589 of 1,294 mapped applications named; existing names unchanged; the 6-digit permit 220492 was skipped). Permit sites, permit conditions and notices of intent are **not loaded**: they are not use records.

## Counts checked against the delivery

| Item | Expected | Found |
|---|---|---|
| Files in the delivery | 25 | 25 |
| Restricted-material permit PDFs | 21 (2019-2026, nine operators) | 21 PDFs, 76 pages, permit years 2019/2020 to 2026, 9 permit numbers |
| Permits, sites and commodities export | 2,047 rows, 99 permits, 2020-2027 | 2,047 rows, 99 permits, permit years 2020-2027 |
| Restricted-material permit search results | 21 rows | 21 rows, 9 permits |
| Notice of intent export | 5 NOIs, 2024-2025, rodent bait | 5 rows, 3 permits, application dates 2024-08-23 to 2025-09-11, all rodent bait for ground squirrel |
| Non-production statement | no non-production site details | confirmed: the county says it has no records of non-production site or location details linked to the monthly summary reports |

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `mariposa-permit-site-commodity.csv` | 2,047 | 2,047 | 99 | 2020: 341, 2021: 286, 2022: 371, 2023: 318, 2024: 350, 2025: 174, 2026: 174, 2027: 33 |
| `mariposa-rmp-permit-list.csv` | 21 | 21 | 9 | 2019: 1, 2020: 3, 2021: 3, 2022: 4, 2023: 4, 2024: 2, 2025: 2, 2026: 2 |
| `mariposa-notice-of-intent.csv` | 5 | 5 | 3 | 2024: 1, 2025: 4 |
| `mariposa-file-manifest.csv` | | 25 files | | file, type, pages or rows, pages with a text layer (PDFs), sha256, content |
| `normalize_summary.json` | | | | counts, dropped columns, withheld counts |

Rows in = rows out: nothing is filtered and no duplicate rows were found. Years are the permit year for the permit exports and the application year for the NOIs.

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/mariposa-2020-2027.csv`, **22 permits**, all business, agency, ranch, farm or similar operators. By issuing-county prefix: 22 (Mariposa) 19, 24: 2, 55: 1. Permits issued by other counties are operators working local ground and are kept, tagged with this county. 100 permit numbers appear across the three exports; the 78 withheld permits below are left out.

## What each file is

- `mariposa-permit-site-commodity.csv`: Permitted sites and listed commodities (1,891 operator-ID rows and 156 restricted-material rows). Not use records: no products, quantities or application dates. Location is the PLSS section the county lists (M, T, R, S); every row has one, and no coordinates are added. One restricted-material row (permit 2200126, 2023) has no commodity; it is kept as delivered. **Confidence: high for permit, site and section as delivered; medium as evidence of where pesticides were applied, because permitted sites are not confirmed use.**
- `mariposa-rmp-permit-list.csv`: Restricted-material permits by permit year, with issue, effective and expiration dates. No site or location. **Confidence: high for the permit list; county-level only.**
- `mariposa-notice-of-intent.csv`: Notices of intent filed before restricted-material use: permit, site number, section, product, EPA registration number, quantity, treated area and date. All five are rodent bait (diphacinone-treated grain or pelleted bait) for ground squirrel. Planned applications, not reported use. **Confidence: high for what was noticed; medium as a record of what was applied.**
- `mariposa-file-manifest.csv`: Inventory of all 25 delivered files. File names that contain an individual permittee's name are written with the name replaced by a bracketed note; the SHA256 identifies the file.

## Restricted-material permit PDFs (inventoried, not transcribed)

Each PDF is one restricted-material permit. Page 1 (the permit face: operator, agent, addresses, permit conditions) is an image with no text layer on all 21 PDFs, and page 2 is an image on 9 of them. 46 of the 76 pages have a text layer. The later pages list permitted pesticides, sites with PLSS sections, commodities and conditions.

They are not transcribed here. The site lists repeat the sites and sections in the permit-site export for the same permit and year, with three exceptions where the permit-site export has no rows for that permit year: permit 2200123 (a pest control business, no sites in the export at all), and permit 2402017 in 2019/2020 and 2022. The PDFs also list the pesticides allowed on each site, which the exports do not carry. Transcribing those pages, including the image pages, is left for a later pass if the pesticide lists are wanted. **Confidence: inventory only.**

## Withheld names

78 of the 100 permit numbers have their permittee name withheld:

- 77 permits whose permittee is an individual (a person's name). Other county rosters kept individual grower names; for this delivery individual names are left out.
- 1 permit whose permittee matches the county export user named on the `Search Criteria` sheets. That permittee is also an individual.

Their names are blanked in every output (540 permit-site rows, 8 restricted-material permit-list rows, 4 NOI rows) and the permits are left out of the roster. The rows, permit numbers, sites and sections are kept. The 22 kept names were checked by inspection; the normalizer also stops if a kept name has no business word or a withheld name has one. No permittee is a business named after a street address.

## Privacy

Dropped from the committed files: agent name, physical address, city, state and zip (permit-site and permit-list exports); and Location Narrative and Site Name (permit-site export) and Site Location and Site Name (NOI export), which are free-text site descriptions that hold street addresses and road names. The trailing unnamed empty column in the two permit exports is not written. The `Search Criteria` sheets (they name the county export user who ran each export) are read only to compare permittee names against the export user, and are never written. The non-production PDF carries an author name in its metadata; the PDF is not committed and the name is not written. The workbook metadata author fields are empty. Cells in kept columns that matched an email, phone or street-address pattern: none. A scan of every committed output found no withheld name, agent name, physical address or county export user name.

## Reproduce

`python data/incoming/2026-12/normalize_mariposa_ag.py <raw folder>` (needs openpyxl and poppler's pdfinfo/pdftotext). It uses the shared helper `calagpermits_common.py` unchanged.

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
