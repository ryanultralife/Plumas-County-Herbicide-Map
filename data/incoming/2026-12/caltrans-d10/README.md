# Caltrans District 10: IMMS work order list, Stanislaus County SR-99 landscape chemical control, 2020-2026 (CPRA R056700-120426)

Source: Caltrans District 10 "IMMS Work Order - Work Order List", report date 12/13/2026, 12 pages: 295 work orders,
responsibility unit 102635, activity E12040 (chemical control landscape), IMMS unit 10-STA-099 (Stanislaus County, SR-99).
Released with `caltrans-d10.csv`, which is byte-identical to the Stanislaus county / route / postmile table sent to
Caltrans with the 2026-12-07 clarification of this request; it is a list of highway segments, not application records,
and is not copied here. Neither file is in the repo; the normalizer takes the PDF path as an argument.

| Source file | sha256 |
|---|---|
| vegcon_imms_sta_co_12-17-2026.pdf | 10a82b5b0545caf1c817058a655b9f4c674061536fab52c3909027582c9c3bc7 |
| caltrans-d10.csv | 749c060379989e8fca8374802ff0852c10155c43a53e75852cfc7240ea72f833 |

**Normalized, not loaded.** The work order list has no product and no product-quantity columns, so its rows are
work-order activity rows, not applications (same situation as the District 11 release, `../caltrans-d11/`).

| file | what |
|---|---|
| `caltrans-d10-work-orders-2020-2026.csv` | 295 rows, one per work order: responsibility unit, activity, IMMS unit id, printed and parsed from/to postmile with prefix, work date, production quantity (acres), placed point and placement confidence, yes/no flags from the comment text |
| `normalize_summary.json` | counts, date notes, placement stats, flag counts |

`python build/normalize_caltrans_d10.py <path-to-pdf>` rewrites this folder. It reads the PDF grid with PyMuPDF and
reuses the placement functions of `build/normalize_caltrans_d11.py` and `build/normalize_caltrans_d3.py` (District 10
SHN_Postmiles layer, cached under `data/raw/caltrans/`).

## Row grain and fields
- 295 rows parsed and written, 295 distinct work orders. All Stanislaus County, SR-99.
- The report has no date column; the work date is written inside the Comments text. Dated rows run 2020-12-03 to
  2026-10-15. By year: 2020: 3, 2021: 28, 2022: 60, 2023: 76, 2024: 52, 2025: 41, 2026: 34, undated: 1.
- Date notes (kept in `date_note`): 9 rows have a mistyped year (222, 223, 224, 225, 226, 20023, 20204 twice, 2027),
  read as the intended year only because it agrees with the month named in the comment and the neighbouring work orders;
  2 rows give month and day only and take the year shared by both neighbouring work orders; 1 row has no date.
- `production_qty` is in acres (production, 1,032 acres in total) and `second_production_qty` in shoulder miles; these
  are work quantities, not amounts of chemical.
- **No product or quantity of product.** Product names appear in the comment on 85 rows. Only yes/no flags are kept
  (`product_named_in_comment`); 1 row is flagged `maintenance_or_inventory_flag` (an inventory of the chemical shed).

## Placement ("roadside segment, approximate")
| Placement | Rows |
|---|---|
| approx-segment-midpoint (range 5 postmile miles or less) | 278 |
| low-gap-endpoint-average (midpoint falls in a gap of the layer; average of the two end points) | 11 |
| low-long-range-midpoint (range over 5 miles) | 3 |
| low-snapped | 1 |
| unplaced: no postmile (yard / park-and-ride / rest area) | 2 |

293 of 295 rows placed, at lat 37.463 to 37.722 on SR-99. Nothing is geocoded from the comment text.

## Overlap with existing data
Stanislaus County state PUR holds 2,619 unmapped monthly rights-of-way summary rows (site code 40, no operator id),
2020-2024, 128,087 lb, which include Caltrans' monthly reports to CDPR along with other rights-of-way users. The
District 10 list most likely describes part of that same use, adding route and postmile but no product or amount.
District 10 rows cannot be matched to PUR line by line because they carry no product amounts. Nothing was loaded, so
there is no double counting.

## Privacy
The Comments column is dropped entirely; it names crew members. No personal names, street or ramp descriptions, or
contact details are written. Responsibility unit numbers are Caltrans cost-center codes.

## Confidence
- High: work order numbers, route, postmiles, production acres.
- Medium: work dates, because they come from free text and 11 rows needed a year correction or inference.
- Medium: locations (midpoint of the postmile range).
