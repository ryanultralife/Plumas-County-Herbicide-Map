# Metrolink right-of-way pesticide use records, December 30, 2026 release

Tracker `metrolink-row-herbicide`. Additional records emailed December 30, 2026, after the December 29 release.
Nothing was written to the database. No existing row was changed.

## Files

Three pesticide-use workbooks, a response letter, and a 2026 vegetation and pest management plan.

The combined workbook has one product line per recorded application segment, in ounces, with date, beginning and ending milepost, and subdivision.

| Sheet | Product lines |
|---|---:|
| 2022 | 84 |
| 2023 | 142 |
| 2024 | 118 |
| 2025 | 136 |
| 2026 | 204 |
| Combined workbook | 684 |

The separate 2025 workbook repeats the 2025 sheet exactly, 136 lines. The separate 2026 workbook repeats the 2026 sheet exactly, 204 lines. Those 340 lines are dropped as repeats. See `metrolink-dropped-repeats.csv`.

The 2024 sheet includes 4 lines dated April 17, 2023 (rows 56-59). They remain in staging for 2022-2025 with their recorded dates.

Rows 108 and 109 of the 2024 sheet are dated October 28, 2026 (Valley, MP 4.7-9.11). They were previously counted among the 114 new rows dated 2026. The 2026 sheet does not contain these lines; its four lines for that date are on Pasadena and San Gabriel. Rows 108 and 109 sit between lines dated October 21 and October 29, 2024, and row 109 uses Syl-Coat, which does not appear anywhere in the 2026 sheet. The date therefore looks like a typing error. Both rows keep the recorded date, are flagged with suspected_date_typing_error, and are held separately in staging with hold reason metrolink_suspected_date_error.

The plan is planned work for calendar year 2026. It is not an application record and is not counted.

## Already held

92 March 2026 product lines match the rows already loaded as `cpra-metrolink` from the December 29 release, including the two amounts that were withheld there. They are not counted again.

## State data

State PUR for 2022-2025 was checked for the same product, month, county and rights-of-way site. County comes from the subdivision and mileposts, using the county boundaries from the December 29 release.

Confirmed duplicates in state data: 0. Monthly rights-of-way rows combine operators, and no state row matches one application on quantity except coincidences with a monthly total.

Possible duplicates: 168 lines share product, month, county and rights-of-way site with a state monthly row, but the quantities do not identify the application. They are kept, and not treated as confirmed.

| Year | Possible | No state row for that product, month and county |
|---|---:|---:|
| 2022 | 44 | 40 |
| 2023 | 41 | 105 |
| 2024 | 37 | 75 |
| 2025 | 46 | 90 |
| 2026 | 0 | no 2026 state PUR held |

2026 has no state PUR in the files held here.

## New rows

592 product lines are not already loaded: 84 in 2022, 146 in 2023, 112 in 2024, 136 in 2025, and 114 dated 2026. Together they have 31,658.62 lb of active ingredient. 201 lines are adjuvants and have no active-ingredient pounds.

| Destination | Rows | Pounds AI | Rows without pounds |
|---|---:|---:|---:|
| public.applications, new 2026 rows | 112 | 2,813.79 | 45 |
| staging.pending_applications, 2022-2025 | 478 | 28,830.73 | 155 |
| staging.pending_applications, two lines on the 2024 sheet with a suspected date error | 2 | 14.10 | 1 |
| Total | 592 | 31,658.62 | 201 |

The 112 new 2026 rows (44 in April, 44 in October, 24 in November) are prepared as unmapped countywide rows under cpra-metrolink, the same way as the 92 March 2026 rows. They have distinct ids. None shares an id, or the same date, product, place and amount, with those 92 rows. Replace them when 2026 CDPR PUR arrives wherever PUR covers the same use.

The 478 rows for 2022-2025 remain in staging because 168 of them may overlap state data. Staging rows are not in application totals.

Every new 2026 amount was screened as the first 92 were. All 114 are positive, use the contractor's standard rate per gallon of mix, and agree with the other products on the same segment. None is withheld. The lowest amounts are the April off-track applications, whose formulas are consistent, and the daily April mix volumes agree with the earlier spray logs except on April 13 (150 gallons recorded, 225 in the log). The October 13-20 product record and the earlier spray logs differ in mix volume, and the logs split some work across different days and segments. As with the March records, recorded amounts are kept. No manufacturing-use product is in these rows.

Amounts are the recorded ounces. Pounds use established CDPR rates. Amounts are not estimated from spray-mix gallons.

## Public counts

The 92 March 2026 rows have a December 29, 2026 entry of kind applications in data/ingest_log.json, which feeds the new-data list. That entry says the rows are unmapped countywide rows and that map totals are unchanged.

The map aggregates map_agg, map_totals() and juris_agg include only rows with coordinates, so the new unmapped rows do not change map totals, before or after a rebuild. The county summary is a generated file and would add these rows as records with no map point only when it is regenerated. The live public functions app_summary, app_records and jurisdictions read public.applications directly, so their record counts and returned records would include the 112 rows as soon as those rows are loaded.

## Odd amounts

Both odd amounts are in the March 2026 record already loaded, and both were already withheld there. They are not in the 592.

| Sheet | Row | Date | Product | Recorded ounces |
|---|---:|---|---|---:|
| 2026 | 49 | 2026-03-19 | Esplanade SC | 20,000 |
| 2026 | 63 | 2026-03-21 | LI 700 | 0.32 |

## Location

Every new line has a subdivision, and most have mileposts. Some name a station or yard instead of a milepost. No coordinates are derived from mileposts, so none of these rows is drawn. The location is treated as approximate and left unmapped.

## Coverage

The request asked for 2020 to present. These workbooks start in March 2022 and run through November 20, 2026. The 2020 to 2021 records are still missing, and a follow-up is prepared.

## SQL

The load, check and undo SQL is outside git. Expected public insert: 112 rows, 2,813.79 lb, 45 rows without pounds. Expected staging inserts: 480 rows, 28,844.83 lb, 156 rows without pounds.
