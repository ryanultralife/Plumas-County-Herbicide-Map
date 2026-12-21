# Orange County Water District: monthly pesticide use records, January 2020 to July 2026

Released by the Orange County Water District and retrieved 2026-12-15. The release holds 93 files:
65 monthly "Pesticide Use Record" sheets in year folders 2020-2026 (photos of handwritten forms, and
scanned PDFs), and 28 files at the top level.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers.

| File | Rows | What |
|---|---|---|
| `ocwd-pesticide-use-2020-2026.csv` | 96 | one row per product amount written on a monthly sheet (91 sheet rows; 5 rows carry a second amount) |
| `ocwd-monthly-sheets.csv` | 65 | one row per monthly sheet: report month, rows, blank or not |
| `ocwd-file-inventory.csv` | 93 | one row per released file: role, duplicate relationship, SHA256 |
| `ocwd-sheet-transcription.txt` | | the readings of the sheets, one line per product amount, as the normalizer reads them |
| `normalize_summary.json` | | counts, date range, months without a sheet, duplicate checks |

Script: `../normalize_ocwd.py`. Run it with the raw release folder to fill and check the SHA256 values
and the byte-identical groups; without it the outputs are the same except the hash columns.

## What the sheets record

Each sheet is one month's "Pesticide Use Record" for OCWD basin maintenance, kept by the maintenance
contractor. Columns: AREA, Date(s), Chemical Used, EPA #, TOTAL OZ., MIX 0/0, SF/ACRES, COUNTY.
The header lists Roundup Custom (#524-343), Ranger (#524-517) and Garlon 4 Ultra (#62719-527).
Blank months are marked with a slashed zero.

- **Rows:** 96 product-amount rows on 35 sheets; 30 sheets are blank (no use that month).
- **Dates:** applications run from 2020-01-14 to 2026-04-22. Sheets run from January 2020 to July 2026.
- **Products:** Roundup Custom 86 rows (10,140 oz), Ranger Pro 7 rows (665 oz), Triclopyr 4 (EPA 81927-11) 3 rows (217 oz).
- **Amounts** are product fluid ounces as written in the TOTAL OZ column, **not pounds of active
  ingredient**. No pounds are derived. Seven amounts are written without "oz"; the column heading is TOTAL OZ.
- **Treated area** is kept as written and parsed where it is an acre or square-foot figure. "Point",
  "Spot" and "Stump" are treatment types, not areas. One row says "100'" (feet).
- Two sheets carry a handwritten total (February 2021: 1,150 oz; February 2022: 310 oz). Both match the row sums.

## Duplicates between the top level and the year folders

All 28 top-level files repeat year-folder sheets; none adds a month.

- 2 are byte-identical copies: `Image_20251201_0004.pdf` and `OCWC July Chem.pdf`.
- `Image_20260408_0002.pdf` has the same page image as `2026/Image_20260408_0002.pdf`, but the file bytes differ.
- 21 are email-portfolio PDFs whose attachment is the year-folder photo, rotated 180 degrees and mirrored.
- `Aug 2024 chem report..pdf` holds a nested copy of `2024/scan20240903_0001.pdf` (byte-identical).
- `November 2024 chemical report.pdf` and `.msg` both attach the November 2024 photo.
- `OCWD  Basin Maintenance 1542 July 2024.pdf` attaches the July 2024 sheet and a basin maintenance
  table. The table and the email text list crew activities (string trimming, hand weeding, one
  "herbicide application" mention) with no product or amount, so nothing from them is transcribed.

## Months without a sheet

No sheet was released for 2020-02, 2021-01, 2021-07, 2021-09, 2021-11, 2022-11, 2022-12, 2023-03,
2023-04, 2023-05, 2023-07, 2024-06, 2025-08 and 2026-01 (14 months). These are gaps in the release,
not recorded zero-use months.

## Anomalies

- Five 2020 rows carry two amounts with different mix percentages (for example 170 oz at 2% and 40 oz
  at 20%). Each amount is its own row, with `amount_index` 2 on the second.
- `2024/January 2024.jpg` and `2024/March 2024.jpg` have the header year written 2023. The March row is
  dated 3/1/24, and the files sit in the 2024 folder, so both are taken as 2024. January 2024 is blank.
- County as written is Orange on 80 rows and Riverside on 16. Six Prado-site rows (May 2022, December
  2025, March 2026, April 2026) say Orange, while other Prado rows say Riverside. Kept as written and flagged.
- The two December 2024 Triclopyr 4 rows have no treated area.
- "OCWD office" (May 2020) is written with county Riverside.
- The header order and agreement numbers change from WO#1 / Order #514722 to WO#2 / Order #522203 from
  September 2025. These are contract references, not use data.

## Mappability

Sites are basin and area names (Conrock Basin, Huckleberry Basin, Santiago Basin, Five Coves Marsh,
Prado sites and others), with a county as written. There are no coordinates or section numbers.
Sites can be placed only approximately, by matching names to OCWD basin locations later.

## Confidence

**Medium.** The sheets are handwritten and plain OCR does not read them reliably, so every sheet was
read by eye from an upscaled image. There was no independent second reading. Doubtful cells were
re-checked on zoomed crops, which corrected the June 2020 second amount (200 oz, not 20) and some
July 2020 dates and area names. Blank sheets were checked by eye as well.

## Privacy

The email wrappers carry sender and recipient names, email addresses and phone numbers. None of that
is in these outputs; top-level files appear by file name only. The sheets carry no personal names.
No raw files are committed.

## Overlap check against state PUR rows (2026-12-21)

The site database holds 71 CDPR PUR rows with Orange County Water District as the operator
(permit 303071; 2020: 3, 2022: 12, 2023: 14, 2024: 25, 2025: 17). All are Orange County, all are
monthly summary rows dated the 1st of the month, and none has coordinates. Their products are
Lifeline (glufosinate-ammonium, 30 rows), Sureguard / Sureguard SC / Alligare Flumigard SC
(flumioxazin, 30), Roundup QuikPro (glyphosate, monoammonium salt, 9 rows in January-May and
October 2024 and March-May 2025), Suppress (capric acid, 1) and Sedgehammer+ (halosulfuron-methyl, 1).
No PUR row for this operator reports triclopyr.

Each of the 96 sheet rows was compared with those PUR rows on county, month, product or active
ingredient, and amount. The result is in `ocwd-pur-overlap-check.csv`, one line per sheet row.

| Classification | Rows | Rule |
|---|---|---|
| overlap | 0 | no sheet row matches a PUR row on product or active ingredient and amount |
| ambiguous | 8 | glyphosate rows in February-May 2024, the same months as PUR Roundup QuikPro rows; the products differ (Roundup Custom vs Roundup QuikPro) and the units differ (fluid ounces of product vs pounds of active ingredient), so overlap can be neither confirmed nor ruled out |
| non-overlap | 88 | triclopyr rows (3), and glyphosate rows in months with no PUR glyphosate row for this operator |

By county as written: Orange 74 non-overlap and 6 ambiguous; Riverside 14 non-overlap and 2 ambiguous.

Amounts cannot be compared directly: the sheets give fluid ounces of product and PUR gives pounds of
active ingredient, and no pounds are derived here.

**Not loaded.** None of the 96 rows is in the database. The non-overlapping rows also stay unloaded:
they have no coordinates, so they could only be county-level records; their amounts are fluid ounces
of product; and the repo has no loader for this source. Loading them as a new source would also need
`build/gen_county_summary.py` to stop listing them as "received, not loaded", or the county panel
would count them twice. They remain listed in `data/county_summary.json` as received, not loaded,
and are shown in the county panel as held records.
