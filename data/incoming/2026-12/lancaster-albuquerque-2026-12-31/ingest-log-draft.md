# Ingest log draft

Do not add these entries to data/ingest_log.json until the data are loaded and the state page registration is live.

- Lancaster County park and facility spray records, 2025: 11 rows, 3 mapped.
- Lancaster County park and facility spray records, 2024: 30 rows, 14 mapped.
- Lancaster County park and facility spray records, 2023: 34 rows, 15 mapped.
- City of Albuquerque Park Management Division pesticide application forms, 2025: 104 loaded rows, 82 mapped. 3 forms stay in the CSV and are held out of the load because the form does not say whether spraying was completed. 3 further forms stay in the CSV and are held out as duplicates (4-2025.pdf pages 26, 29 and 33).
- City of Albuquerque Park Management Division pesticide application forms, 2024: 139 loaded rows, 99 mapped. 7 forms stay in the CSV and are held out of the load because the form does not say whether spraying was completed. 4-2024.pdf page 26 is marked VOID and is not a row.
  By application year, the 139 loaded forms from the 2024 files are 137 from 2024, 1 from 2025 and 1 from 2021 (3-2024.pdf page 43, dated 2021-03-25).

staging_source_id: look up by source_key after loading; fill in only then.

Expected interactive state page totals after loading and registering these five sources: New Mexico 3,839 rows and 3,716 mapped; Pennsylvania 10,020 rows and 9,851 mapped.

| source_key | state | rows | mapped | fingerprint (md5) |
|---|---|---:|---:|---|
| pa_lancaster_county_park_facility_spray_records_2025 | PA | 11 | 3 | 04491d8ed2743955057facf2a65c49d0 |
| pa_lancaster_county_park_facility_spray_records_2024 | PA | 30 | 14 | f487daca2d658db8ad2002796acacbf3 |
| pa_lancaster_county_park_facility_spray_records_2023 | PA | 34 | 15 | a5b8cee29e0b1e83099e62a5169f1ac3 |
| nm_albuquerque_park_management_pesticide_applications_2025 | NM | 104 | 82 | 302a85182c54a68c40177ff008ab656f |
| nm_albuquerque_park_management_pesticide_applications_2024 | NM | 139 | 99 | 5fbfd2bd1493fa62f48f44051d0418d3 |
