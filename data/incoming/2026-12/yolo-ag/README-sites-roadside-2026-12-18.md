# Yolo County Department of Agriculture: RMP permit conditions (request item 2, 2020-2026) and roadside spray program (2020-2022)

Two releases by email 2026-12-18: item 2 of the sites request (tracker row yolo-ag-sites), 3 workbooks; and
the roadside spray program request (tracker row yolo-ag-roadside), 6 files. The raw files are **not in git**;
they are held off-repo and identified by SHA256 in yolo-ag-2026-12-18-file-manifest.csv.
The earlier item 4 release (non-ag monthly summaries) is described in README.md in this folder.

Prepared, **not loaded**. Nothing here has been written to the database or changed the map.

Script: ../normalize_yolo_ag_sites_roadside.py <item2 folder> <roadside folder> (needs openpyxl and poppler's
pdfinfo/pdftotext; shared helper ../calagpermits_common.py, unchanged).

## Files here

| File | Rows | What |
|---|---|---|
| yolo-rmp-permit-conditions-2020-2026.csv | 28,165 | item 2: one row per RMP permit version and permit condition (2020-2021: 8,240; 2022-2023: 7,221; 2024-2026: 12,704) |
| yolo-roadside-monthly-summary-2020-2021.csv | 35 | roadside: CalAgPermits monthly summary export for permit 570000A (county agriculture department) |
| yolo-roadside-right-of-way-2020-2022.csv | 70 | roadside: monthly right-of-way use with the district written on each line (2020: 34, 2021: 32, 2022: 4) |
| yolo-roadside-right-of-way-district-splits-2020-2022.csv | 104 | roadside: one row per district named on a right-of-way line |
| yolo-roadside-pur-forms-2020-2022.csv | 35 | roadside: product lines from 14 scanned monthly summary PUR forms (2020: 7 pages, 2021: 5, 2022: 2) |
| yolo-roadside-source-crosscheck.csv | 76 | roadside: the three roadside sources side by side on month, EPA registration base, quantity and unit |
| yolo-ag-2026-12-18-file-manifest.csv | 9 files | file, bytes, type, rows or pages, text layer, sha256, release |
| normalize_summary_sites_roadside.json | | counts, dropped columns, withheld counts, cross-check, classification |

## Item 2: permit conditions

Despite the request item's name, this export is a permit-conditions search result, not a site list: it has
**no site, section or location columns**. All 28,165 rows are permit type RMP. 619 permit numbers, 677 operator
name spellings. By permit year: 2020 4,331; 2021 3,909; 2022 3,643; 2023 3,578; 2024 4,131; 2025 4,370; 2026 4,203.
The Search Criteria sheets give "Total Rows" of 8,240, 7,239 and 12,711; the 2022-2023 and 2024-2026 sheets hold
18 and 7 fewer rows than their footer says. The difference is not explained in the release.
**Confidence: high for permit and condition as delivered.** Classification: permit_conditions_roster.
Conditions are permit requirements (applicator rules, NOI, use reports, buffers, bee notification and so on),
not applications.

Operator roster for build/enrich_operator_names.py (one row per permit number, agent column blank):
../yolo-rmp-permit-conditions-roster-2020-2026.csv, **426 permits**, business, agency, ranch, farm and similar
operators. 76 of them are already in the existing Yolo roster ../yolo-2020-2026.csv (161 permits, names loaded
2026-12-16). 5 roster permits are six characters. 191 individual permits and 2 family-trust permits are left out.
Not loaded.

## Roadside spray program

All roadside rows are for permit 570000A, Yolo County Department of Agriculture, commodity right-of-way (code 40).

- yolo-roadside-monthly-summary-2020-2021.csv: the 35 lines are **identical** (month, product, EPA registration number, quantity, document number) to the 35 lines for permit 570000A already in yolo-monthly-summary-nonprod-2020-2026.csv from the item 4 release. Months covered: 2020-01 to 2020-03, 2020-11, 2020-12, 2021-01, 2021-05 to 2021-08, 2021-10 to 2021-12. No location. **Confidence: high.**
- yolo-roadside-right-of-way-2020-2022.csv: monthly use, January 2020 to January 2022, with a DISTRICT cell. A single number is a district; "4(120), 5(240)" gives the quantity for each district. All 23 lines with parenthesized splits add up to the line quantity (one cell, 2021-02 Matrix SG, is missing a comma between "4(240)" and "5(360)"; the parser handles it and keeps the cell as written). Districts are the county spray districts 1-6 drawn on the district map. They are not PLSS sections, and no coordinates are added. **Confidence: high for the lines as delivered; district is a coarse location.**
- yolo-roadside-pur-forms-2020-2022.csv: scanned DPR-PML-060 monthly summary forms, no text layer, scanned sideways; each page was rotated and read from the page image. Months: 2020-04 to 2020-10, 2021-01 to 2021-04, 2021-09, 2022-01, 2022-06. **Confidence: high** (typed/printed forms, clearly legible). No location.
- Yolo District Spray Map.pdf: a scanned county map titled "Yolo District Map". Reference only; not digitized and no geometry derived.
- Classification for all roadside datasets: monthly_summary_pur_overlap.

### Differences between the roadside sources

- 2020-01 Garlon 4 Ultra (62719-527): right-of-way workbook 320 QT, monthly summary export 360 QT.
- 2020-02 Reign (34704-50045): right-of-way workbook 260 QT, monthly summary export 320 QT.
- 2021-06 Telar XP (432-1561): right-of-way workbook 98 OZ, monthly summary export 96 OZ.
- 2020-04 MSO Concentrate: right-of-way workbook 34704-50029, 20 QT; PUR form 34704-50067-AA, 20 QT.
- 2022: the right-of-way workbook dates all four lines January 2022. The PUR forms put Accord XRT II 320 QT and Reign 180 QT in January 2022, and Roundup Pro Concentrate 280 QT and Reign 100 QT in **June 2022**. The June month on the form is kept for the form rows; the workbook rows are kept as dated.
- 2021-12 Esplanade EZ 120 QT and 2021-01 / 2021-02 / 2021-03 / 2021-04 / 2021-09 lines appear in the right-of-way workbook (and forms) but not in the monthly summary export. The PUR forms cover months the monthly summary export leaves out, and vice versa.

These differences are reported, not resolved; no value was changed.

## Privacy

- Item 2: dropped Agent Name, mailing address, city, state, zip, physical address lines, physical city/state/zip, phone, alternate phone, cell, fax and email. The trailing unnamed empty column is not written.
- Operator names: 191 permits whose operator is an individual are written as Private individual (withheld) (7,232 rows); 2 family-trust permits as Private landowner (withheld) (120 rows). 4 permits carry a personal name in some years and a business name in others; their personal-name rows are written as Private individual (withheld) (146 rows) and the business name is kept. One business name that is a street address is blanked (5 rows). One business name carried a former operator's personal name in parentheses; that parenthetical is removed (7 rows). The roster leaves out withheld permits.
- The Search Criteria sheets (they name the county export user) are not read into any output.
- The right-of-way workbook carries a personal name in its author metadata; the workbook is not committed and the name is not written. Roadside outputs name only the county department.
- Raw delivery files are never committed.

## Load

- public.applications: **not loadable** (loadable_to_applications: false).
  - Item 2 is permit conditions with no site or location and no use records.
  - The roadside files are monthly summaries. They have no map location beyond county spray districts, the monthly summary export repeats lines already in the item 4 file, and monthly summary lines largely duplicate CDPR PUR, which is already on the map. No ingest_* loader reads county permit-condition exports or roadside monthly summaries into applications.
- Operator names: the item 2 roster could be loaded later with the scoped operator-name loader after review. Not loaded. loaded: false.
- No map_agg rebuild or CELLS_KEY bump follows from this folder.
