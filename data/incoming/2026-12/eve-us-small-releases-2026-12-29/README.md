# December 29 evening smaller out-of-state releases

Loaded from the December 29 evening releases. Arizona source 193 and the earlier corrections pull request were left unchanged.

## Lancaster County, Pennsylvania, mosquito applications, 2024-2026

Tracker id: pa-lancaster-county-herbicide. Staging source 196, `pa_lancaster_county_mosquito_applications_2024_2026`.

The spreadsheets `24-26 adulticide applications.xlsx` and `24-26 larvicide applications.xlsx` have 59 adulticide rows and 868 larvicide rows. One larvicide row is an exact duplicate of the row before it (spreadsheet rows 410 and 411, 17 July 2025). That duplicate is listed in `lancaster-duplicate-rows-not-staged.csv` and was not staged.

Staged: 926 rows, all with coordinates. 59 adulticide and 867 larvicide.

| Year | Rows |
|---|---:|
| 2024 | 170 |
| 2025 | 338 |
| 2026 | 418 |

No earlier Lancaster County mosquito application source was found. Lancaster County already had PA DEP black fly treatments (5), PA DEP pesticide treatment areas (165) and a PA Game Commission spongy moth spray (1). Those are different programs. The DEP treatment areas are permits, not the county mosquito logs. None of the 5 DEP black fly sites is within 0.002 degrees of these coordinates.

Acres are filled on 573 rows and sum to 82.673. Larvicide areas recorded in square feet or catchbasins were not converted to acres. Nine AquaDUET adulticide rows report hundreds of acres at named sites, from 153.6 to 513.2. Those reported acres match rate times amount, but they are not plausible for point sites. The reported acres stay in the row properties, the acres column is blank, and they are left out of acre totals.

Applicator names and site names are not stored, because many site names include street addresses. Municipality and coordinates are kept.

The larvicide rate-times-area question was already asked. It is not asked again here.

Pennsylvania staged state and federal records went from 8,270 to 9,196. The Pennsylvania page and map were updated.

## Grundy County, Illinois, pesticide spraying log

Tracker id: il-grundy-county-herbicide. Staging source 197, `il_grundy_county_pesticide_spraying_log`.

The scanned log is two pages. Page 1 is handwritten and headed "Pesticide Spraying 2025", with 6 rows. Page 2 is a rotated 2026 recordkeeping form, with 11 rows. All 17 rows were transcribed.

| Confidence | Rows |
|---|---:|
| high | 10 |
| medium | 7 |

No acres are recorded. No coordinates are recorded, so the rows are unmapped and the Illinois map image is unchanged. Street addresses, the applicator name and the certification number are not stored.

On 26 October 2026, the Ranger Pro row is written with EPA number 432-1532, and the Round Up Quik Pro row is written with EPA number 524-517. Other rows use 524-517 for Ranger Pro and 432-1532 for Round Up Quik Pro. The EPA numbers on those two rows look swapped. The EPA numbers are kept as written in the row properties, with a note that they do not match the other rows. The staged chemical names follow the product names on the form.

Illinois staged records went from 20,418 to 20,435. The Illinois page count excludes the tollway roadside source, so the displayed count went from 19,244 to 19,261.

## Not loaded

### Topeka, Kansas, contracts

Tracker id: ks-topeka-city-herbicide. Three Lawrence Pest Control contract and amendment PDFs are pest and rodent control service contracts. They are not application records and were not loaded.

### Fulton County, Illinois

Tracker id: il-fulton-county-il-herbicide-2026-12-24. The zip has three signed contractor quotes, two spray-location maps (2025, and 2026 with maintenance sheds) and six safety data sheets. These are quotes, planned or mapped locations, and product sheets, not confirmed application logs. They were not loaded and are kept out of spray totals.

### Minnesota Department of Agriculture license list

Tracker id: mn-mda-pesticide-division-alt. Data Request 26-258 included an active applicator license spreadsheet. It was received and withheld. The file is not in this repository, and no individual details from it are published. This follows the earlier Pennsylvania pesticide business license list, which was licensing data and was not staged. Nothing from the Minnesota list was staged.

## Large scans, not transcribed

### Lancaster County scanned spray records

Four scanned PDFs: 2023, 66 pages; 2024, 54 pages; 2025, 22 pages; 2026, 50 pages. 192 pages in all. The sampled pages are handwritten pesticide application records and blank notification forms. The 2023 scans are earlier than the 2024-2026 spreadsheets, so they would add a year that is not in the loaded spreadsheets. The later scans may overlap the spreadsheets. They are worth transcribing later, especially 2023, but they are a large handwritten set and were not transcribed.

### Cedar Rapids, Iowa

Tracker id: cedar-rapids-ia-city-herbicide. One scanned PDF, 43 pages, of Greg's Services work orders, mostly for city departments. Sampled pages show a date, a service type and a location, and the product table is blank. They are not worth transcribing for product or amount unless other pages fill in the product table. Not transcribed.

### Topeka location lists

Three scanned PDFs, 9, 5 and 17 pages, 31 pages in all. They are handwritten location lists with dates, titled like "Blight Roundabout List", "Blight Median Spray List" and "WEED CONTROL/BRIDGES-LOTS". They record places and dates, not products or amounts. They could support a location-and-date list, but they would not add chemical or acreage records. Not transcribed.

## Cass County, North Dakota, section codes 87-98

Not edited. The AtvSectionsBeta layer has 43 polygons. Codes 87, 88 and 89 each occur once, in Reed. The other codes repeat across named townships, so a code alone does not identify one polygon.

The staged Cass vector rows with section codes 87-98 number 830, and all 830 are unmapped. Each of those rows also has a PLSS township-range. The layer stores township names, not PLSS numbers. Matching the polygons to PLSS townships by location gives:

- Reed: 14049
- Barnes: 13949
- Stanley: 13849
- Moorhead: 13948
- Oakport: 14048
- Mapleton: 13950
- Warren: 13850

With that inferred match, every code and township-range pair in the 830 rows matches one polygon. All 830 could be placed if that match is accepted. Codes 87 and 89 account for 15 of those rows and are unique even without the township. This is a location inference, not a field join, because the layer has no PLSS township field.
