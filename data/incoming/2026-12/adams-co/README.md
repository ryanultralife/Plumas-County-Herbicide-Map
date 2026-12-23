# Adams County (CO): CORA Item 3, agreements and purchase orders (2020-2026)

- Source: Adams County, Colorado, response to a Colorado Open Records Act (CORA) request, Item 3, "CORA-Pesticides and Herbicides Agreements and Purchase Orders". Released as one zip archive of 18 PDFs (52 MB).
- Archive SHA-256: `4bb79e967807f4003464793340b1b04c6926b8a6ba6e5aba0da7699cfacab21b`
- Request row: `co-adams-county-herbicide` in `data/records_requests.json`
- Received: 2026-12-22
- Raw files are held outside git and are not committed.

## What the release is

All 18 files are Adams County purchase orders issued by Adams County Parks and Open Space (cost center 2061) to three herbicide suppliers: Frontier Fertilizer & Chemical, Van Diest Supply Co and Wilbur-Ellis Company LLC. Each purchase order is a blanket or lump-sum order with one line ("pesticides", "herbicides", "chemicals") and a dollar total. Several attach the MAPO (cooperative purchasing) bid documents, bidder signature pages and MAPO bid tally spreadsheets, which list vendor prices for many participating agencies. Nine purchase orders (2023-2026) attach a vendor booking, sales order, projected-usage list or price quote that names products and quantities.

| PO | Order date | Vendor | PO total (USD) | Pages | Attachments | Product lines |
|---|---|---|---|---|---|---|
| 17640 | 2020-03-05 | Frontier Fertilizer & Chemical | 20,000.00 | 2 | none | 0 |
| 17641 | 2020-03-05 | Van Diest Supply Co | 20,000.00 | 2 | none | 0 |
| 17642 | 2020-03-05 | Wilbur-Ellis Company LLC | 20,000.00 | 2 | none | 0 |
| 18479 | 2021-01-26 | Wilbur-Ellis Company LLC | 45,000.00 | 38 | MAPO Bid 2020-168 document, bidder signature pages | 0 |
| 18480 | 2021-01-26 | Van Diest Supply Co | 10,000.00 | 38 | MAPO Bid 2020-168 document, bidder signature pages | 0 |
| 18481 | 2021-01-26 | Frontier Fertilizer & Chemical | 20,000.00 | 38 | MAPO Bid 2020-168 document, bidder signature pages | 0 |
| 19543 | 2022-03-18 | Wilbur-Ellis Company LLC | 20,000.00 | 35 | MAPO Bid 2021-168 pages; MAPO 2022-168 bid tally | 0 |
| 19544 | 2022-03-18 | Van Diest Supply Co | 10,000.00 | 35 | MAPO Bid 2021-168 pages; MAPO 2022-168 bid tally | 0 |
| 19566 | 2022-03-24 | Frontier Fertilizer & Chemical | 10,000.00 | 35 | MAPO Bid 2021-168 pages; MAPO 2022-168 bid tally | 0 |
| 20925 | 2023-06-28 | Frontier Fertilizer & Chemical | 22,053.70 | 3 | vendor booking 168 (2023-06-22) | 10 |
| 20926 | 2023-06-28 | Wilbur-Ellis Company LLC | 25,164.45 | 3 | vendor sales order (2023-06-22) | 8 |
| 21759 | 2024-03-12 | Frontier Fertilizer & Chemical | 29,150.20 | 12 | vendor sales order 9 (2024-02-15); MAPO 2023-168 bid tally | 10 |
| 21760 | 2024-03-12 | Wilbur-Ellis Company LLC | 28,946.14 | 12 | 2024 projected usage with updated pricing; MAPO 2023-168 bid tally | 10 |
| 23099 | 2025-03-26 | Wilbur-Ellis Company LLC | 20,000.00 | 8 | Wilbur-Ellis 2025 quote; MAPO 2025-022 bid tally | 23 |
| 23209 | 2025-04-23 | Frontier Fertilizer & Chemical | 20,000.00 | 8 | Frontier Pricing 2025 quote; MAPO 2025-022 bid tally | 23 |
| 23306 | 2025-05-21 | Van Diest Supply Co | 32,000.00 | 7 | Van Diest Pricing 2025 quote; MAPO 2025-022 bid tally | 8 |
| 24118 | 2026-01-28 | Van Diest Supply Co | 25,491.25 | 10 | Van Diest Pricing 2026 quote; MAPO bid tally | 7 |
| 24119 | 2026-01-28 | Wilbur-Ellis Company LLC | 27,412.00 | 10 | Wilbur-Ellis Pricing 2026 quote; MAPO bid tally | 8 |

The 18 purchase order totals add up to $405,217.74. A purchase order total is the amount authorized or ordered, not proof of what was delivered or paid.

Per-file SHA-256 hashes and page counts are in `adams-co-item3-file-inventory.csv`.

## Products

The 107 product lines on the attached orders and quotes name products such as 2,4-D amine, glyphosate products (Gly-Star, Credit), Milestone, Telar XP, Method, triclopyr, Ecomazapyr, Esplanade, Tordon 22K, Vista, Pendulum, surfactants, dyes and adjuvants. Product names are kept as written. Active ingredients are not listed separately because most lines do not state them.

## What maps and what does not

- **Nothing maps.** No document gives an application date, a treatment location, acres, or an application rate. There are no spray logs, application records or invoices showing use.
- The product lines are purchases, orders, projected usage or quotes. Purchase quantities are not applications, and the existing staging layer has no convention for purchase summaries, so no rows were staged in `staging.*` and nothing was loaded to `public.*`.
- The MAPO bid tally spreadsheets list vendor prices and estimated quantities for many participating agencies, with no Adams County column identified, so they are not transcribed.
- Contract periods are not stated on the purchase orders. Service area is only the ship-to department (Adams County Parks and Open Space); no roads, parks or sites are named.

## Checks and confidence

- `normalize_adams_co_item3.py` builds the CSVs from `adams-co-item3-transcription.txt`. The 2023 and 2024 quote pages are scans and were read by eye from 200-300 dpi renders.
- For POs 20925, 20926, 21759, 21760, 24118 and 24119, the product line totals add up exactly to the purchase order total.
- For the 2025 quotes, cases needed times cost per case comes to about $98,671 (PO 23099), $63,934 (PO 23209) and $32,382 (PO 23306), against purchase order totals of $20,000, $20,000 and $32,000. Each quote says "actual quantities may vary", so these are read as price quotes with requested quantities, not confirmed purchases.
- PO 24119 lists GLYPHOSATE 5LB as 8 cases at $113.00 per case with a line total of $900.00 (8 x 113 = 904). The figures are kept as printed.
- Confidence: high for purchase order numbers, dates, vendors and totals (text layer); high for product lines on orders whose totals reconcile; medium for the scanned 2023-2024 pages and the handwritten notes on the Frontier 2025 quote.

## Files

- `adams-co-item3-purchase-orders.csv`: one row per purchase order.
- `adams-co-item3-purchase-lines.csv`: one row per product line on an attached order or quote, labeled as purchase / order / quote lines, not applications.
- `adams-co-item3-file-inventory.csv`: one row per released PDF, with SHA-256.
- `adams-co-item3-transcription.txt`: transcription used by the normalizer.
- `normalize_summary.json`: counts and checks.
- `../normalize_adams_co_item3.py`: builds the CSVs.

## Withheld

The documents contain county and vendor contact names, signatures, email addresses, phone numbers, fax numbers and mailing addresses, and bidder signature pages from several vendors. None of these are transcribed. Vendor company names are kept.
