-- Undo sc_charleston_mosquito_treatments_pending_insert.sql.
-- Removes this source, its rows, and its page registration if the registration was added.
-- Rebuilds the state page from the remaining data. NOT RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';
DELETE FROM staging.state_page_sources WHERE source_key = 'sc_charleston_mosquito_treatments';
DELETE FROM staging.state_records WHERE source_key = 'sc_charleston_mosquito_treatments';
DELETE FROM staging.sources WHERE source_key = 'sc_charleston_mosquito_treatments';
SELECT staging.build_state_page('SC');
COMMIT;
