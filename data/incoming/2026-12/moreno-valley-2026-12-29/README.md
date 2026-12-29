# City of Moreno Valley PRA1221-162

Loaded 2026-12-29. Tracker id: `ca-city-of-moreno-valley-herbicide`. Raw releases stay outside git.

This is a partial load. Five more Parks and Landscape Services files are still to be retrieved, so the request
stays `delivered`. The Parks files loaded here cover 2020 and December 2025 through September 2026. CDPR PUR has
rows for the Parks permit in every year from 2020 to 2025, so the missing years are already in
`public.applications`.

79 new 2026 monthly use rows were added to `public.applications`. No existing application row was changed, no
aggregate was refreshed and `CELLS_KEY` is unchanged. Everything else here is outside application totals.

## Files

| File | Rows | Contents |
|---|---:|---|
| `parks-mspur-2020-2026.csv` | 52 | Every Parks monthly report line |
| `greentech-mspur-2023-2026.csv` | 190 | Every distinct Greentech monthly report line |
| `pur-line-matches.csv` | 163 | Monthly report lines matched to CDPR PUR |
| `dpr-ai-rates.csv` | 27 | Pounds of all active ingredients per product unit |
| `amount-withheld.csv` | 1 | Line kept with a blank amount |
| `normalize_moreno_valley.py` | | Builds the inserted rows, Mariposa pounds and `normalize_summary.json` |
| `moreno-valley-inserted-rows.csv` | 79 | The rows inserted into `public.applications` |
| `mariposa-use-log-2023-2026.csv` | 132 | Mariposa Landscapes monthly use log lines for Moreno Valley |
| `mariposa-line-pounds.csv` | 132 | Active-ingredient pounds for those lines, reference only |
| `contractor-pur-summary.csv` | 6 | Both contractors' Riverside County PUR rows, 2023-2025 |
| `parks-application-record-inventory.csv` | 20 | Handwritten Parks application records by file |
| `contract-inventory.csv` | 5 | Landscape maintenance agreements |
| `moreno-valley-contract-scope.csv` | 49 | Contract service areas, planned use |
| `contract-costs.csv` | 13 | Reference cost figures |
| `ipm-policies.csv` | 3 | Pesticide specifications in the contracts |
| `herbicide-fungicide-priority-lines.geojson` | 790 | Weed abatement program lines, reference only |
| `herbicide-fungicide-priority-summary.csv` | 6 | Segments and miles by layer type |
| `load_records.py` | | Writes the SQL that loads these files |

## Release

The City's 2026-12-29 response letter points to documents on its portal. The files loaded here are the Special
Districts 2023-2026 pesticide usage reports and five landscape agreements, two Parks and Landscape Services
archives, and a Technology Services GIS archive. The response letter itself holds no records. No PCA
recommendations or separate IPM policy were among these files.

## Parks monthly reports

The 20 Parks PDFs hold 21 monthly reports for Moreno Valley Parks & Rec., permit 3318090, with 52 lines. All were
read from scanned pages and checked by eye. Each report's line counts add up to its printed total applications.

- 2020 and December 2025: all 22 lines match CDPR PUR one to one on permit, month, registration and quantity.
  July 2020 has two reports, WEB203195446 and WEB203196474, and both are in CDPR PUR. There is no August or
  December 2020 report, and CDPR PUR has none for those months either.
- January-September 2026: 30 new lines with 301 reported applications and 770.54 lb of active ingredient, loaded
  as `cpra-moreno-valley-parks`.

## Greentech monthly reports

The 47 Greentech PDFs are 46 distinct reports with 190 lines. `2025/Greentech/9. Sept 25.pdf` is a copy of the
September 2024 report WEB243992642 and is counted once. CDPR PUR has 6 Greentech lines for September 2025.

- 2023-2025: all 141 lines match CDPR PUR one to one on contractor, month, registration and quantity.
- January-November 2026: 49 new lines with 561 reported applications and 1,374.46 lb of active ingredient, loaded
  as `cpra-moreno-valley-greentech`.
- These are the contractor's Riverside County monthly summaries. They name no customer, and CDPR PUR has 17 more
  Greentech lines in June, August and September 2023 and March 2025 that are not in this release. The 2026 rows
  may include work for other customers.
- `2026/Greentech/7. July 2026.pdf` (WEB264360918) is printed 6/2026 and was submitted 2026-07-31. The printed
  month is kept because that is the month reported to the county.
- The October 2026 Fusilade 2E line reports 8 GA. Every other Fusilade line in this release is 30 oz or less. The
  row is kept with its reported quantity and a blank amount rather than an estimated substitute.

## Pounds and fields

Pounds are the sum of all active ingredients, using the 2025 CDPR rates behind `scraper/pur_pounds.py`. The
heaviest ingredient names the row. Pocket Gopher Bait 10924-50037-AA has no 2025 CDPR use, so its rate is the
0.29% strychnine in the 2024 CDPR product table. Reported product quantities are kept in `product_qty` and
`product_unit`.

Region, land type, activity and date format follow the Riverside load `cpra-rcfcwcd`. Rows are
`unmapped-countywide` with no coordinates. The paused centroid repair covers PUR 2020-2025 and other named
sources, so these 2026 rows do not affect it. No earlier load holds these reports.

## Mariposa Landscapes use log

The 38 Mariposa PDFs are cumulative yearly sheets titled "Monthly/Annual chemical use report, Moreno Valley".
The last sheet of each year was read and checked by eye, and every product's months add up to its printed yearly
total. That gives 132 product-month lines from January 2023 through September 2026.

The log covers the contractor's work for the City, which is part of its countywide reporting. It is kept in
`staging.contractor_use` and is not added to `public.applications`. The pounds in `mariposa-line-pounds.csv` are
reference only: 195.97 lb in 2023, 361.34 lb in 2024, 428.74 lb in 2025 and 345.51 lb in 2026.

- 73 of the 99 lines from 2023-2025 fall within the contractor's Riverside County PUR row for the same month and
  product. Three of those equal the whole PUR row.
- 4 lines in August 2024 and June 2025 fall in months with two PUR rows for the product, so they are not linked
  to either.
- 22 lines have no PUR row or exceed it. 13 are Envoy. CDPR PUR has no rows for this contractor branch in
  November 2023 or May 2025.
- The 33 lines from 2026 are after the available PUR.
- 12 lines for Speedzone, Prodiamine and Cheetah in 2023-2025 have no printed unit. They are read as ounces: two
  Cheetah lines and one Speedzone line equal PUR rows in ounces, and the 2026 sheet prints ounces for those
  products.
- Registrations printed without a suffix use the CDPR registration the contractor reports. Diquat uses
  74530-61-AA-72159.

`contractor-pur-summary.csv` uses all-ingredient pounds from the CDPR archives. The contractor names and business
licenses are in `staging.contractor_use`, defined in `../ca2-agency-mspur-2026/contractor_use.sql`. Mariposa's
license is the one CDPR lists for its Fontana branch.

## Parks application records

The other 253 pages of the Parks PDFs are handwritten pesticide application records: 140 for 2020, 12 for
December 2025 and 101 for January-September 2026. Each form has a date, product amounts in ounces, a site and
equipment. Some forms list several parks. In 19 of the 20 files the number of forms equals the largest
application count on a line of that file's monthly reports. April 2020 has 40 forms against a largest line count
of 37. The forms describe the same use as the monthly reports. They are not transcribed.

Recommendation: transcribe the 101 forms from 2026 one month at a time, reconcile each month against its monthly
report, and keep them as location detail for those rows. A form that lists several parks gives one amount for
all of them, so it cannot be split by park.

## Contracts and costs

Five landscape maintenance agreements were released. They cover whole landscape maintenance, including pest
control, and are not herbicide-only contracts.

| Agreement | Contractor | Area | Term | Not to exceed |
|---|---|---|---|---:|
| 2022-49 | Greentech Landscape, Inc. | Valley, per the file name | through 2027-06-30 | not released |
| 2022-75 | Greentech Landscape, Inc. | Moreno | 2022-07-01 to 2027-06-30 | $1,736,794.50 |
| 2023-73 | Mariposa Landscapes, Inc. | North | 2023-07-01 to 2028-06-30 | $2,032,771.18 |
| 2025-152 | Mariposa Landscapes, Inc. | West | 2025-07-01 to 2030-06-30 | $2,213,719.00 |
| 2026-204 | Mariposa Landscapes, Inc. | South | 2026-10-01 to 2027-06-30 | $854,587 first year |

- 2022-49 and 2026-204 were released without their exhibits. The 2026-204 figures come from the attached council
  staff report, which totals $4,501,366 over five years with four optional extensions.
- 2025-152 prints both July 30 and June 30, 2030 as its end date. June 30, from Exhibit D, is used.
- The 2025-152 schedule prices a non-chemical alternative at $250,181.04 a year, against $190,823.64 for base
  work.
- 49 service areas are contract scope, planned use, stored without street numbers. The 13 cost figures are also
  in `data/reference/contract_costs.json`.

## Policies

The pesticide and chemical use specifications in agreements 2022-75, 2023-73 and 2025-152 are in
`staging.ipm_policies` and `data/reference/ipm_alternatives.md`.

## Weed abatement program map

Technology Services released the M&O Weed and Litter Abatement Program map, updated 2024-09-17, and three GIS
layers. The `HerbicideFungicide_rev091318` layer has 790 line segments totaling 128.66 miles. It is kept as
reference geometry in `herbicide-fungicide-priority-lines.geojson` and is not an application record.

The layer's type labels differ from the map legend. The layer has no Priority 4 and labels two groups
Priority 3, while the legend lists six priorities. The layer's own labels are kept.

| Legend priority | Legend miles | Treatment |
|---|---:|---|
| 1 Drainage course | 12 | Herbicide only |
| 2 Median/freeway crossings | 3 | Herbicide only |
| 3 Major arterials/economic development zones, reverse frontage | 7 | Complete clean up, herbicide |
| 4 Reverse frontage | 19 | Complete clean up, herbicide |
| 5 Major arterials/economic development zones, frontage | 40 | Complete clean up, herbicide |
| 6 Frontage | 53 | Upon request only, herbicide |

The vacant parcels layer (1,243 parcels, about 7,681 acres) and commercial zoning layer (150 areas, about 1,475
acres) are context for that map and are not copied.

## Privacy

No private individuals, staff or applicator names, contacts, home addresses, parcel numbers, free text, raw
files or license numbers are included.
