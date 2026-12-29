# City of Moreno Valley PRA1221-162

Loaded 2026-12-29. Tracker id: `ca-city-of-moreno-valley-herbicide`. Raw releases stay outside git.

All files of the release are now covered, and the request is `ingested`.

30 new 2026 Parks monthly use rows and 33 new 2026 Mariposa Landscapes use-log rows were added to
`public.applications`. No existing application row was changed,
no aggregate was refreshed and `CELLS_KEY` is unchanged. Everything else here is outside application totals.

## Files

| File | Rows | Contents |
|---|---:|---|
| `parks-mspur-2020-2026.csv` | 161 | Every Parks monthly report line |
| `greentech-mspur-2023-2026.csv` | 190 | Every distinct Greentech monthly report line |
| `pur-line-matches.csv` | 272 | Monthly report lines matched to CDPR PUR |
| `dpr-ai-rates.csv` | 27 | Pounds of all active ingredients per product unit |
| `amount-withheld.csv` | 1 | Line kept with a blank amount |
| `normalize_moreno_valley.py` | | Builds the inserted rows, contractor reference pounds and `normalize_summary.json` |
| `moreno-valley-inserted-rows.csv` | 30 | The rows inserted into `public.applications` |
| `greentech-line-pounds.csv` | 49 | Active-ingredient pounds for the 2026 Greentech lines, reference only |
| `greentech-removed-applications-backup.csv` | 49 | Backup of the Greentech rows taken out of `public.applications` |
| `mariposa-use-log-2023-2026.csv` | 132 | Mariposa Landscapes monthly use log lines for Moreno Valley |
| `mariposa-line-pounds.csv` | 132 | Active-ingredient pounds for those lines |
| `normalize_mariposa_2026.py` | | Builds the 2026 Mariposa rows |
| `mariposa-2026-inserted-rows.csv` | 33 | The 2026 Mariposa rows inserted into `public.applications` |
| `load_mariposa_2026.py` | | Writes the SQL that loads those rows and links their contractor records |
| `contractor-pur-summary.csv` | 6 | Both contractors' Riverside County PUR rows, 2023-2025 |
| `parks-application-record-inventory.csv` | 71 | Handwritten Parks application records by file |
| `contract-inventory.csv` | 5 | Landscape maintenance agreements |
| `moreno-valley-contract-scope.csv` | 49 | Contract service areas, planned use |
| `contract-costs.csv` | 13 | Reference cost figures |
| `ipm-policies.csv` | 3 | Pesticide specifications in the contracts |
| `herbicide-fungicide-priority-lines.geojson` | 790 | Weed abatement program lines, reference only |
| `herbicide-fungicide-priority-summary.csv` | 6 | Segments and miles by layer type |
| `load_records.py` | | Writes the SQL that loads these files |

## Release

The City's 2026-12-29 response letter points to documents on its portal. The files loaded here are the Special
Districts 2023-2026 pesticide usage reports and five landscape agreements, seven yearly Parks and Landscape
Services archives for 2020-2026, and a Technology Services GIS archive. The response letter itself holds no records. No PCA
recommendations or separate IPM policy were among these files.

## Parks monthly reports

The 71 Parks PDFs hold 75 monthly reports for Moreno Valley Parks & Rec., permit 3318090, with 161 lines. All were
read from scanned pages and checked by eye. Each report's line counts add up to its printed total applications.
`report_month` is the printed month, which is the month reported to the county.

- 2020-2025: all 131 lines are in CDPR PUR. 126 match one to one on permit, month, registration and quantity.
  The other 5 are on two draft reports dated 2025-01-09: WEB254048929 for September 2023 (1 line) and
  WEB254049010 for September 2024 (4 lines). CDPR PUR holds each of those lines in the following month with the
  same product, quantity and application count. The two Roundup ProMax lines are registered 524-579-ZA on the
  drafts and 524-579-AA in CDPR PUR. They are linked as `draft_permit_next_month_product_qty_apps`.
- July 2020 has two reports, WEB203195446 and WEB203196474. April 2023 has three, WEB233727562, WEB233727625 and
  WEB233727639. All are in CDPR PUR.
- October 2023 report WEB233825206 has the status Submitted to DPR and is in CDPR PUR.
- Three reports are filed under one month and printed with the next:
  - `April_May 2024.pdf` (WEB243921679) is printed 5/2024 and corrected by hand to 4/24.
  - `Sept_Oct 2024.pdf` (WEB244000890) is printed 10/2024.
  - `Jan_Feb 2025.pdf` (WEB254070970) is printed 2/2025 and corrected by hand to 1/2025.
- There is no March 2024 report. CDPR PUR has 3 lines for that month, so no use is missing. No other month from
  January 2020 through December 2025 has CDPR PUR rows without a report here.
- April 2025 report WEB254118338 lists 11,109 oz of Cheetah Pro over 24 applications. The 24 application records
  in that file that list Cheetah Pro add up to 1,209 oz, while their Roundup ProMax amounts add up to the
  reported 4,251 oz. The reported figure is kept, and the CDPR PUR row is unchanged.
- January-September 2026: 30 new lines with 301 reported applications and 770.54 lb of active ingredient, loaded
  as `cpra-moreno-valley-parks`.

## Greentech monthly reports

The 47 Greentech PDFs are 46 distinct reports with 190 lines. `2025/Greentech/9. Sept 25.pdf` is a copy of the
September 2024 report WEB243992642 and is counted once. CDPR PUR has 6 Greentech lines for September 2025.

- 2023-2025: all 141 lines match CDPR PUR one to one on contractor, month, registration and quantity.
- January-November 2026: 49 lines with 561 reported applications and 1,374.46 lb of active ingredient are kept as
  reference in `staging.contractor_use` and `greentech-line-pounds.csv`. They were first inserted as
  `cpra-moreno-valley-greentech` and then removed. The removed rows are backed up in
  `greentech-removed-applications-backup.csv`.
- `2026/Greentech/7. July 2026.pdf` (WEB264360918) is printed 6/2026 and was submitted 2026-07-31. The printed
  month is kept because that is the month reported to the county.
- The October 2026 Fusilade 2E line reports 8 GA. Every other Fusilade line in this release is 30 oz or less. The
  line is kept with its reported quantity and blank pounds rather than an estimated substitute.

### Why Greentech is outside totals

The reports do not show that the work was only for the City of Moreno Valley.

- Each report is a one-page Riverside County monthly summary under Greentech Landscape, Inc. and its Whittier
  address. None names a customer or site.
- Greentech's 2022 proposal in agreement 2022-75 says its clients include the private sector and municipalities,
  naming San Clemente, Bell Gardens, Los Alamitos, Pasadena and Riverside. It lists a Moreno Valley satellite
  location and an earlier Moreno Valley medians contract from July 2019 to July 2023.
- CDPR PUR has no Riverside County rows for Greentech's licenses in 2020-2022, although agreement 2022-75 began
  2022-07-01. Its Riverside reporting starts in January 2023, so the countywide volume does not predate the
  contract. The January-August 2023 reports were all submitted on 2023-12-10.
- In the same years Greentech also reported use in Los Angeles and Orange counties:

| Year | Riverside | Los Angeles | Orange |
|---|---:|---:|---:|
| 2023 | 957.71 lb | 395.17 lb | 503.98 lb |
| 2024 | 1,101.42 lb | 618.87 lb | 581.21 lb |
| 2025 | 1,336.77 lb | 529.38 lb | 524.22 lb |

- CDPR PUR has 17 more Greentech lines in Riverside County (387.33 lb) in June, August and September 2023 and
  March 2025 that are not in this release. Each of those months also has a released report.
- Agreement 2022-75 asks for a separate report of the pesticides used on the City's work, with date, time and
  location. No such report was released.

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

The log covers the contractor's work for the City, which is part of its countywide reporting. All 132 lines are
in `staging.contractor_use`. `mariposa-line-pounds.csv` gives 195.97 lb in 2023, 361.34 lb in 2024, 428.74 lb in
2025 and 345.51 lb in 2026. The 2023-2025 lines are reference only, because CDPR PUR already holds the
contractor's countywide rows for those years.

### 2026 rows

The 33 lines for January-September 2026, with 345.51 lb of active ingredient, are in `public.applications` as
`cpra-moreno-valley-mariposa`. Every 2026 unit is printed on the sheet. The owner is the contractor, and region,
land type, activity and date format follow the Parks rows. All are `unmapped-countywide`.

- `staging.contractor_use` records contractor details beside application rows, as in `../ca2-agency-mspur-2026/`,
  so it is not a reason to hold these lines. Each of the 33 records there is now linked to its new `app_id` as
  `inserted_line`. The CSVs keep the match basis recorded when the log was read.
- No other 2026 Riverside load holds this use. The Parks rows are the City's own reports under permit 3318090,
  and `cpra-rcfcwcd` is the flood control district. The only shared product and month is Cheetah Pro in January
  and February, where Parks reported 1,513 and 394 oz against 6 and 4 oz here.
- **Replace these rows when 2026 CDPR PUR arrives.** They will be part of the contractor's countywide rows, so
  remove `cpra-moreno-valley-mariposa` then and relink the `staging.contractor_use` records to the PUR rows.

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

The other 887 pages of the Parks PDFs are handwritten pesticide application records: 140 for 2020, 73 for 2021,
107 for 2022, 139 for 2023, 158 for 2024, 169 for 2025 and 101 for January-September 2026. Each form has a date,
product amounts, a site and equipment. Some forms list several parks.

In 52 of the 71 files the number of forms equals the largest application count on a line of that file's monthly
reports. In 9 more it equals the total reported applications. In 9 of the remaining 10 the number of forms falls
between those two counts. July 2022 has 4 forms against 9 reported applications. The forms describe the same use
as the monthly reports. They are not transcribed.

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
