# Lancaster County, PA and City of Albuquerque, NM spray records, 2023-2025

Prepared for the December 31, 2026 batch. Nothing has been loaded. The SQL files are not test-run.

Starting totals after the December 30 load, before this batch: New Mexico 3,596 rows and 3,536 mapped; Pennsylvania 9,945 rows and 9,819 mapped.

## Lancaster County park and facility spray records

| Year | CSV rows | Clear | Partly clear | Mapped | Load rows | Load mapped |
|---|---:|---:|---:|---:|---:|---:|
| 2025 | 11 | 4 | 7 | 3 | 11 | 3 |
| 2024 | 30 | 20 | 10 | 14 | 30 | 14 |
| 2023 | 34 | 21 | 13 | 15 | 34 | 15 |

Forms that name more than one place stay one unmapped row.

Second-reading decisions checked against the page images:

- Lancaster 2025 page 19 is dated 5/27/25. The date is 2025-05-27.
- Lancaster 2024 page 21: the month is overwritten and the day is 11. The date is kept as [unclear]/11/24, and application_date stays blank.
- Lancaster 2024 page 27 reads 2.5 gallons, not .25 gallons. The first reading is kept.
- Lancaster 2024 page 31 reads 9 oz. The second reading is accepted.
- Lancaster 2024 page 25 reads Onmark. The second reading is accepted.
- Lancaster 2023 page 59 reads 6 oz/Gal H2O. The first reading is kept, and the row stays clear.
- Lancaster 2023 page 21 reads ross bow, with the initial letter cut off. The cut-off reading is kept.

## City of Albuquerque park pesticide application forms, 2025

The CSV has 110 forms, one row per form. 35 are clear and 75 are partly clear. 87 rows are placed at an approximate point for a named park or facility.

Three forms do not say whether spraying was completed, and they show no applied amount and no completed time. They stay in the CSV with application_status "not explicitly stated; no applied amount and no completed time" and the note "The form does not say whether spraying was completed." They are left out of the load SQL and the registration counts.

Held out of the load:

- 5-2025.pdf page 7: start time, completed time and total amount applied are blank.
- 4-2025.pdf page 7: start time, completed time and total amount applied are blank. "Too windy" is written across the total amount and weather areas. That does not say whether spraying was completed, and it is not a written applied amount.
- 4-2025.pdf page 48: start time is written, completed time and total amount applied are blank.

3-2025.pdf page 17 has a blank total amount applied, but time completed is written as 10:07 AM, so it stays in the load.

The load has 107 forms: 35 clear, 72 partly clear, 84 mapped and 23 unmapped.

May 2025 page 5 reads Eisenhower pool. The point for Eisenhower Pool is kept.

March 2025 page 21 reads 3-21-25. March 2025 page 27 reads 3/24/25. March 2025 page 32 reads 3-29-25. April 2025 page 4 reads 4/4/25. April 2025 page 45 total amount applied reads 50.

Where the product is written QWEST and EPA registration 12753 is clear on the same form, the spelling is kept as written and the product is Quest on the basis of that number. The row is not marked unclear for that spelling alone. Ranger spellings with no clear EPA registration number on the same form stay unclear where the letter is not clear.

No 2025 form was marked VOID.

## City of Albuquerque park pesticide application forms, 2024

The CSV has 146 forms. 4-2024.pdf page 26 is marked VOID and is not a row. 85 are clear and 61 are partly clear. 104 rows are placed at an approximate point for a named park or facility.

Of the 8 forms that do not say whether spraying took place:

Held out of the load, because there is no written applied amount and no completed time:

- 9-2024.pdf page 5: total amount, times and weather are blank.
- 8-2024.pdf page 2: total amount and completed time are blank. A start time is written.
- 8-2024.pdf page 8: total amount and completed time are blank. A start time is written.
- 7-2024.pdf page 2: total amount and completed time are blank. A start time is written.
- 6-2024.pdf page 2: "30g" is written on the EPA NO. line. The total amount applied line is blank, and the completed time is blank. The 30g is not a written applied amount.
- 3-2024.pdf page 20: total amount applied and both times are blank.
- 2-2024.pdf page 2: start time is written. Total amount applied and completed time are blank.

Kept in the load:

- 5-2024.pdf page 4: total amount applied is blank, but time completed is written as 11:05a.

The held forms stay in the CSV with application_status "not explicitly stated; no applied amount and no completed time" and the note "The form does not say whether spraying was completed."

The load has 139 forms: 78 clear, 61 partly clear, 99 mapped and 40 unmapped.

The repeated April 2024 amount and mix-rate mistake was reading .075 as .025 and 7.5 oz as 2.5 oz. That reading is corrected to .075 and 7.5 oz where the image supports it. The same .025 / 2.5 oz mistake was not found in the 2025 rows.

3-2024.pdf page 7 total amount applied reads 100 gallons. 3-2024.pdf page 21 total amount applied reads 280g. 4-2024.pdf pages 8 and 9 read 71368-114.

## Expected counts after this load

| State | Rows before | Mapped before | Rows added | Mapped added | Rows after | Mapped after |
|---|---:|---:|---:|---:|---:|---:|
| NM | 3,596 | 3,536 | 246 | 183 | 3,842 | 3,719 |
| PA | 9,945 | 9,819 | 75 | 32 | 10,020 | 9,851 |

## Files

- pa_lancaster_county_park_facility_spray_records_2025.csv
- pa_lancaster_county_park_facility_spray_records_2024.csv
- pa_lancaster_county_park_facility_spray_records_2023.csv
- nm_albuquerque_park_management_pesticide_applications_2025_pilot.csv
- nm_albuquerque_park_management_pesticide_applications_2024_pilot.csv
- lancaster_pa_2025_insert.sql and lancaster_pa_2025_undo.sql
- lancaster_pa_2024_insert.sql and lancaster_pa_2024_undo.sql
- lancaster_pa_2023_insert.sql and lancaster_pa_2023_undo.sql
- albuquerque_nm_2025_insert.sql and albuquerque_nm_2025_undo.sql
- albuquerque_nm_2024_insert.sql and albuquerque_nm_2024_undo.sql
- state-page-registration-draft.md
- ingest-log-draft.md
- tracker-outcome.md

Applicator names, license numbers, signatures, phone numbers and street addresses are not stored.
