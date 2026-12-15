# CVWD spray records delivered 2026-12-14/15: triage and effort estimates

Nothing here is loaded (database loads are paused until the IO budget recovers). Raw PDFs stay off-repo. Page counts and file types are exact; the effort figures are estimates from sampling, and the OCR yield is measured on every unique scanned page. Lead chooses what, if anything, gets transcribed.

## What arrived

113 PDFs, 102 unique by content (11 byte-identical copies), 2,118 pages in total, 1,920 in the unique files. 95 unique files (1,811 pages) are scans with no text layer; 7 (109 pages) have a text layer.

| Group | Unique files | Pages | Text layer | Years | What it contains |
|---|---|---|---|---|---|
| Monthly herbicide spray sheets, named by month | 82 | 1,410 | no | 2020-01 to 2024-10, 2026-01 to 2026-12 (the 2026-12 file is 1 page) | one "Rules and equipment safety regulation for herbicide spraying" sheet per spray event: tank mix chart with the mix actually used handwritten in, date, truck, location (canal, drain or road) with a length in feet, wind, sometimes extra product amounts (R-11, Rodeo) in the margin |
| Same sheets, files named only by scan timestamp | 6 | 69 | no | first sheets dated 2025-03, -05, -06, -07, -08 (one 1-page file undated) | same form |
| Fiscal-year "Completed Irr. Spray Sheets" compilations | 2 | 171 | no | FY24 (122 pages), FY26 (49 pages) | same form, compiled; FY24 resembles the 2024 monthly files, FY26 may cover months not delivered separately |
| "5247 Grounds" pesticide daily use reports | 4 | 152 | no | 2022-2023 (one file), 2024, 2025, 2026 | handwritten "Pesticide daily use reports": date, city, well or site numbers, vehicle, products (Roundup, R-11, AquaMaster), amounts, site count; some pages are label-database printouts |
| 2026 Pesticide Safety Program | 1 | 9 | no (typed scan) | revised 2026-05 | policy text, product list (10 products) and a gallons-procured table for 2021-2024 |
| Product labels | 6 | 104 | yes | n/a | AquaMaster, Ecomazapyr 2 SL, Roundup Custom, Tri-Fol, Denali, R-11 |
| REI reference | 1 | 5 | yes | n/a | generic state guidance on restricted entry intervals, no CVWD data |

Duplicates: 11 files are byte-identical to another file in the release; all 11 are scan-timestamp copies of files also delivered under a month name. In addition, two bundle files repeat other files at page level (medium confidence, by page-image similarity): the April-June 2024 bundle (81 pages) equals the separate April, May and June files, and the January-March 2024 bundle (41 pages) equals the separate January and March files. That is about 122 pages that need not be read twice. No file is named for 2024-11 to 2025-12. The scan-timestamp files cover part of 2025 (March, May to August, from their first sheets), so 2024-11, 2024-12, 2025-01, -02, -04 and -09 to -12 have no file of their own; some may sit inside the undated scans or the FY26 compilation.

## Normalized (this PR)

| Output | Rows | Confidence |
|---|---|---|
| document inventory | 113 | high |
| page types for the unique scanned pages | 1,811 | medium |
| label products with registration numbers | 6 | high |
| gallons procured by year (program text) | 7 product-years plus 2023 "N/A" | high as printed; purchases, not use |

From the label text: AquaMaster and Roundup Custom are the same glyphosate (isopropylamine salt) product, EPA registration 524-343, 53.8 percent, 5.4 lb per gallon; Ecomazapyr 2 SL is imazapyr, 81927-22, 2 lb acid equivalent per gallon; Tri-Fol, Denali and R-11 are Wilbur-Ellis adjuvants with no active ingredient. The program lists ten products in all, including Rodeo, Zone Defense, Talstar and Scimitar GC; the last is flagged as a restricted-use product applied once in 2026 under a qualified applicator, so a permit and a use report for it should exist and are worth asking for.

## OCR trial (tesseract 5, 130 dpi, every unique scanned page)

- Printed template text reads cleanly: 1,641 pages were typed as spray sheets and 123 as daily use reports from keywords alone.
- The handwritten part does not read. Looking for any date on the page gave one on only about 4 to 22 percent of sheets per year, and one that matched the file's month on 1 to 10 percent. Names, locations and amounts came out as noise in the samples checked by eye. **Plain OCR is not usable for the content; it needs a person or a vision-model read with a human check.**
- 33 pages (some upside down) did not match on an upright pass.

## Effort to transcribe, by group

Estimates, not measurements. "Assisted" means a vision-model draft of each page with a person checking a sample and the amounts.

| Group | Pages to read | Fields wanted | By hand | Assisted | Confidence once done | Placeable on the map |
|---|---|---|---|---|---|---|
| Monthly spray sheets, all years | about 1,400 to 1,520 distinct sheets after removing the repeats | date, location text, length in feet, water gallons, AquaMaster gallons, surfactant ounces, wind, margin products and amounts | about 35 to 40 hours at 1.5 minutes a sheet | about 8 to 12 hours | dates medium to high; location text medium; amounts medium (crossed-out and rewritten numbers are common) | by name only: drains, channels and avenues with no coordinates or section numbers. Needs CVWD's channel and drain alignments to place |
| One year of those (a pilot, for example 2026, 192 pages) | 192 | same | about 5 hours | about 1.5 to 2 hours | same | same |
| "5247 Grounds" daily use reports | about 123 report pages | date, city, well or site numbers, products, amounts | about 4 hours | about 1.5 hours | date and city medium to high; site numbers and amounts medium | well and site numbers would need CVWD's site list; city level otherwise |
| Fiscal-year compilations | 171 | as for the sheets, after checking overlap | included above, but check for repeats first | | | |
| Program policy and procurement table | 9 | already keyed (7 procurement rows) | done | | high | no (purchases) |
| Labels and REI reference | 109 | none needed beyond what is keyed | done | | high | no |

Pounds: the AquaMaster gallons on a sheet would convert to glyphosate pounds at 5.4 lb per gallon of product (4.0 lb acid equivalent), a label-based calculation that would be flagged as derived, not reported. Imazapyr and surfactant amounts appear only in the margins or the procurement table.

## What would make this mappable

The sheets say where by name ("Ave 62 channel", a numbered avenue, a named drain) and give a length in feet, but give no coordinates. Nothing here ties them to PLSS sections. A follow-up request to CVWD for its stormwater channel and drain list with alignments (GIS or a table of the sections each crosses), and its well and site list, would let transcribed rows be placed on the map. Without that they are district-level use only (county-level in the aggregates), as the other utility deliveries have been.

## Privacy handling

Applicator and operator names and the handwritten signatures on the sheets and daily reports are not transcribed and nothing in this folder carries them. The program's approver and administrator names, manufacturer and emergency phone numbers and addresses on the labels, and truck and work-order numbers are left out. If sheets are ever transcribed, the output stays names-free and the raw scans stay off the repo.
