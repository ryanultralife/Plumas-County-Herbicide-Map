# State page registration - prepared, not applied

Included in ../records-releases-state-pages-2026-12-31/state_page_registration.sql. Register only after the load files have been run. Counts are loaded rows, not CSV rows. Held Albuquerque forms are not loaded and are not registered.

Starting totals after the December 30 load: New Mexico 3,596 rows and 3,536 mapped; Pennsylvania 9,945 rows and 9,819 mapped.

| source_key | state | rows | mapped | fingerprint (md5) |
|---|---|---:|---:|---|
| pa_lancaster_county_park_facility_spray_records_2025 | PA | 11 | 3 | 04491d8ed2743955057facf2a65c49d0 |
| pa_lancaster_county_park_facility_spray_records_2024 | PA | 30 | 14 | f487daca2d658db8ad2002796acacbf3 |
| pa_lancaster_county_park_facility_spray_records_2023 | PA | 34 | 15 | a5b8cee29e0b1e83099e62a5169f1ac3 |
| nm_albuquerque_park_management_pesticide_applications_2025 | NM | 107 | 84 | 41a1724b6115b8e20917b4079ea5323e |
| nm_albuquerque_park_management_pesticide_applications_2024 | NM | 139 | 99 | 7b1a9d0168a0b0fb376cfe472f6f992c |

| State | Rows before | Mapped before | Rows added | Mapped added | Rows after | Mapped after |
|---|---:|---:|---:|---:|---:|---:|
| NM | 3,596 | 3,536 | 246 | 183 | 3,842 | 3,719 |
| PA | 9,945 | 9,819 | 75 | 32 | 10,020 | 9,851 |

The static states/new-mexico/index.html and states/pennsylvania/index.html files on this branch still show the counts from before the December 30 load. After this registration is live, update the static pages from the rebuilt interactive page documents and check them against the totals above.
