# NYC Local Law 37 herbicide rows, 2020-2025 (staged)

Public Local Law 37 pesticide-use reports. Agency-by-product herbicide rows for 2020-2025 are staged as unmapped annual totals in `staging.state_records`. The citywide product lists are not loaded, so they are not double counted. Mosquito and non-herbicide rows are not loaded.

Sources:
- 2020-2024: https://www.nyc.gov/site/doh/health/health-topics/local-law-37.page
- 2025: https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/pesticides-report/

2020-2024 Parks rows come from Appendix 2, the complete Parks product listing, not the ten-most-frequent Parks table. DOT and DEP rows come from those agencies' product tables. NYCHA herbicide products are included for 2020 and 2021. The housing department's 2022 summary reports herbicide use, but its product table lists no herbicide product, so no product row was added for it.

Quantities are the reported product gallons and pounds, not active ingredient. The 2021-2024 reports say reporting of diluted versus undiluted amounts can significantly affect reported amounts. The 2025 report says findings can be affected by decisions to report diluted versus undiluted amounts. The 2020 report does not use that sentence; NYCHA tables note that some liquid insecticide volumes reflect dilution with one gallon of water.

## Name and ingredient cleanup

Extraction artifacts were removed from active ingredients and product names. Stray narrative from neighboring text was dropped from DEP Cornerstone Plus and DuPont Krenite S. A stray toxicity-category digit was dropped from "Glyphosate, 3 isopropylamine salt" and "Dicamba, 3 dimethylamine salt". Words split by a line break were rejoined, including dimethylammonium, Aminocyclopyrachlor, triisopropanolamine, monoethanolamine, and names broken after a hyphen such as Glufosinate-ammonium and Thiophanate-methyl. The product name "ORTHO BRUSH-B- GON BRUSH KILLER" was rejoined to "ORTHO BRUSH-B-GON BRUSH KILLER", matching the same registration where the name is printed on one line.

Each distinct product name and ingredient was compared with the same EPA registration in other years. Printed name differences that are not extraction artifacts were kept: "GWN-3069 SEDGEHAMMER" in 2020 versus "SEDGEHAMMER" later, and "TRIAD SELECT" in 2023 versus "3-WAY MAX TURF & ORNAMENTAL BROADLEAF HERBICIDE" in 2024. Some product names are printed cut off at the end of the name field, including names ending in "HERBICI", "ORNAMENTA", "CRABGRASS P", and "CONTROL (". Those printed endings were kept. "NUFARM PROSEDGE SELECTIVE HERBICIDE2" is printed with the trailing 2 and was kept.

Thiophanate-methyl is printed on the Parks herbicide listing for HELENA T-METHYL 4.5 F-T&O (EPA 87373-4-5905) in 2020 and 2024, between other herbicide products. Alachlor; Imazaquin is printed on the 2025 DEP herbicide row for ALA-SCEPT ESC HERBICIDE (EPA 241-329). Both were kept as printed and noted on the rows.

## Fertilizer flag

A herbicide-section row is flagged as fertilizer-based when the printed product name contains "fertilizer", or when the EPA registration label shows the product is fertilizer-based. A low stated concentration alone is not used.

Where a flagged name states a herbicide concentration, it is usually below 1 percent (0.08 to 0.43 percent). One Andersons fertilizer lists 1.0 percent Ronstar beside 0.125 percent Dimension, so not every stated concentration is below 1 percent.

Two products whose names do not say fertilizer were checked against their registrations:

- AWARD PRODIAMINE 0.37 PLUS (EPA 53883-172-57131), 26,750 pounds in 2025, is flagged. LabelSDS lists this registration as EC Grow "Award 18-0-5 w .37 Prodiamine" (https://labelsds.com/view-product?product=6862). EC Grow describes AWARD Turf Fertilizer with Prodiamine and lists a 0.37 percent load (https://ecgrowproturf.com/index.php/product/prodiamine/). The same base registration, 53883-172, is behind Choice Turf Premium Lawn Care Fertilizer with 0.37% Prodiamine.
- GREEN YARD CRABGRASS PREVENTER WITH 0.1% DIMENSION (EPA 62719-486-534) is flagged. It is a supplemental registration of 62719-486, Dimension 0.1% FG. The EPA-accepted label for 62719-486 includes a guaranteed fertilizer analysis and says the turf herbicide and fertilizer components in the product are not effective until activated by rainfall or irrigation (https://www3.epa.gov/pesticides/chem_search/ppls/062719-00486-20241113.pdf).

Two other unflagged granular products were checked and not flagged:

- THE ANDERSONS 0.25% GRANULAR DITHIOPYR HERBICIDE (EPA 9198-213) is listed by Andersons as 0.25% Dimension on DG Pro carrier, with 0 percent slow-release nitrogen, separate from fertilizer grades such as 15-0-10 and 19-0-19 with 0.25% Dimension (https://andersonspro.com/product-detail/0.25-dimension-on-dg-pro).
- ANDERSON'S GOOSE/CRABGRASS CONTROL (EPA 9198-176) is listed by Andersons as Goosegrass Crabgrass Control on a pulp carrier, and the catalog contrasts it with fertilizer-plus-dithiopyr products.

The basis is stored on each flagged row.

| Year | Product pounds | Fertilizer-based pounds | Share of product pounds |
|---|---:|---:|---:|
| 2020 | 34,742.71 | 33,300 | 96% |
| 2021 | 27,066.89 | 25,750 | 95% |
| 2022 | 24,703.55 | 23,550 | 95% |
| 2023 | 25,141.31 | 24,110 | 96% |
| 2024 | 21,970.70 | 20,550 | 94% |
| 2025 | 63,149.60 | 62,590 | 99% |

## 2022 Parks Clearcast

The 2022 Parks Clearcast row (EPA 241-437-67690) is printed as 2,154.4 gallons and 116 applications. The same figure is printed in the 2022 citywide ten-most-frequent products table, the Parks ten-most-frequent table, and the Parks complete product listing, and it is included in the printed citywide herbicide total of 2,990 gallons. Parks Clearcast in other years is 13.22 gallons in 2020, 18.84 in 2021, 12.18 in 2023, 9.46 in 2024, and 84.5 in 2025. The 2022 report says the active ingredients most frequently used were triclopyr, butoxyethyl ester, imazamox and glufosinate-ammonium, but it does not explain the 2022 Clearcast volume. The printed figure is kept and the row is flagged as an unexplained outlier.

## Rows per year

| Year | Rows | Agencies | Product gallons | Product pounds | Applications |
|---|---:|---|---:|---:|---:|
| 2020 | 82 | Parks 66, DEP 7, DOT 6, NYCHA 3 | 772.97 | 34,742.71 | 1,890 |
| 2021 | 78 | Parks 66, DEP 5, DOT 6, NYCHA 1 | 1,079.15 | 27,066.89 | 2,469 |
| 2022 | 75 | Parks 65, DEP 2, DOT 8 | 2,989.74 | 24,703.55 | 2,181 |
| 2023 | 70 | Parks 62, DOT 6, DEP 2 | 1,287.80 | 25,141.31 | 3,086 |
| 2024 | 91 | Parks 76, DOT 10, DEP 5 | 1,320.82 | 21,970.70 | 3,440 |
| 2025 | 88 | Parks 75, DOT 9, DEP 4 | 1,562.60 | 63,149.60 | 3,680 |

## Reconciliation

See `reconciliation.csv`. 2020, 2021, 2023 and 2025 reconcile to the printed citywide herbicide totals within rounding. 2022 is short of the printed citywide applications by 5, matching the housing department's printed herbicide summary, which has no product row. 2024 applications match, but the product tables sum to 1,320.82 gallons and 21,970.70 pounds, while Table 1 prints 1,318.46 gallons and 21,989.44 pounds. The 2024 product listings agree with each other. Summary values were not substituted for product rows.

Rows have no coordinates. `lat` and `lon` are empty. `states/maps/ny.png` is unchanged because these totals are not mapped.

## Staging

One source, `nyc_ll37_herbicide_agency_product_annual`. Staging source id 189, assigned by the database. The review fixes updated that source's existing rows in place. Row count stayed 484, with no duplicate record ids.

## Files

- `nyc-ll37-herbicide-agency-product-staged-rows.csv`: staged rows.
- `build_rows.py`: builds the staged CSV from the extracted PDF tables and the 2025 Appendix 2 CSV.
- `build_summary.json`: rows and sums by year and agency.
- `reconciliation.csv`: comparison with printed totals.
