# Lancaster County, PA and City of Albuquerque, NM spray records, 2023-2025

Prepared for the December 31, 2026 batch. Nothing has been loaded. The SQL files are not test-run.

Starting totals after the December 30 load, before this batch: New Mexico 3,596 rows and 3,535 mapped; Pennsylvania 9,945 rows and 9,819 mapped.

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

4-2025.pdf pages 26, 29 and 33 are rewritten duplicates of pages 25, 27 and 28. Date, place, products, times and total amount applied agree. The three later pages stay in the CSV as held duplicates and are left out of the load; pages 25, 27 and 28 are loaded.

- abq2025_m04_026 (4-2025.pdf page 26): held out of the load and totals; kept abq2025_m04_025 (4-2025.pdf page 25). Reason: rewritten copy of the earlier page, with the same date, place, products, times and total amount applied.
- abq2025_m04_029 (4-2025.pdf page 29): held out of the load and totals; kept abq2025_m04_027 (4-2025.pdf page 27). Reason: rewritten copy of the earlier page, with the same date, place, products, times and total amount applied.
- abq2025_m04_033 (4-2025.pdf page 33): held out of the load and totals; kept abq2025_m04_028 (4-2025.pdf page 28). Reason: rewritten copy of the earlier page, with the same date, place, products, times and total amount applied.

The load has 104 forms: 32 clear, 72 partly clear, 82 mapped and 22 unmapped.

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

The load has 139 forms: 78 clear, 61 partly clear, 99 mapped and 40 unmapped. By application year, the 139 loaded forms from the 2024 files are 137 from 2024, 1 from 2025 and 1 from 2021 (3-2024.pdf page 43, dated 2021-03-25).

- abq2024_m03_043 (3-2024.pdf page 43): loaded and counted in 2021. Reason: the sheet is dated March 25, 2021. It is the kept copy; abq2021_m03_077 (3-2021.pdf page 77), the same sheet, is to be held out when the 2021 file loads to avoid counting it twice.

The repeated April 2024 amount and mix-rate mistake was reading .075 as .025 and 7.5 oz as 2.5 oz. That reading is corrected to .075 and 7.5 oz where the image supports it. The same .025 / 2.5 oz mistake was not found in the 2025 rows.

3-2024.pdf page 7 total amount applied reads 100 gallons. 3-2024.pdf page 21 total amount applied reads 280g. 4-2024.pdf pages 8 and 9 read 71368-114.

## Expected counts after this load

| State | Rows before | Mapped before | Rows added | Mapped added | Rows after | Mapped after |
|---|---:|---:|---:|---:|---:|---:|
| NM | 3,596 | 3,535 | 243 | 181 | 3,839 | 3,716 |
| PA | 9,945 | 9,819 | 75 | 32 | 10,020 | 9,851 |

## Repeats

All 331 CSV rows in the five sets were compared by date, place, product and amount, both within each set and across years, and with the prepared Lancaster 2026 (28 rows) and Albuquerque 2026 (532 rows) files. No record id occurs twice. No duplicate application was found between different years among these five sets and the 2026 files. The 2024 file does contain a form whose sheet also appears in the prepared 2021 data: 3-2024.pdf page 43 and 3-2021.pdf page 77.

Read-only database checks on December 30, 2026 found none of the five source keys or record ids in staging.state_records. Lancaster County mosquito records share some dates with these forms, but they are mosquito treatments with different products; none on those dates names the same park or a similar herbicide. The December 30 Albuquerque and Lancaster 2026 sources were not yet in the database, so their prepared files were used for the comparison.

Rewritten copies loaded once, using the earlier page: 4-2025.pdf pages 25 and 26 (Richland Hills, 2025-04-11), pages 27 and 29 (Richland park, 2025-04-14), and pages 28 and 33 (Las Marcadas, 2025-04-14). Date, place, products, times and total amount applied agree within each pair. Pages 26, 29 and 33 are held out of the load.

Possible repeats within a single year, kept as separate forms because the images do not establish that either form is a copy:

- 3-2024.pdf pages 29 and 30 (Alameda drain trail, 2024-03-19) have nearly the same details. The wording of the area, the mix units and the second EPA entry differ slightly.
- 3-2025.pdf pages 35 and 36 (Tingley Park, 2025-03-31) have similar details, but different EPA entries; the total on page 36 is overwritten.

Other forms on the same date and at the same place differ in product, amount or area.

Four forms carry a written date whose year differs from their file year: 5-2024.pdf page 6 (2025-05-22), 2-2024.pdf page 2 (2023-02-21, held out), 3-2024.pdf page 43 (2021-03-25), and Lancaster 2024 page 14 (2025-04-26). The 2024 file loads 3-2024.pdf page 43 once, with year 2021; the copy in 3-2021.pdf page 77 is to be held. The other three do not duplicate another record on their written dates.

## Location recheck

All 223 mapped CSV rows (215 of them in the load) were checked against the place name written on the form. No mapped location changed. Each mapped row names the park, trail or facility whose approximate point it uses, allowing for spelling differences that identify the same place.

- Lancaster 2023 page 9 lists Money Rocks, Greenway trail and Central. The form groups Greenway trail and Central under "Did not spray", so the point for Money Rocks stays.
- 4-2025.pdf pages 10, 12 and 13 and 4-2024.pdf page 43 were checked on the images. Some letters are hard to read, but the names identify Montano West Park, Martineztown Park and Eisenhower Pool. Their transcriptions keep the unclear letters.
- 4-2025.pdf pages 5 and 6 name Balloon Museum Dr. and Balloon Museum, the road beside that museum. Both stay at the museum's approximate point.

## Second-reading differences

Accepted means the second reading, or a correction supported by it, was used. Rejected means the second reading was not used and the first reading or the value read on the image was kept. Unclear means the field was left unclear. Amounts and units are transcribed together. Later image checks are reflected in these counts.

| Field | Accepted | Rejected | Unclear | Minor or formatting | Total |
|---|---:|---:|---:|---:|---:|
| Dates | 10 | 12 | 2 | 1 | 25 |
| Amounts and units | 42 | 62 | 11 | 4 | 119 |
| Rates | 42 | 45 | 5 | 4 | 96 |
| EPA numbers | 14 | 36 | 6 | 19 | 75 |
| Products | 15 | 56 | 31 | 34 | 136 |
| Places and specific areas | 40 | 44 | 22 | 6 | 112 |
| Targets and other notes | 9 | 2 | 3 | 0 | 14 |
| Completion status | 1 | 0 | 0 | 0 | 1 |
| Total | 173 | 257 | 80 | 68 | 578 |

| Set | Accepted | Rejected | Unclear | Minor or formatting | Total |
|---|---:|---:|---:|---:|---:|
| Lancaster 2025 | 7 | 0 | 5 | 5 | 17 |
| Lancaster 2024 | 16 | 12 | 4 | 3 | 35 |
| Lancaster 2023 | 7 | 16 | 8 | 1 | 32 |
| Albuquerque 2025 | 74 | 89 | 59 | 17 | 239 |
| Albuquerque 2024 | 69 | 140 | 4 | 42 | 255 |

## State page registration

The five sources are in ../records-releases-state-pages-2026-12-31/state_page_registration.sql with the counts below. The thirteen held Albuquerque forms are not included.

| source_key | state | rows | mapped | fingerprint (md5) |
|---|---|---:|---:|---|
| pa_lancaster_county_park_facility_spray_records_2025 | PA | 11 | 3 | 04491d8ed2743955057facf2a65c49d0 |
| pa_lancaster_county_park_facility_spray_records_2024 | PA | 30 | 14 | f487daca2d658db8ad2002796acacbf3 |
| pa_lancaster_county_park_facility_spray_records_2023 | PA | 34 | 15 | a5b8cee29e0b1e83099e62a5169f1ac3 |
| nm_albuquerque_park_management_pesticide_applications_2025 | NM | 104 | 82 | 302a85182c54a68c40177ff008ab656f |
| nm_albuquerque_park_management_pesticide_applications_2024 | NM | 139 | 99 | 5fbfd2bd1493fa62f48f44051d0418d3 |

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
