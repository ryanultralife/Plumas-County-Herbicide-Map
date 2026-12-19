# Marin County Department of Agriculture: permits, sites and commodities, permit conditions, and notices of intent (2020-present)

Released by email 2026-12-18 (tracker row marin-ag-names-sites): 3 files. The raw files are **not in git**;
they are held off-repo and identified by SHA256 in marin-ag-file-manifest.csv.

Prepared, **not loaded**. Nothing here has been written to the database or changed the map.

## Files here

| File | Rows in | Rows out | Permits | What |
|---|---|---|---|---|
| marin-permit-site-commodity-2020-2027.csv | 1,278 | 1,278 | 82 | items 1 and 4: permitted sites and listed commodities, permit years 2020-2027 |
| marin-permit-conditions-sites-2020-2026.csv | 24 | 24 | 1 | item 2: 2,4-D/phenoxy condition on three sites of one permit, 2020-2026 |
| marin-notices-of-intent-2020-2025.csv | 13 pages | 13 | 1 | item 3: scanned notices of intent, one per page |
| marin-ag-file-manifest.csv | | 3 files | | file, bytes, type, rows or pages, text layer, sha256, role |
| normalize_summary.json | | | | counts, dropped columns, withheld counts, classification |

Rows in = rows out: nothing is filtered and no duplicate rows were removed.
By permit year (permit-site export): 2020 214, 2021 164, 2022 217, 2023 201, 2024 149, 2025 121, 2026 207, 2027 5.

Operator roster for build/enrich_operator_names.py (one row per permit number, name from the latest
version, agent column blank): data/incoming/2026-12/marin-2020-2027.csv, **69 permits**, all business,
agency, ranch, farm, vineyard or similar operators. The 13 permits whose operator is an individual are
left out. Marin is almost entirely unnamed today (3 of 2,539 mapped Marin applications carry a name in
data/operator_coverage.json), so this roster is the useful part of the release, but it has **not** been loaded.

## What each file is

- marin-permit-site-commodity-2020-2027.csv: permitted sites and commodities (1,251 operator-ID rows, 27 restricted-material rows). Not use records: no products, quantities or application dates. Location is the PLSS section the county lists (M, T, R, S); every row has one. No coordinates are added. **Confidence: high for permit, site and section as delivered; medium as evidence of where pesticides were applied, because permitted sites are not confirmed use.** Classification: permit_site_roster.
- marin-permit-conditions-sites-2020-2026.csv: permit conditions attached to sites (condition "2,4-D/Phenoxy Herbicides", permit 2100094, sites 01, 03, 04). The workbook's second sheet (condition text) is empty. **Confidence: high.** Classification: permit_site_roster.
- marin-notices-of-intent-2020-2025.csv: 13 DPR notices of intent to apply restricted materials, all for permit 2100094, all Nufarm Weedar 64 (2,4-D) on pastureland, proposed dates 2020-01-02 to 2025-02-28. The PDF is a scan with no text layer, and the forms are mostly handwritten. Tesseract OCR was too poor to parse, so each page was transcribed by reading the page image. 11 rows are **high** confidence and 2 are **medium** (pages 3 and 7, where the handwritten time is small or overwritten). The "total product used" box is blank on all 13 forms, so that column is left blank. The section/township/range boxes on the forms are blank, so the PLSS section is joined from the permit-site export on permit and site id (site 01 = M 04N 08W 28, site 03 = M 04N 08W 27, site 04 = M 03N 08W 1); the column section_source says so. Page 1 notices sites 01 and 03 together. Notices of intent are planned applications, not reported use. **Confidence: high/medium for what was noticed; medium as a record of what was applied.** Classification: planned_noi.

## Privacy

- Operator names that are individuals: 13 permits. Written as Private individual (withheld) in the permit-site file (155 rows) and left out of the roster. Business, agency, ranch, farm and vineyard names are kept.
- Dropped columns: Location Narrative and Site Name, which hold street addresses and, in a few cells, people's names. The trailing unnamed empty column is not written.
- Notices of intent: applicator name and address, submitted-by and received-by names and signatures, phone numbers, the street-address location line and received-stamp dates are not transcribed.
- The workbook metadata author fields are empty. The PDF metadata names only the scanner software.
- Raw delivery files are never committed.

## Reproduce

python data/incoming/2026-12/normalize_marin_ag.py <raw folder> (needs openpyxl and poppler's pdfinfo/pdftotext). It uses the shared helper calagpermits_common.py unchanged.

## Load

- public.applications: **not loadable** (loadable_to_applications: false). None of the three datasets is a pesticide use record: permit sites and conditions say what is permitted, and notices of intent say what was planned. No ingest_* loader reads permit-site rosters or notices of intent into applications.
- Operator names: the roster could be loaded later with build/enrich_operator_names.py --only incoming_local (or the scoped loader) after review. Not loaded. loaded: false.
- No map_agg rebuild or CELLS_KEY bump follows from this folder.
