# December 29 evening smaller out-of-state releases

## Lancaster County, Pennsylvania, mosquito applications, 2024-2026

Tracker id: pa-lancaster-county-herbicide. Staging source 196, `pa_lancaster_county_mosquito_applications_2024_2026`.

The spreadsheets `24-26 adulticide applications.xlsx` and `24-26 larvicide applications.xlsx` have 59 adulticide rows and 868 larvicide rows. One larvicide row is an exact duplicate of the row before it (spreadsheet rows 410 and 411, 17 July 2025). That duplicate is listed in `lancaster-duplicate-rows-not-staged.csv` and was not staged.

Staged: 926 rows, all with coordinates. 59 adulticide and 867 larvicide.

| Year | Rows |
|---|---:|
| 2024 | 170 |
| 2025 | 338 |
| 2026 | 418 |

The larvicide rate-times-area question was already asked in the 2026-12-29 evening tracker note and in the thank-you reply sent that day. No earlier Lancaster County mosquito application source was found under another name. Lancaster County already had PA DEP black fly treatments (5), PA DEP pesticide treatment areas (165) and a PA Game Commission spongy moth spray (1). Those are different programs. These mosquito rows were not held in an earlier batch.

Nine AquaDUET adulticide rows report 153.6 to 513.2 acres. AquaDUET is a truck-mounted ULV adulticide, and hundreds of acres per run at about 1 oz/acre is normal for that method. The source field comments do not describe these rows as spot treatments. The reported acres are restored to the acres column. Monroe County, PA kept a 598.71 acre adulticide row as reported, so keeping these reported ULV acres is consistent with that earlier mosquito load.

180 larvicide rows record the area in square feet. Those areas are converted to acres at 43,560 sq ft per acre. The recorded square feet stay in `area_as_recorded`. The converted square-foot areas sum to 3.705762 acres. Catch-basin counts, 163 rows, are not converted. One larvicide row records 0 acres and stays blank.

Acres are filled on 762 rows and sum to 3,038.668425.

Applicator names and site names are not stored, because many site names include street addresses. Municipality and coordinates are kept.

Pennsylvania staged state and federal records are 9,196. The Pennsylvania page and map include these 926 applications. The page does not publish an acre total for this load.

The scanned spray records are 192 pages: 2023, 66 pages; 2024, 54 pages; 2025, 22 pages; 2026, 50 pages. Sampled pages are pesticide application records for parks and county property, mostly herbicides such as Rodeo and Killzall, plus notification forms. They are not the same mosquito records as the adulticide and larvicide spreadsheets. They are not yet transcribed, so the tracker status stays delivered.

## Grundy County, Illinois, pesticide spraying log

Tracker id: il-grundy-county-herbicide. Staging source 197, `il_grundy_county_pesticide_spraying_log`.

The scanned log is two pages. Page 1 is handwritten and headed "Pesticide Spraying 2025", with 6 rows. Page 2 is a rotated 2026 recordkeeping form, with 11 rows. All 17 rows were transcribed.

| Confidence | Rows |
|---|---:|
| high | 10 |
| medium | 7 |

No acres are recorded. No coordinates are recorded, so the rows are unmapped and the Illinois map image is unchanged. Street addresses, the applicator name and the certification number are not stored.

On 26 October 2026, the Ranger Pro row is written with EPA number 432-1532, and the Round Up Quik Pro row is written with EPA number 524-517. Other rows use 524-517 for Ranger Pro and 432-1532 for Round Up Quik Pro. The EPA numbers are kept as written, with a note that they do not match the other rows. The staged chemical names follow the product names on the form.

The Illinois page count is 19,261. That page count excludes the tollway roadside source.

## Fulton County, Illinois, non-application material

Tracker id: il-fulton-county-il-herbicide-2026-12-24.

Recorded in `non-application-reference.csv` and `contract-costs.csv`, and added to `data/reference/contract_costs.json`. These figures are quotes and planned locations, not confirmed applications, and they are kept out of spray totals.

| Document | Contractor as printed | Date | Scope | Amount |
|---|---|---|---|---:|
| Estimate 1912, file named KDM Signed Quote, 2024 | JIMAX Landscape LLC | 2024-05-15 | Spray guardrails on IL 27 and IL 28, 11,000 LF (about 1.20 acre) | $2,348.50 |
| Estimate 2011 | JIMAX Landscape LLC | 2025-02-28 | Spray guardrails, 37,700 LF (about 4.3 acre) | $5,492.32 |
| Estimate 2147 | JIMAX Landscape LLC | 2026-03-06 | Guardrail and maintenance spraying, 6.70 acre total area | $6,125.15 |

The 2025 spray-location map marks road segments in red. The 2026 map marks additional road segments and two county maintenance sheds. Street addresses of those sheds are not recorded here.

Safety data sheets name Roundup PROMAX, Alligare Diuron 80 DF, Chlorsulfuron 75, Escort XP, imazapyr 4 SL and Oust XP. Those names are products supplied as sheets, not evidence of application.

Signatures and personal contact details are not recorded.

## Topeka, Kansas, contracts and location lists

Tracker id: ks-topeka-city-herbicide.

Contract No. 51722 is with Lawrence Pest Control Company for pest and rodent control services for the Building and General Services Division. The annual cost is $26,630. The contract runs through 31 October 2024, and may be renewed for three additional one-year periods. Amendment No. 1 extends it through 31 October 2025. Amendment No. 2 extends it through 31 October 2026. This is building pest and rodent service, not a herbicide application record. The three annual figures are in `contract-costs.csv`.

Three scanned location lists, 31 pages, record places and dates, such as blight roundabout, median and bridge/lot lists. They do not record products or amounts. They were not transcribed.

## Cedar Rapids, Iowa

Tracker id: cedar-rapids-ia-city-herbicide.

One scanned PDF, 43 pages, of Greg's Services work orders. Sampled pages show a date, a service type and a location, and the product table is blank. Not transcribed.

## Minnesota Department of Agriculture license list

Tracker id: mn-mda-pesticide-division-alt.

Data Request 26-258 included an active applicator license spreadsheet. It was received and withheld. The file is not in this repository, and no individual details from it are published. Nothing from the list was staged.
