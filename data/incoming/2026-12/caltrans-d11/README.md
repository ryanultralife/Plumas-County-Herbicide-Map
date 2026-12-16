# Caltrans District 11: IMMS work order daily work date report, 2020-2026 (R056706-120426)

Source: Caltrans District 11 "IMMS Work Order - Daily Work Date" report, activities C21040 (chemical control roadside) and E12040 (chemical control landscape), charge dates 01/01/2020 to 12/10/2026, run 12/11/2026, 160 pages. Released with a one-page scan of the CDFA policy letter ENF 90-1 (January 3, 1990) on Caltrans use reporting. Neither PDF is in the repo; the normalizer takes the report path as an argument. Source checksums (sha256):

| Source | sha256 |
|---|---|
| D11_DWD_Spray_report.pdf | 1af33fc40719f326ef29c2cec345d394e74acd6baf7138df263ee45a0bd054b6 |
| CDFA-Caltrans_Agreement_1990.pdf | c0e3abb1eb37e29ce47d2086522ada1d0c86e27ae5a157e0ea21a4d40bfcb9ff |

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | What |
|---|---|
| caltrans-d11-work-orders-2020-2026.csv | 4,129 rows, one per work order and charge date: responsibility unit, activity, IMMS unit id (district-county-route), printed and parsed from/to postmile with prefix, charge date, placed point and placement confidence, and yes/no flags from the comment text |
| caltrans-d11-operator.csv | one operator_names row so a later load could show "CALTRANS DISTRICT 11" for owner CALTRANS-D11 |
| normalize_summary.json | counts, placement stats, flag counts |

python build/normalize_caltrans_d11.py <path-to-pdf> rewrites this folder. It needs poppler-utils (pdftotext -bbox) and reads Caltrans' public SHN_Postmiles layer for District 11 once, cached under data/raw/caltrans/ (git-ignored). It imports the placement functions of build/normalize_caltrans_d3.py without changing that file.

## Row grain and fields

- 4,129 rows parsed, 4,129 written, 0 parse failures. 4,097 distinct work orders; 25 work orders appear on more than one charge date (57 rows), which is how a multi-day work order is listed in a daily work date report. Each row is kept.
- Charge dates run 2020-01-02 to 2026-12-10. By year: 2020: 600, 2021: 478, 2022: 665, 2023: 587, 2024: 680, 2025: 566, 2026: 553.
- By county of the IMMS unit id: San Diego 3,445, Imperial 684. Activity: C21040 2,607, E12040 1,522.
- **No product or quantity columns.** Product names appear in the free-text comment on 595 rows and a quantity with a unit on 70 rows, often as tank size, rate, or an amount "to add later", so they are not reliable amounts. Only yes/no flags are kept (product_named_in_comment, quantity_in_comment). **These are work-order activity rows, not applications**, and no applications-schema file is written.

## Comment flags (keyword heuristics, not a classification)

The comment text is not written because it names crew members, contractors and truck numbers. Flags: maintenance_or_yard_flag 82 rows (rig maintenance, decontamination, calibration, "no spray", support days), no_spray_flag 15, contractor_mentioned 266. Some flagged rows describe spraying that was interrupted, so flagged rows are kept, not removed. Most rows at 11-SD-805 postmile 21.6 are yard maintenance.

## Mappability (route and postmile)

4,096 of 4,129 rows have a route and numeric postmiles at both ends; 33 rows lack a numeric postmile at one or both ends (19 have none at either end). Placement uses the postmile midpoint on the SHN_Postmiles layer, as for District 3 ("roadside segment, approximate").

| Placement | Rows |
|---|---|
| approx-segment-midpoint (range 5 postmile miles or less) | 2,061 |
| low-long-range-midpoint (range over 5 miles) | 1,734 |
| low-mixed-prefix (ends on different prefixes) | 188 |
| low-gap-endpoint-average (midpoint falls in a gap of the layer; average of the two end points) | 97 |
| low-one-end-only (only one end has a postmile; placed there) | 14 |
| low-snapped | 10 |
| unplaced: no postmile | 19 |
| unplaced: postmile not on the SHN layer (printed prefix differs from the layer's) | 6 |

4,104 rows placed, 25 unplaced. 2,043 placed rows carry a low-confidence label. The IMMS unit id suffix (A/B) is kept as printed and is not used for placement.

## Overlap with existing PUR and Caltrans data (flagged, not decided)

- **CDPR PUR** carries Caltrans monthly summary lines for San Diego and Imperial counties under the Caltrans license identifier, site rights-of-way, with no location. Product lines by year: San Diego 2020: 126, 2021: 125, 2022: 153, 2023: 150, 2024: 128, 2025: 148; Imperial 2020: 12, 2021: 11, 2022: 12, 2023: 9, 2024: 13, 2025: 9. Every county-month with PUR Caltrans lines also has D11 work order rows. The 1990 CDFA letter says Caltrans reports its pesticide use directly to the state, consistent with these PUR lines. D11 rows cannot be matched line by line because they carry no product amounts. The D11 report therefore most likely describes the same District 11 use that PUR already reports by month, adding route and postmile but not amounts. Whether D11 rows add anything to load, or only locate PUR use, is for review.
- **Caltrans District 3** work orders on main (../caltrans-d3) share no work order numbers with D11 (0 of 4,097) and cover different counties.
- 2026 D11 rows (553) have no CDPR 2026 release to compare with.

## Privacy

The Comments column is dropped entirely. No personal names, crew names, contractor names, truck or equipment numbers, license numbers or contact details are written. Responsibility unit numbers are Caltrans cost-center codes.

## Load (pending IO recovery)

No application rows are prepared. Any load would first need a decision on the PUR overlap above. The operator row is not needed unless D11 rows become applications.
