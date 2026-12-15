# Shasta County: permitted sites (operator-ID and restricted-material permits, 2020-2026) and notices of intent

Two files from the Shasta County Agricultural Commissioner (public records request, received 2026-12-14): a **296-page text PDF** of permitted sites (printed from the county's CalAgPermits permit/site report; permit types RMP and Op-Id, permit years 2020-2026) and a **CalAgPermits NOI workbook** (notices of intent, 2,313 rows). The raw files are not committed. The PDF is a text PDF: it is read with `pdftotext -layout` (poppler), no OCR. The last 3 pages are the county's redaction log (110 redaction occurrences across 72 page entries, reasons "Privacy Information" and "no reason") and are not data.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `shasta-permit-sites.csv` | 26,424 parsed (the report header says 26,474) | 26,424 | 216 | 2020: 1,754, 2021: 2,999, 2022: 6,412, 2023: 3,632, 2024: 5,011, 2025: 3,456, 2026: 3,160 |
| `shasta-notice-of-intent.csv` | 2,313 | 2,313 | 59 | 2021: 4, 2022: 408, 2023: 450, 2024: 310, 2025: 512, 2026: 629 |

Nothing is filtered out. Rows in = rows out for both files.

- **Permit sites.** 24,878 rows are restricted-material (RMP) permits and 1,546 are operator-ID (Op-Id) permits. Each row is one permit, permit year and site. Columns kept: Permit Type, Permit Number, Permit Year, Operator, Site-ID, Size, Units, GIS Acres, M, T, R, S, and the PDF page (for tracing a row back to the delivery). Units are ACRES (26,066 rows), MISCELLANEOUS UNITS (190), SQUARE FEET (148) and TONS (10); 10 rows have no size or units (blank in the report). 3,255 rows have no GIS Acres value. The report repeats many rows: 13,887 rows are exact duplicates of another row in the kept columns (the free-text columns that told them apart are dropped), leaving 12,537 distinct rows and 12,080 distinct permit, year, site and section keys. Duplicates are kept as delivered. These are **permitted sites, not use records**: no products, pounds or application dates.
- **Notices of intent.** Application dates run 2021-12-06 to 2026-09-16. Each row is one product on one planned application. 17 rows have no meridian, township, range or section (16 belong to the three NOI-only permits listed below and carry no site; 1 belongs to another permit). 30 rows are exact duplicates in the kept columns. Report status: OK 2,233, ERR 75, INC 5, kept as delivered. 652 rows belong to one permit and 227 to another, so row counts are not a measure of local activity. Three NOI permits (4500001, 4500039, 4500251) are not in the permit-site PDF.

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest permit year's name, agent column blank): `data/incoming/2026-12/shasta-2020-2026.csv`, 219 permits (216 from the permit sites, 3 added from the NOIs and typed "NOI permittee"). By leading two digits of the permit number: 45: 212, 52: 3, and one each for 18, 29, 32 and 47 (other issuing counties' prefixes; all are 7 digits).

## What each file is, and confidence

- `shasta-permit-sites.csv`: permitted sites. Location is the PLSS section the county lists (Mount Diablo meridian, township, range, section); all 26,424 rows have a full township, range and section, and no coordinates are added. **Confidence: section-level permit locations (high for the fields as printed; the PDF-to-CSV parse is medium-high, see caveats).**
- `shasta-notice-of-intent.csv`: planned applications filed before restricted-material use, not confirmed use, and not loaded as applications. 2,296 of 2,313 rows have a full section. **Confidence: planned, section-level.**

## Extraction caveats (PDF)

- **Row gap.** The report header declares 26,474 rows; 26,424 were found, a shortfall of 50 (0.2%). Pages carry 92 rows when full and many pages hold fewer because wrapped text takes lines, so the gap is not explained by the file. It may be wrapped lines or redactions; it was not guessed at or filled.
- **Columns are located by text position.** Every row has a permit type, number, year, section and, for all but 10, a size. The Site-ID was found by its column position on each page; 178 rows where a long operator name runs into the Site-ID were split by pattern. Those splits and 2 odd Site-IDs are the least certain cells. Site-IDs are free-form (for example `4509696W`) and are as printed.
- **Operator names are cut at the PDF column width (about 35 characters).** At least these are visibly cut: `ENTERPRISE ELEMENTARY SCHOOL DISTRIC` and `MANULIFE INVESTMENT MGMT FARMLAND M` (the latter only on non-latest years). The roster takes the name on the latest permit year and does not complete cut names; 6 roster names are 34 characters or longer and may be cut.
- **Size glued to site text.** In 66 rows the free-text site name runs into the Size column (for example `...AVE R` then `11.0000`); the number after the text break was taken as the size. Where a size is also unsure the GIS Acres column is a cross-check.
- **Same permit under different names.** 21 permit numbers show more than one operator name across years (spelling, trade name, a change of permittee, or in a few cases a different business or person). The roster keeps the name on the latest permit year and no ids are merged.
- **County account.** Permit 4500001 is typed "NOI permittee" in the roster and is named for the county's own department; it looks like an internal account rather than an operator. It is kept as delivered and flagged here.

## Privacy

Dropped from the committed files: Location Narrative and Site Name from the PDF (free-text descriptions that hold street addresses, parcel numbers and landowner names; the narrative column shows addresses on many school and park rows), and from the workbook Site Location, Site Name and Environmental Changes (free text). The PDF has no agent, applicator, address, phone, email or issuing-officer columns, and the workbook has none either. The workbook's settings sheet and the PDF's report header name the county user who ran the exports; they were read only to withhold any permittee name matching that user, and neither is written anywhere. Cells in kept columns that matched an email, phone or street-address pattern: none. Permittee names withheld: 0 (no permittee matched the export user; none is an address-style name). Operator (permittee) names are kept, as in the Calaveras, SLO, Yuba, Humboldt and Tuolumne archives; many are individual growers.

## Reproduce

`python data/incoming/2026-12/normalize_shasta.py <raw folder>` with the NOI workbook and the permit-site PDF in the folder (needs `pdftotext` from poppler and `openpyxl`). It writes the two CSVs and `normalize_summary.json` here and the roster next to this folder. It uses the shared `calagpermits_common.py` as it stands on main; no shared code is changed.

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
