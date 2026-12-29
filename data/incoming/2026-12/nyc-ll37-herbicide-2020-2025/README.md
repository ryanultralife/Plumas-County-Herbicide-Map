# NYC Local Law 37 herbicide rows, 2020-2025 (staged)

Public Local Law 37 pesticide-use reports. Agency-by-product herbicide rows for 2020-2025 are staged as unmapped annual totals in `staging.state_records`. The citywide product lists are not loaded, so they are not double counted. Mosquito and non-herbicide rows are not loaded.

Sources:
- 2020-2024: https://www.nyc.gov/site/doh/health/health-topics/local-law-37.page
- 2025: https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/pesticides-report/

2020-2024 Parks rows come from Appendix 2, the complete Parks product listing, not the ten-most-frequent Parks table. DOT and DEP rows come from those agencies' product tables. NYCHA herbicide products are included for 2020 and 2021. HPD's 2022 summary reports herbicide use, but its product table lists no herbicide product, so no HPD product row was added.

Quantities are the reported product gallons and pounds, not active ingredient. The 2021-2024 reports say reporting of diluted versus undiluted amounts can significantly affect reported amounts. The 2025 report says findings can be affected by decisions to report diluted versus undiluted amounts. The 2020 report does not use that sentence; NYCHA tables note that some liquid insecticide volumes reflect dilution with one gallon of water.

Fertilizer flag rule: a herbicide-section row is flagged as a low-concentration fertilizer-plus-herbicide product when the printed product name contains "fertilizer". Where those names state a herbicide concentration, it is below 1 percent. A low percentage without the word fertilizer is not flagged.

Rows have no coordinates. `lat` and `lon` are empty. `states/maps/ny.png` is unchanged because these totals are not mapped.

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

See `reconciliation.csv`. 2020, 2021, 2023 and 2025 reconcile to the printed citywide herbicide totals within rounding. 2022 is short of the printed citywide applications by 5, matching HPD's printed herbicide summary, which has no product row. 2024 applications match, but the product tables sum to 1,320.82 gallons and 21,970.70 pounds, while Table 1 prints 1,318.46 gallons and 21,989.44 pounds. The 2024 product listings agree with each other. Summary values were not substituted for product rows.

No question was sent to the source. The HPD gap is 0.01 gallons and 5 applications, and the 2024 difference is recorded rather than treated as a missing product to fill in.

## Staging

One source, `nyc_ll37_herbicide_agency_product_annual`. Staging source id 189, assigned by the database. Inserts are skipped when `source_key` and `record_id` already exist.

## Files

- `nyc-ll37-herbicide-agency-product-staged-rows.csv`: staged rows.
- `build_rows.py`: builds the staged CSV from the extracted PDF tables and the 2025 Appendix 2 CSV.
- `build_summary.json`: rows and sums by year and agency.
- `reconciliation.csv`: comparison with printed totals.
