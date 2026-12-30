-- Undo nc_durham_county_mosquito_applications_2025_pending_insert.sql.
-- Removes this source, its rows, and its page registration if the registration was added.
-- Rebuilds the state page from the remaining data. NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';
DELETE FROM staging.state_page_sources WHERE source_key = 'nc_durham_county_mosquito_applications_2025';
DELETE FROM staging.state_records WHERE source_key = 'nc_durham_county_mosquito_applications_2025';
DELETE FROM staging.sources WHERE source_key = 'nc_durham_county_mosquito_applications_2025';
DELETE FROM staging.state_page_sources WHERE source_key = 'nc_durham_county_ulv_summary_2025';
DELETE FROM staging.state_records WHERE source_key = 'nc_durham_county_ulv_summary_2025';
DELETE FROM staging.sources WHERE source_key = 'nc_durham_county_ulv_summary_2025';
SELECT staging.build_state_page('NC');
COMMIT;
