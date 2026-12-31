-- Undo wi_iowa_county_highway_herbicide_applications_2024_2026_pending_insert.sql.
-- Removes this source, its rows, and its page registration if the registration was added.
-- Rebuilds the state page from the remaining data. NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';
DELETE FROM staging.state_page_sources WHERE source_key = 'wi_iowa_county_highway_herbicide_applications_2024_2026';
DELETE FROM staging.state_records WHERE source_key = 'wi_iowa_county_highway_herbicide_applications_2024_2026';
DELETE FROM staging.sources WHERE source_key = 'wi_iowa_county_highway_herbicide_applications_2024_2026';
SELECT staging.build_state_page('WI');
COMMIT;
