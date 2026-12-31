-- Undo il_calhoun_county_herbicide_annual_totals_2026_pending_insert.sql.
-- Removes this source, its 4 inserted rows, and its page registration if the registration was added.
-- Rebuilds the state page from the remaining data. NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';

DO $undo$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026'
    AND (record_id IS NULL OR record_id NOT IN (
    'calhoun_2026_annual_01',
    'calhoun_2026_annual_02',
    'calhoun_2026_annual_03',
    'calhoun_2026_annual_04'
    ));
  IF n <> 0 THEN
    RAISE EXCEPTION 'Undo stopped: il_calhoun_county_herbicide_annual_totals_2026 has % unexpected record ids', n;
  END IF;
END $undo$;

DELETE FROM staging.state_page_sources WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026';
DELETE FROM staging.state_records
WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026'
  AND record_id IN (
    'calhoun_2026_annual_01',
    'calhoun_2026_annual_02',
    'calhoun_2026_annual_03',
    'calhoun_2026_annual_04'
  );
DELETE FROM staging.sources WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026';
SELECT staging.build_state_page('IL');
COMMIT;
