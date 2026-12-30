# State page registration for records received December 30, 2026

Pending registration for Arapahoe County, Durham County, Mason County, Iowa County and the Town of West Hartford. Registers six sources: Durham's ULV summary is separate from its four barrier treatments. Durham's ULV summary and West Hartford's yearly totals have kind summary.

Run state_page_registration.sql only after loading all releases listed below, including Lancaster 2023-2025, Albuquerque 2024-2025, Calhoun, Barre and LaSalle. It checks row counts, mapped counts and the privacy fingerprints of public fields. To reverse, run state_page_registration_undo.sql before removing the loaded sources.

| Source | Rows | Mapped | Kind |
|---|---:|---:|---|
| co_arapahoe_county_open_spaces_pesticide_applications_2025_2026 | 493 | 0 | treated |
| nc_durham_county_mosquito_applications_2025 | 4 | 4 | treated |
| nc_durham_county_ulv_summary_2025 | 1 | 0 | summary |
| il_mason_county_highway_herbicide_applications_2026 | 6 | 0 | treated |
| wi_iowa_county_highway_herbicide_applications_2024_2026 | 113 | 20 | treated |
| ct_west_hartford_town_pesticide_annual_totals_2020_2025 | 47 | 0 | summary |
| pa_lancaster_county_park_facility_spray_records_2025 | 11 | 3 | treated |
| pa_lancaster_county_park_facility_spray_records_2024 | 30 | 14 | treated |
| pa_lancaster_county_park_facility_spray_records_2023 | 34 | 15 | treated |
| nm_albuquerque_park_management_pesticide_applications_2025 | 107 | 84 | treated |
| nm_albuquerque_park_management_pesticide_applications_2024 | 139 | 99 | treated |
| il_calhoun_county_herbicide_spot_treatments_2026 | 46 | 0 | treated |
| il_calhoun_county_herbicide_annual_totals_2026 | 4 | 0 | summary |
| vt_barre_city_pesticide_applications_2023_2026 | 13 | 13 | treated |
| il_lasalle_county_guardrail_herbicide_2020 | 14 | 0 | treated |

## Calhoun, Barre and LaSalle

| source_key | state | kind | rows | mapped | fingerprint (md5) |
|---|---|---|---:|---:|---|
| il_calhoun_county_herbicide_spot_treatments_2026 | IL | treated | 46 | 0 | fba62c6c0498b5bbf004ff511d72dcd6 |
| il_calhoun_county_herbicide_annual_totals_2026 | IL | summary | 4 | 0 | e072516fd08f9c990b85a9cc734cae23 |
| vt_barre_city_pesticide_applications_2023_2026 | VT | treated | 13 | 13 | 163d38bfb5544be69e27aa1ded003fa1 |
| il_lasalle_county_guardrail_herbicide_2020 | IL | treated | 14 | 0 | 522c5dfbfe497685f1b763962fe227ce |

Expected rows in staging.state_records, assuming Mason County (6 unmapped rows) loads first:

| State | Measure | Before these releases | Added | After |
|---|---|---:|---:|---:|
| Illinois | All stored rows, after Mason County | 20,441 | 64 | 20,505 |
| Illinois | Mapped rows | 19,243 | 0 | 19,243 |
| Illinois | Treated-source rows, after Mason County | 20,441 | 60 | 20,501 |
| Illinois | Summary rows | 0 | 4 | 4 |
| Vermont | All stored rows | 1,544 | 13 | 1,557 |
| Vermont | Mapped rows | 1,543 | 13 | 1,556 |

Calhoun's 4 annual rows are summaries and are not counted as applications. Barre's 13 rows are 6 visits. LaSalle's 14 rows are 13 daily applications.

Winnebago and Madera have notes only. Mariposa goes into public.applications and staging.planned_use and is not registered by this file.

Together, this file registers 15 sources, 1,062 rows, of which 252 are mapped. All 15 are registered as published after their row counts, mapped counts and fingerprints pass.

Lancaster and Albuquerque fingerprints:

| source_key | state | rows | mapped | fingerprint (md5) |
|---|---|---:|---:|---|
| pa_lancaster_county_park_facility_spray_records_2025 | PA | 11 | 3 | 04491d8ed2743955057facf2a65c49d0 |
| pa_lancaster_county_park_facility_spray_records_2024 | PA | 30 | 14 | f487daca2d658db8ad2002796acacbf3 |
| pa_lancaster_county_park_facility_spray_records_2023 | PA | 34 | 15 | a5b8cee29e0b1e83099e62a5169f1ac3 |
| nm_albuquerque_park_management_pesticide_applications_2025 | NM | 107 | 84 | 41a1724b6115b8e20917b4079ea5323e |
| nm_albuquerque_park_management_pesticide_applications_2024 | NM | 139 | 99 | 7b1a9d0168a0b0fb376cfe472f6f992c |

Expected interactive state page totals, starting from the totals after the December 30 load:

| State | Rows before | Mapped before | Rows added | Mapped added | Rows after | Mapped after |
|---|---:|---:|---:|---:|---:|---:|
| NM | 3,596 | 3,536 | 246 | 183 | 3,842 | 3,719 |
| PA | 9,945 | 9,819 | 75 | 32 | 10,020 | 9,851 |

Not loaded. Not registered. These files have not been run.

The combined draft log is ingest-log-draft-midday.md.
