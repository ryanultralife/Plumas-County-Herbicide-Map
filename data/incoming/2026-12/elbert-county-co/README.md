# Elbert County (CO) CORA release: J.Rick right-of-way herbicide invoices, 2025 ROW schedule and related documents

- Source: Elbert County, Colorado, response to a Colorado Open Records Act (CORA) request. 33 files: 25 J.Rick contractor invoices with job reports, the executed 2025-004 noxious weed control contract, the J Rick bid submission, the 2025 ROW spray schedule workbook, the 2022 Noxious Weed Management Plan, the 2022 advisory board bylaws, and three "Weed Spraying completed as of" map images.
- Manifest: `elbert-county-co-file-manifest.csv` (SHA-256, size, pages). All 33 raw files matched their manifest SHA-256.
- Raw files are held outside git and are not committed.
- Colorado is outside California, so the application and schedule rows go to the 50-state staging layer (`staging.sources`, `staging.state_records`) only. Nothing was loaded to `public.*`.

## What the release is

Each invoice PDF starts with a J.Rick invoice page, then an Agterra "Job Report" page for one treatment area (start and end dates, number of applications, volume, distances logged and treated, mapped acres, costs, target weeds and chemicals), then one page per Spray Logger application (rig, tank mix, volume, distances, mapped acres, a chemical table with EPA numbers, rates and quantities used, work days and weather). Invoice 207775 is "Round 2 - 2025" and names no area; its job report and Application 1 share a page, and Application 1 continues on the next page.

All invoice, job report and application pages are scans and were OCR'd with tesseract 5.5 (two passes per page: plain grayscale and a thresholded copy for the light-gray application pages).

## Page and invoice tally

| item | count |
|---|---|
| Released files | 33 (all SHA-256 match) |
| Invoice PDFs | 25 (203165 to 207775), 323 pages |
| Invoice pages parsed | 25 of 25 |
| Job report pages parsed | 25 of 25 |
| Application pages parsed | 273 applications, plus 1 continuation page |
| Invoice pages not parsed | 0 |
| Invoices that became rows | 25 of 25 |
| Logger applications | 273 |
| Application x product rows | 580 |
| Invoice billing lines | 90 |
| Job-level target rows | 196 |

Other PDFs: contract 8 pages, bid 18 pages, plan 14 pages, bylaws 4 pages (367 PDF pages in total).

## Checks

- For all 25 invoices, the billing lines add up to the invoice total. The 25 invoice totals add up to $324,347.03.
- For all 25 jobs, the number of application pages parsed equals the "Applications" count on the job report.
- For all 25 jobs, the mapped acres, treated miles and volume summed over the applications match the job report totals (within rounding).
- Product quantities summed over the applications match the job report chemical totals and the invoice product quantities (within rounding; invoice 203741 dye 0.05 gal billed vs 0.09 gal logged).
- 579 of 580 product rows have quantity x price equal to the printed chemical cost. The one exception (invoice 206059, application 10, adjuvant) had a split OCR figure; the cost $106.03 was read from the other OCR pass and checks out (424.12 fl oz = 3.313 gal x $32.00).
- Tank mix labels agree with the chemical tables (Trimec 992, Tordon 22K, Highnoon, dye).
- Three OCR readings were corrected from the page images: invoice 206059 page 13 header reads "Application 11" (OCR read 14); invoice 206061 application 2 volume "1,693.58 gal" (OCR split the comma); invoice 204672 application 17 date 7/7/2025 (one OCR pass read 7/71/2025).

## Dates and areas

- Application dates run from 2025-06-02 to 2025-09-15. 263 come from the work days table on the application page and 10 from the weather observation timestamps.
- The date on the invoice area line is often later than the job end date; both are kept as printed.
- Areas are county ROW treatment areas ("Pavement Area 1" to "Pavement Area 6", "Blade Area A" etc.). No road names or coordinates are given for applications, so nothing is geolocated.
- Round 2 (invoice 207775, 37 applications, 2025-09-02 to 2025-09-15) names no area on the invoice or job report.

## Schedule

`elbert-county-co-row-schedule-2025.csv` has the 26 area rows of the 2025 ROW schedule (Round 1 of Spraying): area, status, lane miles (2,538 total), progress, planned start (2025-05-26 to 2025-07-07) and planned work days (cached formula results). It is planned context, not applications. Blade Area G, Blade Area H and Pavement Area 7 are on the schedule but have no invoice in the release. Blade Area L is invoiced (203748) but is not on the schedule.

## Documents

- Contract 2025-004 (8 pages): executed contract with J. Rick Lawn and Tree Inc.; rates and charges "Bid Total not to exceed $325,000.00". No application records.
- Bid submission (18 pages): includes the contractor bid pricing page and the county IFB bid schedule. The 24 price lines are transcribed in `elbert-county-co-bid-price-list.csv` as bid unit prices, not applications.
- 2022 Noxious Weed Management Plan (14 pages) and 2022 bylaws (4 pages): policy and governance documents with no product list or application records.
- `elbert-county-co-documents-and-maps.csv` lists every released file with its role.

## Map images

The three "Weed Spraying completed as of" images (6.9.2025, 6.13.2025, 6.20.2025) are satellite screenshots of western Elbert County (labels include Ponderosa Park, Ponderosa East, Elizabeth and Kiowa). The county road network is drawn in blue, with scattered short red/magenta segments along some roads. No legend, scale, product or acreage is printed, so the meaning of the colors is not stated. No coordinates were derived.

## Staging

| staging source | id | rows | geolocated |
|---|---|---|---|
| `co_elbert_county_jrick_row_applications_2025` | 135 | 273 | 0 (area names only) |
| `co_elbert_county_row_spray_schedule_2025` | 136 | 26 (planned schedule, not applications) | 0 |

- One application row per Spray Logger application; `acres` is the Mapped Area on the application page (sum 7,293.43 ac, including Round 2). Products, amounts, targets, rig and dates are in `raw_props`.
- Existing CO staging before this release: 1,633 rows in 1 source (`co_south_suburban_parks_pesticide_applications`), a different agency, so no overlap. No Elbert County rows existed before.
- The CO state page and `states/maps/co.png` were not changed: the new rows have no coordinates, and changing the state page is left for a separate decision.

## Confidence

- Medium: all application, job and invoice values are OCR-derived from scans. They are supported by the reconciliation checks above, but OCR errors remain possible in individual figures.
- Schedule values are read directly from the workbook cells (high).
- Bid prices were transcribed from the page images (medium-high).

## Files

- `elbert-county-co-applications.csv`: one row per logger application (date, area, rig, tank mix, volume, distances, mapped acres, job targets).
- `elbert-county-co-application-products.csv`: one row per application and product (EPA reg no, rate, quantity used and unit, price, cost).
- `elbert-county-co-invoice-lines.csv`: invoice billing lines.
- `elbert-county-co-jobs.csv`: one row per invoice/job with job report totals and reconciliation.
- `elbert-county-co-job-targets.csv`: job-level target weeds with the volume reported for each target (targets overlap within an application).
- `elbert-county-co-row-schedule-2025.csv`: planned schedule.
- `elbert-county-co-bid-price-list.csv`: bid unit prices.
- `elbert-county-co-documents-and-maps.csv`: file list with roles and map descriptions.
- `elbert-county-co-invoice-page-log.csv`: page type and parse result for each invoice page.
- `normalize_summary.json`: counts and checks.
- `../normalize_elbert_co.py`: builds the CSVs.

Usage (from the repo root):

    python3 data/incoming/2026-12/normalize_elbert_co.py <raw release folder> [--ocr-cache DIR]

## Withheld

Applicator names and license numbers on the application pages; contractor staff names, emails and phone numbers in the bid, including the applicator license list; county staff and official names; the "last modified by" name in the schedule workbook metadata; contractor business contact details (street address, phone, email, website and online invoice link) on the invoices and job reports; county mailing addresses. The contractor company name J. Rick Lawn and Tree Inc. is kept.
