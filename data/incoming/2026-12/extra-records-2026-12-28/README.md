# Extra records: work orders, road detail, pesticide cases, costs and policies

Reference material only. Nothing here is written to `applications`, and no application total changes.
Raw releases stay outside git.

## Files

| File | Rows | Contents |
|---|---|---|
| `build_caltrans_work_orders.py` | | Builds `data/caltrans/work_orders.geojson` (4,366 work orders) |
| `road-location-detail.csv` | 2,452 | Road locations for Butte, San Diego and Mariposa monthly use rows |
| `operator-months.csv` | 55 | One row per linked operator and month |
| `operator-month-applications.csv` | 255 | The existing `applications.app_id` rows behind each operator-month |
| `build_nc_cases.py` | | Builds the NC tables below and `data/nc/pesticide_cases.json` |
| `nc-cases-by-county.csv` | 99 | 97 counties plus two separate buckets |
| `nc-cases-by-county-year.csv` | 430 | County-year case counts |
| `contract-costs.csv` | 87 | Reference cost figures, one amount per row |
| `build_contract_costs.py` | | Writes `data/reference/contract_costs.json`, grouped by basis |
| `extra_records.sql` | | Definitions of the `staging` tables (RLS on, no public access) |

Policy summaries are in `data/reference/ipm_alternatives.md`.

## Caltrans work orders

Work-order activity, not applications. Coverage is only San Diego and Imperial (District 11: 3,396 and 677 work orders)
and SR-99 in Stanislaus (District 10: 293).

- The 4,397 placed source rows are 4,366 work orders. The 31 extra rows are later charge dates of 24 District 11 work
  orders at the same place, so each work order is one point and those 24 keep every date in `dates`.
- 27 source rows without a placement are left out.
- `kind` is `chemical_control` (4,303), `maintenance_or_yard` (48) or `no_spray` (15). The last two should not be shown
  as spraying. Flags are keyword matches on comments, which are not published. 13 of the 15 no-spray work orders also
  carry `yard_flag`. District 10 has no no-spray flag in its source, so it is null there.
- `confidence` is Moderate or Low, and `metadata.placement` explains each placement method.

## Road location detail

Each row says where work was listed for an operator in a month. Detail rows point to an operator-month key
(`request:YYYY-MM`), which links to that operator's existing rights-of-way (site code 40) rows for the month.
No geometry was created and no application row was changed.

| Source | Operator | Detail rows | Linked | Operator-months | Application rows |
|---|---|---|---|---|---|
| Butte Public Works spray lists | Butte County Public Works (0405016) | 1,027 | 1,002 | 33 | 125 |
| San Diego AWM treatment forms | San Diego County AWM (37N0343) | 1,393 | 1,360 | 21 | 114 |
| Mariposa daily reports | Central Sierra Pest Control | 32 | 32 | 1 | 16 |

**Butte.** Of 1,830 dated entries, 58 were excluded: the 57 marked no-spray or do-not-spray and one repeat of a flagged
entry. Repeats of the same segment and date across lists (usually a later "Last Sprayed") were merged, and
`source_refs` lists them. Start and finish dates are explicit:
- `single_date`: one date.
- `date_range`: one cell gave a range; `start_date` and `finish_date` hold both ends.
- `start_and_finish`, `start_only`, `finish_only`: the separate start and finish columns of the CAL FIRE escape-route
  list, joined into one row per period (63 periods from 103 cells).
A row that spans months links to each of those months. The 25 unlinked rows are in months with no monthly row for this
permit (2023-02, 2025-06 and 2025-11). The June 2025 use report exists only as a draft.

**San Diego.** Coverage is partial and covers only forms from 2021-2023. Two survey reports were dropped. Of 393 forms,
356 contribute location rows (15 pilot-project forms, 75 rows, are marked `pilot_project`).
Forms are linked by operator and month; `product_match` shows whether a product on the form appears in that month's rows.
91 rows from November 2021 list a product that month's rows do not. 30 rows from January 2022 are unlinked because that
month has no monthly row, and 3 are unlinked because the form and filename dates fall in different months.
100 rows carry only a leading road name recognized at the start of an unsplit line. Unreadable lines, form products'
amounts, and acreage and mileage readings were left out. Further forms remain to be processed.

**Mariposa.** 32 road mentions from seven January 2026 daily reports. One report names no road. The reports name
Central Sierra Enterprise; the monthly report is filed by Central Sierra Pest Control.

## North Carolina cases

Closed NCDA&CS pesticide cases, counting investigations and citizen inquiries. They are not confirmed misuse.
- 1,079 cases: 437 investigations and 642 citizen inquiries. 411 list herbicide, 151 have a civil penalty, and penalties
  total $203,704.
- Four town names were assigned to their counties: Monroe (Union), Cerro Gordo (Columbus), Charlotte (Mecklenburg) and
  Fremont (Wayne).
- Five two-county cases are counted once under "Multiple counties", and one blank is under "County not reported".
- Clay, Martin and Swain have no cases. County-year rows do not include penalties because the source aggregates do not.

## Costs

The 76 source figures became 87 rows because 11 Naperville entries that listed several amounts were split. Each row has a
`basis` such as unit price, bid total, not-to-exceed or budget. Do not sum across bases. Named vendors are companies.

## Policies

The Arcata, Santa Rosa and Martinez summaries, and the Atlanta summary, were checked against the released documents.

## Privacy

No staff, crew, resident or complainant names, house numbers, notes or free-text narratives are included. Address-only
locations on San Diego forms were dropped, and their house-number endpoints and free-text remarks were blanked.
