# City of Merced PRR-2026-1043 and City of Redding PRR-2026-802

Loaded 2026-12-29. Tracker ids: `city-of-merced-pca` and `city-of-redding-pca`. Raw releases stay outside git.

Only 19 new Redding monthly use rows were added to `public.applications`. No existing application row was changed,
no aggregate was refreshed and `CELLS_KEY` is unchanged. Everything else here is outside application totals.

## Files

| File | Rows | Contents |
|---|---:|---|
| `redding-parks-mspur-2020-2026.csv` | 515 | Every Redding parks monthly report line |
| `pur-line-matches.csv` | 420 | Lines matched to CDPR PUR |
| `earlier-load-matches.csv` | 76 | Lines matched to the earlier `cpra-redding-reu` load |
| `dpr-ai-rates.csv` | 13 | Pounds of all active ingredients per product unit |
| `normalize_redding_parks.py` | | Builds `redding-parks-inserted-rows.csv` and `normalize_summary.json` |
| `redding-parks-inserted-rows.csv` | 19 | The rows inserted into `public.applications` |
| `spray-log-inventory.csv` | 7 | Spray-log pages by year |
| `spray-log-pilot-detail.csv` | 214 | Pilot transcription of 26 spray-log pages, location detail only |
| `spray-log-month-applications.csv` | 143 | Monthly application rows behind each pilot month |
| `spray-log-reconciliation-2026-08.csv` | 4 | August 2026 logs against that month's report |
| `redding-pca-recommendations.csv` | 114 | PCA recommendations, planned use |
| `merced-work-orders.csv` | 302 | Completed Merced pesticide work orders |
| `merced-work-orders-vs-merit-pur.csv` | 33 | Street-tree work orders by month against Merit PUR rows |
| `allied-merced-contractor-pur-summary.csv` | 10 | Allied Weed Control contractor PUR rows in Merced County |
| `merced-contract-scope.csv` | 179 | Allied Weed Control contract service locations, planned use |
| `contract-costs.csv` | 65 | Reference cost figures |
| `ipm-policies.csv` | 2 | Policy summaries |
| `extras.sql` | | Staging table definitions |
| `load_records.py` | | Writes the SQL that loads these files |

## City of Redding monthly reports

The yearly archives hold 85 monthly report files for City of Redding Parks Dept., permit 4500005. With one more
report found on page 53 of `Spray Logs 2022.pdf`, that is 86 documents and 515 lines covering January 2020 through
November 2026. 425 lines were read from text and 90 from scanned pages, each checked by eye.

- 2020-2025: all 420 lines match CDPR PUR one to one. 387 match on permit, month, registration and quantity.
  33 draft lines from April, May, June and August 2020 have no quantity or printed month; they match on the
  filename month and registration.
- March-November 2026: all 76 lines match the earlier `cpra-redding-reu` load.
- January and February 2026: 19 new lines. WEB264261090 has 13 lines and 98 reported applications;
  WEB264276457 has 6 lines and 14 reported applications.
- `04.2023.pdf` page 2 and `04.2023(2).pdf` are the same document, WEB233725131, counted once.
  July 2023 has two different documents, WEB233766471 and WEB233768414.
- There is no August 2023 report in the release. CDPR PUR has 8 lines for that month, so no use is missing.

### August 2022 duplicate

CDPR PUR has two identical Merit 2F rows (12 ML) and two identical Ranger Pro rows (112 OZ) for August 2022.
Both copies are in the published CDPR 2022 archive, so this is not a loading error. The release explains it:
WEB223591355, found in the 2022 spray logs, reports those two lines, and WEB223601383 (`8.2022.pdf`) repeats them
without application counts alongside Rotary 2 SL and Vastlan. The spray logs show one Merit use and eight
glyphosate uses totaling 112 oz, written there as Roundup ProMax. The existing PUR rows were left unchanged.

### August 2026

`08.2026.pdf` (WEB264379792) is printed as 9/2026 and was submitted 2026-09-02. `09.2026.pdf` (WEB264393563) is
also printed 9/2026 and was submitted 2026-09-28. The August 2026 spray logs reconcile with `08.2026.pdf`, so it is
August use and the earlier load's 2026-08-01 date is right. `report_month` is 2026-08.

### Pounds and fields

Pounds are the sum of all active ingredients, using the 2025 CDPR rates behind `scraper/pur_pounds.py`. The
heaviest ingredient names the row. Aloft LC G (59639-215) is 0.00375 lb per pound of product, clothianidin 0.25%
plus bifenthrin 0.125%, and is named for clothianidin. Four adjuvant lines have no ingredient or amount.
15 rows carry 173.638891 lb. Reported product quantities are kept in `product_qty` and `product_unit`.

Region, land type, owner and the ISO date follow `cpra-redding-reu`. The new source `cpra-redding-parks` keeps
these rows apart from that load. Rows are `unmapped-countywide` with no coordinates. The paused centroid repair
and its undo cover only PUR 2020-2025 and other named sources, so these rows do not affect it.

## City of Redding spray logs

`cpra-shasta-redding-spray` is a different record set: 2026 rights-of-way monthly lines of the contractor
Redding Spray Service. None of these parks spray logs is in it.

| Year | Pages | Handwritten forms | Typed emails | Other | Pilot | Untranscribed |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 0 | | | | | |
| 2021 | 139 | 94 | 44 | 1 blank | 4 | 134 |
| 2022 | 71 | 44 | 26 | 1 monthly report | 4 | 66 |
| 2023 | 0 | | | | | |
| 2024 | 89 | 56 | 33 | | 3 | 86 |
| 2025 | 103 | 54 | 47 | 2 typed spreadsheet | 3 | 100 |
| 2026 | 106 | 50 | 56 | | 12 | 94 |

The pilot read 26 pages from the images: 18 handwritten forms across all five years and 8 typed emails.
It produced 214 product rows. 177 are clear, 32 have an uncertain park name and 5 an uncertain amount.
All 214 rows have a date, product, amount and unit. 12 of the 18 forms were fully clear. Some 2026 scans cut off
the left edge of the park column. Reading 15 forms took about 64 seconds once pages were rotated, roughly 7 minutes
per 100 pages, before checking.

August 2026 is fully covered by pages 83-91 of the 2026 logs. Vastlan (145 oz), Pendulum (12 oz) and landscape
Ranger Pro (30 oz) match the monthly report exactly. Rights-of-way Ranger Pro is 135 oz in the logs against 133 oz
reported; the 2 oz difference equals one separate stump treatment on 2026-08-07.

Pilot rows are location detail for the monthly rows and are stored in `staging.spray_log_detail`.
Amounts and units are as written. Applicator names are not stored.

Recommendation: transcribe the remaining 480 pages one full month at a time, starting with 2026, and reconcile
each month against its monthly report before keeping it. Normalize park names against a fixed list of Redding
parks. The 198 typed emails can be pre-filled by text recognition and then checked.

## City of Redding PCA recommendations

114 distinct recommendations from 2020-2026 are planned use in `staging.planned_use`, category
`pca_recommendation`, with no coordinates. Three duplicate copies were counted once. Product labels attached to
recommendations are reference only. One 2022 recommendation is dated 2022-02-15 with a printed expiration of
2021-12-31, kept as printed.

## City of Merced work orders

- The two park workbooks are identical: 1,170 work requests. 14 record a completed spray or treatment in their
  completion comments (7 weed sprays, 5 ant treatments, 1 rodent treatment, 1 tree spray). Four of the ant
  treatments were recorded on 2021-09-29 at two parks.
- The tree workbook has 71 requests with task PEST. 59 were completed treatments; the other 12 were open,
  duplicates or closed without treatment. Another 44 requests under other task codes record a completed Merit
  application in their completion comments, for 103 street-tree work orders.
- The Tyler scan has 228 work orders. 218 are pesticide application, pest abatement or pest control, and 185 of
  those are work complete. A visual spot check of 16 rows matched the recognized number, activity, status and dates.

The 302 completed work orders are in `staging.city_work_orders`. Locations are residential, so only the citywide
area is stored. No addresses, names or comments are kept. Two AS400 work orders note 10 gallons, which is kept as
`reported_mix_gallons` and is not a product amount.

### Against Merit PUR

City of Merced permit 2401189 has 18 Merit 75 WSP rows in 2020-2025. 183 of the 197 street-tree work orders
completed in those years fall in one of those 18 months, and 14 of the 18 months have work orders. Work orders are
often closed in batches on one day. The work orders look like part of the same Merit program, but they are
incomplete: April 2020, March 2022, September 2024 and March 2025 have Merit use and no completed work order, and
months with few work orders can have large quantities. 14 work orders were completed in months with no Merit PUR
row. The 81 work orders completed in 2026 are after the available PUR.

## Allied Weed Control

The file is a services agreement from 2026-07-01 to 2028-06-30, not an invoice. It contains no application lines.

- Allied's own permit 2410735 has 12 Merced PUR rows in 2022-2025, mostly commodity fumigation.
- Under its contractor license, Allied has 678 Merced County PUR rows in 2020-2025, 667 of them rights of way.
  These rows have no permit, location or customer, so they cannot be tied to city work. All are already in
  `public.applications`.
- 179 service locations listed in the agreement are contract scope, planned use, stored without street numbers.
- Exhibit B has 62 fee lines. Line 27 has a handwritten $487.00 replacing a struck $487.01. With that correction
  the lines sum to exactly the printed $122,163.00. The earlier apparent gap came from misread and missed lines.
  The figures are also in `data/reference/contract_costs.json`.

## Policies

Both policy summaries are in `staging.ipm_policies` and `data/reference/ipm_alternatives.md`.

## Privacy

No private individuals, staff or applicator names, contacts, home addresses, free text, raw files or license
numbers are included.
