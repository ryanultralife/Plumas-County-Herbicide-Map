-- Undo lancaster_pa_2024_insert.sql.
-- Removes this source, its rows, and its page registration if the registration was added.
-- Rebuilds the state page from the remaining data. NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';
DELETE FROM staging.state_page_sources WHERE source_key = 'pa_lancaster_county_park_facility_spray_records_2024';
DELETE FROM staging.state_records WHERE source_key = 'pa_lancaster_county_park_facility_spray_records_2024';
DELETE FROM staging.sources WHERE source_key = 'pa_lancaster_county_park_facility_spray_records_2024';
SELECT staging.build_state_page('PA');
COMMIT;
