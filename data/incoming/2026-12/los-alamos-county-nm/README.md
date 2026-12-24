# Los Alamos County, NM public-records release (2026-12-23): structural pest control invoices and services agreement

- Source: Incorporated County of Los Alamos, New Mexico, public-records release received 2026-12-23. One zip (SHA-256 `07a848ac3f302787d0f89af3e6692a514cd0d8075376a12bd5beb9006553c67f`) with 9 scanned PDFs, 458 pages.
- Raw files are held outside git and are not committed. `los-alamos-county-nm-file-manifest.csv` lists each PDF with its page count and SHA-256.
- Status: **nothing staged and nothing loaded.** The release has **no herbicide or pesticide application records**. NM `staging.state_records` stays at 2,923 rows, and the NM state page and map are unchanged.

## What the release is

Every page is a scanned image. The only text layer is the word REDACTED stamped over account numbers, so all pages were read by OCR (tesseract, 200 dpi) and checked against page images.

| File | Pages | Content |
|---|---|---|
| 261222-ID00002.pdf | 30 | 5 monthly invoices, Jan-Jun 2020 |
| 261222-ID00003.pdf | 43 | 7 monthly invoices, Jun-Dec 2020, and 1 one-page service-ticket invoice (#840573, Airport, 2020-11-03) |
| 261222-ID00004.pdf | 34 | 6 monthly invoices, Jan-Jun 2021 |
| 261222-ID00007.pdf | 11 | Services Agreement AGR22-20 with New Mexico Pest Control (Rentokil North America), effective 2021-11-10 through 2028-11-09, with Exhibit A compensation rate schedule |
| 261222-ID00010.pdf | 68 | 12 monthly invoices, Jan-Dec 2022 (invoice 156129C is missing pages 2-4 of 6) |
| 261222-ID00011.pdf | 72 | 12 monthly invoices, Jan-Dec 2023 |
| 261222-ID00013.pdf | 69 | 11 monthly invoices, Jan-Dec 2024, and 1 account statement dated 2024-11-01 |
| 261222-ID00014.pdf | 75 | 12 monthly invoices, Jan-Dec 2025 (Terminix letterhead) |
| 261222-ID00015.pdf | 56 | 8 monthly invoices, Jan-Aug 2026 (Terminix letterhead) |

In total: 73 monthly invoices, 1 service-ticket invoice, 1 account statement and 1 services agreement.

## Why nothing is staged

The invoices bill the County for **structural pest control** at County buildings: "Pest - Monthly Service", "Pest Control Maintenance", "PestFree365+ Maintenance", a few corrective visits ("Pest Service Corrective", "General Pest Control - Corrective", "Carpenter Ant Treatment - Corrective") and "Resale Items". The agreement covers monthly pest, termite and rodent control inside and around County facilities.

A billing line gives a service date, a County facility, a service description and a dollar charge. It does **not** give a product, active ingredient, quantity of pesticide, treated area or application method, and it does not say whether any pesticide was applied on that visit. Treating these lines as applications would overstate what the records show, so they are kept as billing lines and not staged.

The agreement's Section A.1.f says the contractor sends a service report after every service, listing the areas treated and the pesticide code, percentage and amount of each pesticide applied. **Those service reports are not in the release.** They are the records that would show applications.

The one-page service ticket (#840573) has a printed note saying the exterior was inspected and treated for general pests and bait was added to an exterior bait station. It names no product or amount, so it is documented here and not staged.

## Billing lines (documented, not staged)

`los-alamos-county-nm-pest-control-billing-lines.csv`: 2,846 lines.

- 2,757 lines from invoices (including the service ticket).
- 89 lines from the account statement of 2024-11-01. None of them repeats a charge on an invoice in the release (checked by service reference, and by facility, date and charge). The statement is the only record in the release of September and October 2024 services, and it also lists 10 charges dated 2024-03-31.
- By description (all lines): Pest - Monthly Service 2,699; PestFree365+ Maintenance 76; Pest Control Maintenance 55; Resale Items 7; Pest Service Corrective 4; General Pest Control - Corrective 4; Carpenter Ant Treatment - Corrective 1.
- Invoice service dates run from **2020-01-03 to 2026-08-27**.
- Invoice lines by service year: 2020: 458; 2021: 209; 2022: 424; 2023: 448; 2024: 381; 2025: 481; 2026 (Jan-Aug): 321; no readable date: 35.
- Charges on invoice lines add up to $180,107.68 before tax. These are service fees, not pesticide amounts.
- 41 County facilities are named, such as libraries, fire stations, senior and activity centers, ice rink, airport, golf course buildings and others.

`los-alamos-county-nm-applications.csv` has the application columns and **0 rows**.

## Confidence

**Medium.** The values come from OCR of scanned pages. Line counts were checked against the service lines and dates visible in the OCR text, and sample pages were checked against the images. Dollar charges are the pre-tax service charges as printed.

## Gaps

- No application records, service reports, product names or pesticide quantities.
- July-December 2021: no invoices in the release (the 2021 invoices stop with June 2021).
- September-October 2024: no invoices; only the account statement lists those charges.
- Invoice 156129C (October 2022) is missing pages 2-4 of 6, so only 17 of its lines are present.
- 35 lines have no readable service date because a hole punch or scan damage covers the date. The dates were left blank rather than guessed.
- 35 lines show only an address or an unreadable facility name, or an address shared by several facilities (for example the Ice Rink buildings). They are marked "Facility name not legible".
- On the July-August 2022 invoices the facility is printed only as a street. Where that street belongs to exactly one facility elsewhere in the release, the facility name was filled in from that match.
- Some invoice dates and totals were not read by OCR and are blank in the documents file.

## Privacy

Facility names only. Street addresses, technician and staff names, signatory names, account numbers and free-text notes are not included.

## Follow-up

A follow-up request could ask Los Alamos County (or its contractor) for the service reports required by Agreement AGR22-20 Section A.1.f, and for any herbicide application records for County roadsides, parks and rights-of-way. The invoices show structural pest control at buildings, not weed control.

## Files

- `../normalize_los_alamos_nm.py`: reads the release folder or zip, OCRs the pages, and writes the CSVs and summary.
- `los-alamos-county-nm-file-manifest.csv`, `los-alamos-county-nm-documents.csv`, `los-alamos-county-nm-pest-control-billing-lines.csv`, `los-alamos-county-nm-applications.csv`, `normalize_summary.json`.
