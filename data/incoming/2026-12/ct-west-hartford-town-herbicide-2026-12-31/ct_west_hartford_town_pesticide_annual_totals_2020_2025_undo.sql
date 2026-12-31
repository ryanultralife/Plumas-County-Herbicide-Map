-- Undo ct_west_hartford_town_pesticide_annual_totals_2020_2025_pending_insert.sql.
-- Removes this source, its yearly product totals, and its page registration if added.
-- Rebuilds the state page from the remaining data. NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';
DELETE FROM staging.state_page_sources WHERE source_key = 'ct_west_hartford_town_pesticide_annual_totals_2020_2025';
DELETE FROM staging.state_records WHERE source_key = 'ct_west_hartford_town_pesticide_annual_totals_2020_2025';
DELETE FROM staging.sources WHERE source_key = 'ct_west_hartford_town_pesticide_annual_totals_2020_2025';
SELECT staging.build_state_page('CT');
COMMIT;
