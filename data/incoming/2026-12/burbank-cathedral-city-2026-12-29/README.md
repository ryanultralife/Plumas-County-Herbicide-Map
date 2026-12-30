# Burbank spray reports and Cathedral City maintenance agreement (2026-12-29)

No application rows were added or changed. Aggregates and `CELLS_KEY` are unchanged.

## City of Burbank (`city-of-burbank-pca`)

Four scanned PDFs hold 38 monthly reports: May, June and August 2022, January-November 2024, and all of 2025 and 2026.

- 34 months report zero use, including every month of 2025 and 2026. The December 2026 form is dated 2026-12-31.
- The 4 months with use match existing CDPR PUR rows for operator 192010A exactly on month, product and quantity: Scythe, 15 gallons in May 2022, 25 in June 2022 and 7.5 in August 2022, and Cheetah Pro, 7.5 gallons in February 2024.
- 6 location entries from the City's logs for those months are in `staging.spray_log_detail`, linked to the 4 PUR rows through `staging.operator_month_links`. They are location detail, not additional applications. Three handwritten locations are only partly legible.
- CDPR PUR has other use for the same operator in 14 of the released months, 12 of which the City's forms show as zero. `burbank-operator-pur-2022-2025.csv` lists all 49 PUR rows for that operator.

## City of Cathedral City (`city-of-cathedral-city-pca`)

The partial release for #26-934 is a maintenance services agreement with Rentokil North America, Inc. dba Western
Exterminator, effective 2024-10-01 for 9 months. It names no pesticides and records no applications.

- 9 contract-scope entries are planned use in `staging.planned_use`: monthly pest control at six City facilities, rodent control at the Civic Center, mosquito control on request and annual termite control at the City Library.
- 12 cost figures from Exhibit C are in `staging.contract_costs` and `data/reference/contract_costs.json`. The agreement states no total or not-to-exceed amount.
- The term end, 2025-06-30, is derived from the 9-month term.

`load_records.py` writes the SQL for these staging rows.
