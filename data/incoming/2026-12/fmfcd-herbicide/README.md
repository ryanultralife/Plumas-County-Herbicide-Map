# Fresno Metropolitan Flood Control District: first rolling production (received 2026-12-23)

- Source: Fresno Metropolitan Flood Control District, California Public Records Act request of 2026-12-04 (records tracker id `fmfcd-herbicide`). The District's counsel sent the first production on 2026-12-23 with a one-page cover letter.
- Raw files are held outside git and are not committed, because the forms carry contractor names, signatures and free-text comments. `fmfcd-herbicide-file-manifest.csv` lists both PDFs with page counts and SHA-256.
- Status: **normalized, not loaded.** Nothing was written to the database and the map is unchanged.

## What the production is

One scanned PDF of 237 pages. Every page is an image, so each page was rendered and read by OCR (tesseract) and then read from the page image, because the handwriting does not OCR reliably.

| Pages | Document type |
|---|---|
| 233 pages | District "Pesticide Use Report" forms, filled in by hand by contractors. Two layouts: 121 on the facilities form and 112 on the rural-forms layout that also has agreement and work order numbers. Each form gives contractor, facility, treatment type, dates of application, acreage or treatment boundary, application method, chemicals used and quantity of chemicals used. |
| 3 pages (41, 54, 62) | "Aquatic Pesticides Permit Applicator Log" forms |
| 1 page (40) | Basin acreage table "2025 Undeveloped Basin Vegetation Spraying", attached to the page 39 report |

All reports are vegetation control. No EPA registration numbers are written on any form.

Pages 226-237 are second copies of pages 214-225 (same facility, work order, dates, acreage and products).

## Files

| File | Content |
|---|---|
| `fmfcd-herbicide-page-transcription.psv` | One line per page, as read from the page image ('|' separated). Input to the normalizer. Contractor names, signatures, and the comments, BMP and weather lines are not transcribed. |
| `fmfcd-herbicide-applications.csv` | 236 rows, one per report or applicator-log page: facility as written, facility code, dates, acres, method, products and quantities as written, work order or file number, agreement number, flags, confidence |
| `fmfcd-herbicide-area-parts.csv` | 403 rows, one per acreage part written on a form (boom / hand, aquatic / non-aquatic / terrestrial, mix) |
| `fmfcd-herbicide-products.csv` | 803 rows, one per product listed on a form, with the amount or rate as written and its basis |
| `fmfcd-herbicide-basin-table.csv` | 27 rows from the page 40 table (basin code and acres) |
| `fmfcd-herbicide-file-manifest.csv` | Source PDFs |
| `normalize_summary.json` | Counts and sums |

Regenerate from the repo root:

    python3 data/incoming/2026-12/normalize_fmfcd.py

## Records and date range

- 236 report rows. `record_status`:
  - **record**: 217
  - **duplicate copy**: 12 (pages 226-237)
  - **possible duplicate**: 5. Page 41 (aquatic log, 21.89 acres) matches page 39. Pages 211, 212 and 213 repeat the facility, work order and acreage of pages 200, 197 and 198. Page 193 repeats page 185 (same facility, work order, acreage and date). These are kept as rows and left out of the counts below.
  - **no application**: 2. Pages 54 and 62 are aquatic logs for a dry water body, with area, volume and mix all 0.
- Application dates on the 217 counted records run from **2020-03-09 to 2026-07-02**. 6 counted records have no date written (pages 32, 36, 76, 80, 82, 83); the date is left blank.
- Counted records by start year: 2020: 29; 2021: 25; 2022: 50; 2023: 21; 2024: 27; 2025: 34; 2026: 25; no date: 6.
- The request asked for 2020-present. The production has records for every year 2020-2026, but it is not known whether it holds every report for those years.

## Acres

- Counted records: **1,711.19 acres** as written, summing the acreage parts on each form. With the 5 possible duplicates it is 1,749.99 acres.
- Page 11 has no acreage written.
- On pages 177, 178 and 182 one area is written as "worth" (for example "100.4 worth") instead of acres. Those parts are kept as written and not counted as acres.
- Where a form splits acreage by boom and hand, or by aquatic and non-aquatic, the parts are summed for `acres_total`; the parts are in the area-parts file.
- Page 40 table: Unit B lists 13 basins adding to 12.77 acres, matching its printed total. Unit A lists 14 basins adding to 10.97 acres, but its printed total is 9.12. The values are kept as printed and the mismatch is not resolved. The table total printed for both units is 21.89 acres, which matches page 39.

## Products and active ingredients

Products listed on the counted records (number of records):

| Product as written | Records | Active ingredient |
|---|---|---|
| Glyphosate (product name as written) | 133 | glyphosate |
| Triclopyr (product name as written) | 121 | triclopyr |
| Milestone | 77 | aminopyralid |
| Esplanade 200 SC | 70 | indaziflam |
| AquaMaster (aquatic glyphosate) | 68 | glyphosate |
| Garlon 3A (aquatic triclopyr) | 50 | triclopyr |
| Roundup / Roundup Custom | 14 | glyphosate |
| Method | 11 | aminocyclopyrachlor |
| Methylated seed oil (MSO) | 61 | adjuvant |
| Activator 90 | 56 | adjuvant |
| No Foam A | 47 | adjuvant |
| Nonylphenol surfactant | 17 | adjuvant |
| Dyne-Amic | 11 | adjuvant |
| Dye | 1 | adjuvant |

The active ingredient for a trade name is the ingredient on that product's label; it is not written on the forms. "Aquatic glyphosate" and "aquatic triclopyr" are recorded as AquaMaster and Garlon 3A only when the form says aquatic; otherwise the generic name is kept as written.

## Amounts

Most forms write **mix rates** (for example "Milestone 7 oz/acre", "Activator 90 2 qts/100 gal water"), not the amount used. `amount_basis` in the products file says which:
- `rate per acre` or `rate per 100 gal water`: a rate as written.
- `as written (total or rate not stated)`: an amount with a unit but no basis written. Some of these are clearly totals (for example gallons on pages 7, 39 and 75-96), others look like rates with "/acre" left off (for example pages 51-65). They are not reclassified.
- `combined total for the herbicides, not split by product`: pages 140-151 give one amount for glyphosate and triclopyr together. It is not split.
- blank: no amount written for that product.

Because rates and totals are mixed and units differ, no single total of product used is given. The amounts as written are in the products file. Where the unit is written as "g" (pages 7, 126, 127, 130, 136) it is kept as "g (as written)".

## Confidence

**Medium.** The forms are handwritten scans. Each page was read from the page image and the transcription was checked against the images, but handwriting leaves some readings uncertain; those are flagged in `flags`. Illegible or blank fields are left blank.

## Not produced yet, per the cover letter

The cover letter says this is the District's first production of responsive, non-exempt records, that some records may be subject to exemptions, and that "additional records, as needed, will be made available on a rolling basis as they are identified and reviewed." It gives no list of withheld records and no dates for later productions. The District's December 14, 2026 letter said it anticipated a cost estimate once the volume was known; no cost estimate is in this production.

## Privacy

Facility codes and facility names only. Contractor, applicator, staff and signatory names, signatures, and the free-text comments, BMP and weather lines are not included. On pages 220 and 221 (and their copies 232 and 233) the facility line carried a qualifier that could be a personal name; only the facility code FCC is kept.
