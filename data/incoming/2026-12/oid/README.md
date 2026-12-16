# Oakdale Irrigation District: APAP annual reports 2020-2025 (PRA release)

Released by the Oakdale Irrigation District (OID) in answer to our Public Records Act request for
aquatic herbicide application records for district canals and laterals, 2020 to present (tracker row
`oid-canal-herbicide`). The district's responsive-documents letter is dated 2026-12-14; the records
arrived 2026-12-16 as a shared folder of 7 PDFs (176 MB, 1,881 pages): the letter and one Aquatic
Pesticide Application Plan (APAP) annual report per year, 2020 to 2025, filed under the State Water
Board's statewide NPDES permit for residual aquatic pesticide discharges.

Prepared, **not loaded**. The PDFs are scans (19-41 MB each) and are **not in git**; they are held
off-repo and identified by SHA256 in `oid-file-manifest.csv`.

| File | Rows | What |
|---|---|---|
| `oid-file-manifest.csv` | 7 | one row per released file: bytes, pages, pages with a text layer, SHA256 |
| `oid-page-inventory.csv` | 36 | one row per appendix of each annual report: page range, content, extraction status |
| `oid-mspur-2023.csv` | 129 | one row per product line of the 2023 DPR monthly summary pesticide use reports (Appendix B) |
| `normalize_summary.json` | | counts, months, products, water-area rows, checks |

Script: `../normalize_oid.py RELEASE_DIR` (needs poppler). It rebuilds every file here from the PDFs.

## What each annual report holds

Every report has the same appendices (page ranges in `oid-page-inventory.csv`):

- **A. Aquatic pesticide application logs.** Handwritten forms, one set per treatment: the district
  "Aquatic Pesticide Application Log" (date, location, GPS coordinates, product, water temperature,
  canal flow, start/stop time, application rate, concentration), a "Magnacide H Application Record"
  (EPA Reg. 10707-9: flow, concentration, gallons per hour, container start/used/remaining gallons),
  a best-management-practice checklist, treatment-monitoring sheets, notification sheets listing the
  laterals treated, and division maps of the treated reach. 2020: 217 pages; 2021: 218; 2022: 166;
  2023: 277; 2024: 284; 2025: 193.
- **B. DPR monthly summary pesticide use reports (MSPUR)** submitted to the county agricultural
  commissioners (operator permit 5003122 in Stanislaus and San Joaquin). Scanned printouts in 2020,
  2021 and 2022; a text layer in 2023; **2024 and 2025 have the divider page only, no reports**.
- **C/D. Sampling field reports and laboratory results** (receiving-water monitoring). Empty in 2024
  and 2025 (divider pages only).
- **E. APAP training log. F. APAP** for the following year (a text layer in most years; plan text,
  no application rows).

## Extracted: 2023 MSPUR (`oid-mspur-2023.csv`)

26 monthly reports, 129 product lines, January to December 2023: Stanislaus (11 reports), San Joaquin
(12), Calaveras (February only) and Tuolumne (February only, permit 5503122).

- Values are as printed: product name, EPA/California registration number, number of applications,
  total used and its unit (GA gallons, OZ ounces, LB pounds), commodity code and name, and area/units
  treated where printed. Amounts are **product amounts, not pounds of active ingredient**.
  `active_ingredient` is left blank; fill it from the DPR product label database by `epa_reg_no` at
  load time. No values are derived.
- Checks: every report parsed, line numbers run 1..n, and the applications on each report sum to its
  printed "Total Applications".
- Duplicate: page 289 is the San Joaquin November 2023 report (document WEB233833772), printed again
  on page 301. Its 4 rows carry `duplicate_of_page` = 301; skip them when loading (125 rows remain).
  **No Stanislaus November 2023 report is in the release**; page 289 sits where it would be.
- Rights-of-way rows (commodity 40) are the district's terrestrial ditch-bank and road spraying:
  Roundup Pro Concentrate, Dimension 2EW, Sapphire, Capstone, Milestone, Alligare Imox, Payload,
  Weedar 64, Clethodim, plus adjuvants (Target Pro-Spreader, Brandt M.S.O.) and P.C.Q. rodent bait.
- Canal rows (commodity 65000 WATER AREA, and one 13027 WATERCRESS row): Magnacide H (6 rows,
  1,183.4 gal in 2023), Teton Aquatic Algicide and Herbicide (4 rows, 315.5 gal), Cascade Aquatic
  Herbicide (2 rows, 1,134 gal) and Roundup Custom for Aquatic & Terrestrial Use (1 row, 9.3 gal on
  15 A). The other water-area rows give area units as "U" (unit code as printed, not interpreted).

## Pending (not transcribed)

- **Appendix A, all years:** the per-treatment handwritten logs are the canal-level application
  records (date, lateral/headgate, GPS, product, quantity). They are scanned handwriting; OCR does not
  read them, so they need manual transcription. Applicator names and signatures on the forms are not
  to be transcribed.
- **Appendix B, 2020-2022:** scanned MSPUR printouts (27, 26 and 27 pages). A test OCR dropped
  characters in registration numbers and amounts, so nothing is transcribed; manual transcription or
  a cleaner copy from DPR/the county is needed.
- Appendices C-F are not transcribed (no application rows).

## Not in the release

- MSPUR reports for 2024 and 2025, and sampling reports/results for 2024 and 2025 (dividers only).

Note: the 2020 report's Appendix F is the 2021 APAP, and the 2022 report's Appendix F is the 2023 APAP.
