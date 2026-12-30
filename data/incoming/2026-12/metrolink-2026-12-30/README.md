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

The 2024 sheet includes 4 lines dated April 17, 2023 and 2 lines dated October 28, 2026. They are kept as recorded. They are not repeats of another sheet.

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

592 product lines are not already loaded: 84 in 2022, 146 in 2023, 112 in 2024, 136 in 2025, and 114 in 2026. The 114 include 2 lines dated 2026 that sit on the 2024 sheet.

They are prepared for `staging.pending_applications` as `cpra-metrolink-staging`, batch `metrolink-2026-12-30`, because they are not drawn and the statewide placement repair is paused. They are not added to application totals.

Pounds of active ingredient on those 592 lines: 31,658.62. 201 lines are adjuvants and have no active-ingredient pounds. No other new line lacks a rate.

Amounts are the recorded ounces. Pounds use established CDPR rates. Amounts are not estimated from spray-mix gallons.

## Odd amounts

Both odd amounts are in the March 2026 record already loaded, and both were already withheld there. They are not in the 592.

| Sheet | Row | Date | Product | Recorded ounces |
|---|---:|---|---|---:|
| 2026 | 49 | 2026-03-19 | Esplanade SC | 20,000 |
| 2026 | 63 | 2026-03-21 | LI 700 | 0.32 |

## Location

Every new line has a subdivision, and most have mileposts. Some name a station or yard instead of a milepost. No coordinates are derived from mileposts, so none of these rows is drawn. The location is treated as approximate and left unmapped.

## Coverage

The request asked for 2020 to present. These workbooks start in March 2022 and run through November 20, 2026. No 2020 or 2021 application record is in this release.

## SQL

The staging SQL is outside git. Expected insert: 592 rows, 31,658.62 lb, 201 rows without pounds.
