# Monroe County (PA) Vector Control release, 2026-12-28

- Request row: `pa-monroe-county-herbicide` in `data/records_requests.json`.
- Received: 2026-12-28. 19 files. The county considers the request closed.
- Raw files are held outside git. Per-file SHA-256 values are in `monroe-pa-2026-12-28-file-inventory.csv`; all 19 matched the release SHA256SUMS.
- Pennsylvania is outside California, so these records go to the 50-state staging layer (`staging.sources`, `staging.state_records`) only. Nothing was loaded to `public.*`.

## What the release is

The Monroe County Vector Control program runs mosquito surveillance and control for Monroe, Pike and Wayne counties.

| File | What it is | Handling |
|---|---|---|
| Pesticide Use Logs Monroe County 2020 to 2026.xlsx | 601 product rows | staged |
| Pesticide Use Logs Pike County 2020-2026.xlsx | 230 product rows | staged |
| Pesticide Use Logs Wayne County 2020-2026.xlsx | 218 product rows | staged |
| 2024, 2025 and 2026 Pesticide Discharge Management Plans (3 PDFs) | program plans filed with PA DEP | catalogued, not staged (plans, not applications) |
| 2024, 2025 and 2026 mosquito season / vector reports for Monroe, Pike and Wayne (9 PDFs) | seasonal surveillance summaries | catalogued, not staged (surveillance, not applications) |
| 2023 WNV Report Figures.docx | surveillance figures | catalogued, not staged (surveillance) |
| 2024 Grant Scope, 2025 Scope of Work, 2026 Mosquito-borne Disease Control Grant workbook | grant paperwork, budgets, equipment inventory | catalogued, not staged (administrative; the inventory is not an application record) |

## Staging

| staging source | id | rows |
|---|---|---|
| `pa_monroe_vector_control_pesticide_use_logs` | 159 | 809 |

- The three logs hold 1,049 product rows. Rows that share a Control ID are products applied during the same application (same date and coordinates), so they are staged as one row per Control ID: 809 distinct applications. The product rows are kept in `raw_props.product_rows`.
- By county: Monroe 478, Wayne 167, Pike 164. By year: 2020 16, 2021 39, 2022 3, 2023 3, 2024 159, 2025 374, 2026 215. Dates run from 2020-05-08 to 2026-09-21.
- 757 applications are larvicide treatments and 52 are adulticide treatments.
- `acres` is set only when every product row of the application records the same area in acres: 391 applications, 859.4 acres. Other applications record the area as catch basins, square feet, linear feet or gallons, or the product rows disagree; their areas are kept as written in `raw_props.area_treated_as_recorded`.
- Amounts used are kept as written, in the units recorded (lb, oz, gallons, pouches, briquets, tablets, squirts). They are not converted.
- All 809 applications have the coordinates recorded in the log.
- `normalize_monroe_pa_vector_logs.py` rebuilds `pa_monroe_vector_control_pesticide_use_logs.csv`.

## Confidence

High: each row is a dated, located application record from the program's own pesticide use log, with product, EPA registration number, rate and amount.

## Withheld

Site names (many are street addresses or name private homes and businesses), applicator names, applicator certification numbers, field comments, and staff names, phone numbers, emails and addresses in the grant and plan documents.
