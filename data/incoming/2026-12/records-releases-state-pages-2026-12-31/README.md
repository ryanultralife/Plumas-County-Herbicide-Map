# State page registration for records received December 30, 2026

Pending registration for Arapahoe County, Durham County, Mason County, Iowa County and the Town of West Hartford. Registers six sources: Durham's ULV summary is separate from its four barrier treatments. Durham's ULV summary and West Hartford's yearly totals have kind summary.

Run state_page_registration.sql only after loading all five releases. It checks row counts, mapped counts and the privacy fingerprints of public fields. To reverse, run state_page_registration_undo.sql before removing the loaded sources.

| Source | Rows | Mapped | Kind |
|---|---:|---:|---|
| co_arapahoe_county_open_spaces_pesticide_applications_2025_2026 | 493 | 0 | treated |
| nc_durham_county_mosquito_applications_2025 | 4 | 4 | treated |
| nc_durham_county_ulv_summary_2025 | 1 | 0 | summary |
| il_mason_county_highway_herbicide_applications_2026 | 6 | 0 | treated |
| wi_iowa_county_highway_herbicide_applications_2024_2026 | 113 | 21 | treated |
| ct_west_hartford_town_pesticide_annual_totals_2020_2025 | 47 | 0 | summary |

Not loaded. Not registered. These files have not been run.
