-- Undo load/state_page_registration.sql before removing the four sources.
-- None of these four sources was registered for the interactive pages beforehand.
-- Removes the four registrations and rebuilds South Carolina and South Dakota from current data.
-- NOT RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';
SET LOCAL statement_timeout = '180s';

DELETE FROM staging.state_page_sources
WHERE source_key IN (
  'sc_charleston_mosquito_treatments',
  'sc_usfs_facts_chem_completed_pre2020',
  'sc_usfs_facts_chem_fy2020_2025_additional',
  'sd_blm_nfpors_chemical_additional'
);

SELECT staging.build_state_page('SC');
SELECT staging.build_state_page('SD');

COMMIT;
