# Yuba Water Agency: herbicide records released 2026-12-15

Released by the Yuba Water Agency on 2026-12-15 as its response to the agency herbicide-records
request sent 2026-12-04 (tracker row `yuba-water-herbicide`). The delivery holds 15 files: 8 HTML
work-order reports, 4 PDFs of county monthly pesticide use reports (Yuba County 2025 and 2026,
Nevada County May 2025 and 2026), 2 PDFs named as 2026 herbicide recommendations, and the
Lake Francis Notice of Exemption (PDF, 4 pages, scanned).

Prepared, **not loaded**. Database loads are paused until the IO budget recovers.

| File | Rows | What |
|---|---|---|
| `yuba-water-monthly-use-2025-2026.csv` | 57 | product lines from 11 monthly use reports ("MSPUR Non-Ag, Non-Prod Ag Monthly Report") |
| `yuba-water-work-orders.csv` | 7 | one row per vegetation-management work order, fall 2026 |
| `yuba-water-work-order-tasks.csv` | 68 | one row per work-order task, with the task group and checkbox state |
| `yuba-water-work-order-labor-days.csv` | 23 | one row per work order and labor date, hours summed, crew names removed |
| `yuba-water-recommendation-2026.csv` | 5 | product lines of the 2026 bare-ground recommendation (planned rates) |
| `yuba-water-recommendation-sites.csv` | 8 | planned acres by site from the recommendation (sum 42.5 acres) |
| `yuba-water-ceqa-notices.csv` | 1 | Lake Francis Notice of Exemption, form fields only |
| `normalize_summary.json` | | counts, source file hashes, privacy notes |

## Monthly use reports (the only quantity records in this delivery)

11 reports, 57 product lines, commodity 40 (rights of way) on every line:

| Report month | Yuba (permit 5800930, operator "COLGATE") | Nevada (permit 2901020, operator "YUBA WATER AGENCY") |
|---|---|---|
| 2025-04 | 7 lines | |
| 2025-05 | 5 | 5 |
| 2025-06 | 5 | |
| 2025-10 | 6 | |
| 2026-04 | 6 | 6 |
| 2026-05 | 5 | |
| 2026-10 | 4 | |
| 2026-11 | 4 | 4 |

Products (lines): Goal 2XL 11, Roundup Pro Concentrate 11, Agri-Dex 11, Grounded-W 11,
Esplanade 200 SC 8, Alligare Imazapyr 4 SL 3, Dyne-Amic 1, Capstone 1. Agri-Dex, Grounded-W and
Dyne-Amic are adjuvants, not herbicides. Esplanade 200 SC is reported under two registration
numbers (432-1516-AA in the Yuba reports, 101563-144-AA in the Nevada reports); both are kept as
printed.

The "No. of Appl." and "Area/Units Treated" columns are blank on every report, and the
"Total Applications" box is blank, so there is no application count and no treated area.
Quantities are kept in the units reported (gallons or ounces); pounds are not derived, because
that needs product density or active-ingredient data that is not in these files.

The permit numbers match operator IDs already on the county rosters in this repo: 5800930
"COLGATE" (Yuba) and 2901020 "YUBA WATER AGENCY" (Nevada). The 2026 recommendation lists the same
two IDs. The Yuba permit-site export lists 5800930 as one rights-of-way site, M 17N 07E 16
(20 acres for 2020-2024, 50 acres for 2025-2026). The monthly reports themselves carry no site or
location.

These are agency-submitted monthly totals by county and month. If statewide PUR for 2025 is loaded
later, these rows may duplicate PUR rows for the same operator and month; check before any load.

**Confidence: high** for month, county, permit, product, registration number and quantity as
printed. **No location** below county level.

## Work orders

8 HTML reports cover 7 work orders (20747-20750 and 20752-20754). Two files are the same
Narrows 2 order (20747), printed a minute apart; their content is identical apart from the print
time, and one copy is kept.

| Order | Facility | Tasks | Herbicide tasks | Labor dates | Labor hours |
|---|---|---|---|---|---|
| 20747 | Narrows 2 | 8 | 7 | 2026-11-16 to 2026-11-23 | 20 |
| 20748 | New Bullards Bar Dam | 19 | 16 | 2026-10-20 to 2026-11-09 | 55 |
| 20749 | Narrows 1 | 4 | 1 | 2026-11-23 | 15.75 |
| 20750 | Lake Francis | 12 | 6 | 2026-11-02 to 2026-11-05 | 23 |
| 20752 | Colgate Plant | 13 | 12 | 2026-10-14 to 2026-11-30 | 37 |
| 20753 | Our House | 7 | 1 | 2026-11-04 | 10 |
| 20754 | Log Cabin | 5 | 1 | 2026-11-04 | 9 |

Tasks are grouped as the report groups them: 44 herbicide tasks, 22 mechanical tasks and
2 spillway inspection tasks. Every task is marked complete. On the Colgate Plant order, 11 of
13 tasks are also marked N/A, and its labor report says the parts "inhibited by recovery
construction efforts" were not done; both marks are kept as printed. One Colgate labor entry is
dated 2026-11-30, after the order's completion date of 2026-11-09; it is kept as printed.

The task descriptions give planned or managed areas for some sites (for example "N2 plant and
roadway: 3.7 acres"); `acres_stated` holds the acreage written in the description, where there is
one. These are task areas, not measured treated acres.

The special instructions on 6 of the 7 orders say "See attachment for herbicides and quantities".
**Those attachments were not included in the delivery**, so the work orders carry no product and
no quantity, and none is inferred. The Log Cabin order does not mention a herbicide attachment,
and its task list says "Do not apply herbicides to Forest Service property" (as does Our House).

Labor hours are crew hours on the work order, including mechanical work; they are not spray time.
Labor is summed by date, and crew names are not kept.

**Confidence: high** for order, facility, dates, task text and checkbox state as printed.
**Low** for whether and how much herbicide was applied on each order (quantities are in the
missing attachments). Location is by facility name only; nothing is geocoded.

## 2026 recommendation

The two recommendation PDFs have different file names ("Bareground" and "Broadleaf and Brush
Control") but the same text and the same rendered pages; both are the "Bare Ground Herbicide
Treatment" recommendation dated 2026-03-01 and expiring 2026-12-31. One copy is kept. It lists
5 materials with rates per acre (Goal 2XL 80 oz, Esplanade 200 SC 5 oz, Roundup Pro Concentrate
48 oz, Grounded W 20 oz, Hi-Light Blue Dye 20 oz optional), ground application, and up to
42.5 acres across 8 sites in Yuba and Nevada counties, "portions of" M 17N 07E 16 (Yuba) and
M 16N 06E 23 (Nevada).

This is a recommendation of what may be applied, not a record of what was applied.
**Confidence: high** as a planned-rate document; it is not use data.

## Notice of Exemption

Lake Francis Vegetation Management Herbicide Treatment: backpack herbicide treatment of invasive
broom and other vegetation on agency land around Lake Francis (APN 048-170-032-000), statutory
exemption under Public Resources Code section 21085, signed 2026-07-22 and filed with the county
2026-07-23. It names no product and no quantity. Page 2 is a map figure of the 2026 spray areas
and is not digitized.

## Coverage against the request

The request asked for records from January 1, 2020 to the present. The delivery covers monthly
reports for April 2025 to November 2026 only, plus fall 2026 work orders. No records for
2020-2024, and no daily spray logs, were included. The missing work-order attachments are the
only place the work orders point to for herbicides and quantities.

## Privacy

Removed before commit: crew names from the labor tables; staff initials on task rows; staff
usernames and the labor report notes; the pesticide adviser's name, license number, cell number
and employer address on the recommendation; county clerk and deputy clerk names in the Notice of
Exemption filing stamp and fee receipt; the lead-agency contact person, phone and signature; and
all mailing and street addresses. Operator names on the monthly reports ("COLGATE",
"YUBA WATER AGENCY") are kept, as in other monthly summaries. The raw files are not committed.

## Reproduce

`python data/incoming/2026-12/normalize_yuba_water.py <raw folder>` (needs poppler's pdftotext).

## Load (pending IO recovery)

None defined yet. The monthly report lines could become county-month use records for the two
operator IDs, after the overlap check against PUR 2025. The work orders, recommendation and
notice are reference records. No `map_agg` rebuild or `CELLS_KEY` bump.


## Supplemental delivery 2026-12-21

Sent by the Yuba Water Agency on 2026-12-21 by email as a zip file (`Zip file.zip`, SHA-256 `15ba2cea4b4ad53d73eb49fbbfcf7a518ebf606a4caf60eed4b852f71284d647`), replying to our follow-up on the records released 2026-12-15 (tracker row `yuba-water-herbicide`). The zip holds 72 files: 67 HTML work-order reports for the agency's six-month vegetation-management preventive maintenance at Colgate Plant (CP), Log Cabin (LC), Lake Francis (LF), Narrows 1 (N1), Narrows 2 (N2), New Bullards Bar / Oregon Peak (NBB) and Our House (OH), and 5 PDF site sheets listing the sites and the planned herbicide products and quantities for each facility.

Prepared, **not loaded**. These are work orders, not measured application records: each says "See attachment for herbicides and quantities", and the quantities on the PDF site sheets are planned amounts.

| File | Rows | What |
|---|---:|---|
| `yuba-water-work-orders-2021-2026.csv` | 67 | one row per work order: work order number, status, facility, reason, requested / last PM / target dates, first and last labor dates, labor days, labor entries, regular and overtime hours |
| `yuba-water-2026-12-21-file-manifest.csv` | 72 | file name, size and SHA-256 of every file in the zip |

## Notes

- Labor dates run from 2021-12-08 to 2026-05-21. 65 work orders are Closed; 2 (fall 2021, Lake Francis and New Bullards Bar) are Canceled (Incomplete) and have no labor dates.
- None of these 67 work orders repeats the 7 fall-2026 work orders staged from the 2026-12-15 delivery in `data/incoming/2026-12/yuba-water/`.
- The agency said it is still looking for the 2020 monthly pesticide use reports and will update us.
- Privacy: labor tables in the work orders name individual crew members, and task rows carry staff initials. Both were dropped; only dates, counts and summed hours are kept. The raw files are not committed.
