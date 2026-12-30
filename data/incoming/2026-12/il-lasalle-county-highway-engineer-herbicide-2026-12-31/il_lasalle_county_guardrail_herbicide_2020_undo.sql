-- Undo il_lasalle_county_guardrail_herbicide_2020_pending_insert.sql.
-- Removes this source, its 14 inserted rows, and its page registration if the registration was added.
-- Rebuilds the state page from the remaining data. NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';

DO $undo$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_lasalle_county_guardrail_herbicide_2020'
    AND (record_id IS NULL OR record_id NOT IN (
    'lasalle_2020_p04',
    'lasalle_2020_p05',
    'lasalle_2020_p06',
    'lasalle_2020_p07',
    'lasalle_2020_p08',
    'lasalle_2020_p09',
    'lasalle_2020_p10',
    'lasalle_2020_p11',
    'lasalle_2020_summary_20200616',
    'lasalle_2020_summary_20200617',
    'lasalle_2020_summary_20200618',
    'lasalle_2020_p12',
    'lasalle_2020_p13',
    'lasalle_2020_p14'
    ));
  IF n <> 0 THEN
    RAISE EXCEPTION 'Undo stopped: il_lasalle_county_guardrail_herbicide_2020 has % unexpected record ids', n;
  END IF;
END $undo$;

DELETE FROM staging.state_page_sources WHERE source_key = 'il_lasalle_county_guardrail_herbicide_2020';
DELETE FROM staging.state_records
WHERE source_key = 'il_lasalle_county_guardrail_herbicide_2020'
  AND record_id IN (
    'lasalle_2020_p04',
    'lasalle_2020_p05',
    'lasalle_2020_p06',
    'lasalle_2020_p07',
    'lasalle_2020_p08',
    'lasalle_2020_p09',
    'lasalle_2020_p10',
    'lasalle_2020_p11',
    'lasalle_2020_summary_20200616',
    'lasalle_2020_summary_20200617',
    'lasalle_2020_summary_20200618',
    'lasalle_2020_p12',
    'lasalle_2020_p13',
    'lasalle_2020_p14'
  );
DELETE FROM staging.sources WHERE source_key = 'il_lasalle_county_guardrail_herbicide_2020';
SELECT staging.build_state_page('IL');
COMMIT;
