# December 30, 2026 load order

Prepared, not run. This folder contains the registration SQL, its undo, and read-only after-load checks.
The row-insert and correction files named below are the separate December 30 load files.

Nothing in this folder has been run. Run these only at the 3 PM load, with write access. Each file is its own transaction.

Backups and undo SQL are stored separately from the repo. The undo for state-page registration is also included here.

## Order

1. cass_nd_8798_placement.sql
   - Updates 830 existing Cass County Vector Control rows, matched by exact record_id, in batches of 200.
   - Changes only staging.state_records.state_abbr, county, lat, lon and raw_props.
   - Aborts unless all 830 ids are still unmapped section codes 87-98, and none is marked confirmed.
   - Expected after: 830 placed. North Dakota 19,005 rows, 10,774 mapped. Minnesota, Clay County 1,774 rows, all mapped.
   - Does not itself rebuild the North Dakota or Minnesota page documents. Step 9 rebuilds both.
   - Undo: backup/cass_nd_8798_undo.sql, from backup/cass_nd_8798_before.csv.gz (830 rows).

2. mississippi_mfc_2024_2026_clear_acres.sql
   - Updates 7,301 existing Mississippi Forestry Commission rows, matched by exact record_id, in batches of 250.
   - Sets staging.state_records.acres to NULL, never 0. Keeps raw_props.spot_size_as_recorded.
   - Also changes staging.state_records.raw_props (drops acres_basis, adds spot_size_label), staging.sources.sha256, staging.sources.notes, staging.state_page_sources.fields, and rebuilds the Mississippi row in staging.state_page_payload.
   - Aborts unless the 7,301 ids still have acres summing to 749.09.
   - Expected after: those 7,301 acres are NULL. The 3,273 rows for 2020-2023 keep 1,200.301 acres.
   - Undo: backup/mississippi_mfc_2024_2026_undo.sql, from backup/mississippi_mfc_2024_2026_before.csv.gz (7,301 rows, acres sum 749.09) and backup/mississippi_source_metadata_before.json.gz.

3. lancaster_pa_2026_insert.sql
   - Inserts 28 product rows from 25 application forms. 10 mapped, 18 unmapped.
   - Skips a source or record id that already exists. Checks 28 rows and 10 mapped.

4. albuquerque_nm_2026_pilot_insert.sql
   - Inserts 519 forms. 458 mapped, 61 unmapped. 13 forms that do not say whether spraying was completed are held out.
   - Skips a source or record id that already exists. Checks 519 rows and 458 mapped.

5. clinton_il_spraying_log_pending_insert.sql
   - Use this updated copy, which has landmarks withheld. The registration rejects rows that differ from the reviewed values.
   - Inserts 212 spraying-log rows, all unmapped.
   - Skips a source or record id that already exists. Checks 212 rows and 0 mapped.

6. mi_huron_county_pending_insert.sql
   - Inserts 4 rows. 3 mapped, 1 unmapped.
   - Skips a source or record id that already exists. Checks 4 rows and 3 mapped.

7. mi_newaygo_crc_pending_insert.sql
   - Inserts 35 spray-day rows, all unmapped.
   - Skips a source or record id that already exists. Checks 35 rows and 0 mapped.

8. ../../irwd-ipm/irwd_ipm_pending_insert.sql
   - Replaces batch irwd-ipm-2026-12-30 in staging.pending_applications with 175 held rows, 31 mapped.
   - These stay out of public totals. Checks 175 rows and 31 mapped.

9. state_page_registration.sql
   - Last database step: run after steps 1–8.
   - Before running, confirm the saved page documents in backup/state_page_payloads_before_registration.json.gz are still the starting documents; save fresh copies if those states have since changed.
   - Looks up each loaded source by source_key and aborts if rows, mapped counts or reviewed public values differ.
   - Adds the five sources to staging.state_page_sources with explicit public fields, then directly rebuilds PA, NM, IL, MI, ND and MN.
   - Adds only raw_props.product_names_public to the 35 Newaygo rows, containing product names without product registration numbers. The original product list is kept.
   - Running it twice leaves the same registration and rebuilds the same states. It aborts if a different registration already exists.
   - Undo first: state_page_registration_undo.sql. Then undo individual loads or corrections as needed. The undo removes the five registrations and rebuilds the six states from current data.

## Ingest log staging source ids

| Log entry | staging_source_id |
|---|---|
| Cass County Vector Control mosquito applications, 2022-2026, December 30 correction | Kind is now fix. Cass is existing source 175. No new id. |
| Lancaster County park and facility herbicide application records, 2026 | Blank. Fill in after loading with the id for pa_lancaster_county_park_facility_spray_records_2026. |
| City of Albuquerque Park Management Division pesticide application forms, 2026 | Blank. Fill in after loading with the id for nm_albuquerque_park_management_pesticide_applications_2026. |
| Huron County Buildings and Grounds contractor application records, 2026 | Blank. Fill in after loading with the id for mi_huron_county_buildings_grounds_contractor_applications_2026. |
| Newaygo County Road Commission contractor brush control daily records, 2020-2026 | Blank. Fill in after loading with the id for mi_newaygo_crc_brush_control_daily_records_2020_2026. |
| Clinton County Highway Department spraying logs, 2020-2026 | Blank. Fill in after loading with the id for il_clinton_county_highway_spraying_log. |

Look up new ids after loading:

SELECT id, source_key, row_count
FROM staging.sources
WHERE source_key IN (
  'pa_lancaster_county_park_facility_spray_records_2026',
  'nm_albuquerque_park_management_pesticide_applications_2026',
  'mi_huron_county_buildings_grounds_contractor_applications_2026',
  'mi_newaygo_crc_brush_control_daily_records_2020_2026',
  'il_clinton_county_highway_spraying_log'
);

## Interactive state pages

None of the insert files registers its source for the interactive pages. Step 9 does that after the privacy review. IRWD is held in staging.pending_applications and is not a state-page source.

### Expected page documents

Rows include mapped and unmapped records. Counts are based on the documents saved on December 30 before the load.

| State | Rows before | Mapped before | Rows after | Mapped after |
|---|---:|---:|---:|---:|
| PA | 9,917 | 9,809 | 9,945 | 9,819 |
| NM | 3,077 | 3,077 | 3,596 | 3,536 |
| IL | 21,182 | 19,971 | 21,394 | 19,971 |
| MI | 59,396 | 58,872 | 59,435 | 58,875 |
| ND | 60,784 | 51,532 | 60,597 | 52,175 |
| MN | 3,992 | 2,620 | 4,179 | 2,807 |
| MS (rebuilt in step 2) | 13,008 | 13,008 | 13,008 | 13,008 |

| New source | Rows | Mapped |
|---|---:|---:|
| Lancaster 2026 | 28 | 10 |
| Albuquerque 2026 | 519 | 458 |
| Clinton IL | 212 | 0 |
| Huron MI | 4 | 3 |
| Newaygo MI | 35 | 0 |

These are interactive database document counts. The static figures stored in the repo can differ.

### Public raw_props fields

Every registered source also shows the standard date, county, product, activity and operator columns. All five operators are public agencies. Lancaster uses application_id only to count product rows from the same application form once; the id itself is not displayed.

- **PA — `pa_lancaster_county_park_facility_spray_records_2026`**: 'Date' → `application_date`, 'Through' → `application_date_end`, 'Public place' → `places_as_recorded`, 'Amount as recorded' → `amount_as_recorded`, 'Application rate as recorded' → `application_rate_as_recorded`, 'Legibility (handwriting transcription confidence)' → `confidence`, 'Location basis' → `location_basis`.
  Excluded: `application_id`, `epa_registration_as_recorded`, `location`, `note`, `size_of_area_as_recorded`, `source_page`, `transcription`.
- **NM — `nm_albuquerque_park_management_pesticide_applications_2026`**: 'Date' → `application_date`, 'Product as recorded' → `product_as_recorded`, 'Public place' → `park_as_recorded`, 'Amount of chemical as recorded' → `amount_of_chemical_as_recorded`, 'Mix rate as recorded' → `mix_rate_as_recorded`, 'Total amount applied as recorded' → `total_amount_applied_as_recorded`, 'Legibility' → `legibility`, 'Location basis' → `location`.
  Excluded: `application_id`, `confidence`, `epa_registration_as_recorded`, `location_basis`, `note`, `source_file`, `source_page`, `specific_area_as_recorded`, `transcription`.
- **IL — `il_clinton_county_highway_spraying_log`**: 'Date' → `application_date`, 'Product as recorded' → `mix_as_recorded`, 'Target' → `target_as_recorded`, 'Roads as recorded' → `location_as_recorded`, 'Legibility' → `legibility`, 'Location basis' → `location`.
  Excluded: `amount_as_recorded`, `confidence`, `date_as_recorded`, `form_position`, `note`, `source_file`, `source_page`, `transcription`, `weather_as_recorded`.
- **MI — `mi_huron_county_buildings_grounds_contractor_applications_2026`**: 'Date' → `application_date`, 'Product as recorded' → `product`, 'Target' → `target_checked`, 'Public place' → `location`, 'Amount as recorded' → `total_applied_as_recorded`, 'Unit as recorded' → `unit_as_recorded`, 'Location basis' → `location_basis`.
  Excluded: `active_ingredient`, `confidence`, `epa_reg_no`, `kind`, `location_as_written`, `location_status`, `note`, `service_checked`, `source_page`, `time_in`, `time_out`.
- **MI — `mi_newaygo_crc_brush_control_daily_records_2020_2026`**: 'Date' → `application_date`, 'Product as recorded' → `product_names_public`, 'Public area' → `location_as_written`, 'Gallons of diluted spray mixture (not totaled)' → `gallons_as_recorded`, 'Location basis' → `location`.
  Excluded: `copies_found`, `gallons_note`, `location_status`, `products_listed_on_record`, `record_id`, `record_kind`, `request_id`, `source_files`, `time_as_recorded`, `year`.

Clinton's location_as_recorded is public as 'Roads as recorded'. Before loading, landmarks that may identify a person were replaced with [landmark withheld] in 23 records; public road names remain. Eight of those records also use the same marker in their notes.
Albuquerque addresses in abq2026_r8_007 and abq2026_r8_008 are Vineyard Park, and those in abq2026_r9_029 and abq2026_r9_032 are Arroyo del Oso Park and golf course; all four are retained in the stored files. The address in abq2026_r4_099 could not be confirmed as a public park or facility and was replaced with [address withheld]. Albuquerque's specific_area_as_recorded, location_basis and note fields remain off the interactive pages.

Huron's displayed place is the public Huron County Building. Newaygo's displayed area names townships or the county; some long entries are cut to 120 characters by the existing display function.

Clinton and Newaygo have no mapped records. The existing interactive page lists unmapped-only sources and their counts under Source Data, but opens individual record details only for mapped dots. Their labels therefore carry the source-level legibility and amount information. Lancaster and Albuquerque labels also carry legibility summaries, including for their unmapped rows.

### Amounts

All five sources have NULL acres. The page totals only the acres field. Extra fields are displayed as individual text values; js/state-app.js does not sum them or convert them to pounds. Newaygo gallons are total diluted spray mixture, kept per day. Clinton exposes no amount field. Huron shows its recorded number and recorded unit separately, including one product amount that the form itself records in pounds. Albuquerque keeps each amount and unit as recorded.

### Repository privacy review

All files changed by #471 were scanned for personal information before the load. No other personal information requiring redaction was found. Earlier commits still contain the removed values; pushed history was not rewritten.

### Visibility

The registration rebuilds the database documents immediately, including at the 3 PM load. Public access to these interactive state records is currently gated until 5:10 PM Pacific on December 30, 2026 by staging.state_page_settings.open_from. Only a private preview key can read them before then. If that gate is removed or the file is run after that time, a rebuild is visible immediately without waiting for a site publish. The evening site publish does not itself rebuild these database documents.

### After-load checks

Run after_load_checks.sql after step 9. It checks the per-state and per-source counts, public fields, amounts and legibility, and checks Mississippi for retired acreage and the 749.09-acre total. The 2020–2023 Mississippi records keep 1,200.301 acres. Spot sizes remain separate and are not counted as acres.
