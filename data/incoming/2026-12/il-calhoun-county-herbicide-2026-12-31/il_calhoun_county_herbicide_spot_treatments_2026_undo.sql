-- Undo il_calhoun_county_herbicide_spot_treatments_2026_pending_insert.sql.
-- Removes this source, its 46 inserted rows, and its page registration if the registration was added.
-- Rebuilds the state page from the remaining data. NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';

DO $undo$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_spot_treatments_2026'
    AND (record_id IS NULL OR record_id NOT IN (
    'calhoun_2026_sheet3_r02',
    'calhoun_2026_sheet3_r04',
    'calhoun_2026_sheet3_r06',
    'calhoun_2026_sheet3_r07',
    'calhoun_2026_sheet3_r08',
    'calhoun_2026_sheet3_r10',
    'calhoun_2026_sheet3_r12',
    'calhoun_2026_sheet3_r13',
    'calhoun_2026_sheet3_r15',
    'calhoun_2026_sheet3_r16',
    'calhoun_2026_sheet3_r17',
    'calhoun_2026_sheet3_r19',
    'calhoun_2026_sheet3_r20',
    'calhoun_2026_sheet3_r21',
    'calhoun_2026_sheet3_r22',
    'calhoun_2026_sheet3_r24',
    'calhoun_2026_sheet3_r25',
    'calhoun_2026_sheet3_r27',
    'calhoun_2026_sheet3_r29',
    'calhoun_2026_sheet3_r31',
    'calhoun_2026_sheet3_r33',
    'calhoun_2026_sheet3_r35',
    'calhoun_2026_sheet3_r37',
    'calhoun_2026_sheet3_r39',
    'calhoun_2026_sheet3_r41',
    'calhoun_2026_sheet3_r43',
    'calhoun_2026_sheet3_r45',
    'calhoun_2026_sheet3_r46',
    'calhoun_2026_sheet3_r48',
    'calhoun_2026_sheet3_r50',
    'calhoun_2026_sheet3_r51',
    'calhoun_2026_sheet3_r52',
    'calhoun_2026_sheet3_r53',
    'calhoun_2026_sheet3_r54',
    'calhoun_2026_sheet3_r55',
    'calhoun_2026_sheet3_r57',
    'calhoun_2026_sheet3_r58',
    'calhoun_2026_sheet3_r60',
    'calhoun_2026_sheet3_r62',
    'calhoun_2026_sheet3_r64',
    'calhoun_2026_sheet3_r66',
    'calhoun_2026_sheet3_r67',
    'calhoun_2026_sheet3_r69',
    'calhoun_2026_sheet3_r70',
    'calhoun_2026_sheet3_r71',
    'calhoun_2026_sheet3_r72'
    ));
  IF n <> 0 THEN
    RAISE EXCEPTION 'Undo stopped: il_calhoun_county_herbicide_spot_treatments_2026 has % unexpected record ids', n;
  END IF;
END $undo$;

DELETE FROM staging.state_page_sources WHERE source_key = 'il_calhoun_county_herbicide_spot_treatments_2026';
DELETE FROM staging.state_records
WHERE source_key = 'il_calhoun_county_herbicide_spot_treatments_2026'
  AND record_id IN (
    'calhoun_2026_sheet3_r02',
    'calhoun_2026_sheet3_r04',
    'calhoun_2026_sheet3_r06',
    'calhoun_2026_sheet3_r07',
    'calhoun_2026_sheet3_r08',
    'calhoun_2026_sheet3_r10',
    'calhoun_2026_sheet3_r12',
    'calhoun_2026_sheet3_r13',
    'calhoun_2026_sheet3_r15',
    'calhoun_2026_sheet3_r16',
    'calhoun_2026_sheet3_r17',
    'calhoun_2026_sheet3_r19',
    'calhoun_2026_sheet3_r20',
    'calhoun_2026_sheet3_r21',
    'calhoun_2026_sheet3_r22',
    'calhoun_2026_sheet3_r24',
    'calhoun_2026_sheet3_r25',
    'calhoun_2026_sheet3_r27',
    'calhoun_2026_sheet3_r29',
    'calhoun_2026_sheet3_r31',
    'calhoun_2026_sheet3_r33',
    'calhoun_2026_sheet3_r35',
    'calhoun_2026_sheet3_r37',
    'calhoun_2026_sheet3_r39',
    'calhoun_2026_sheet3_r41',
    'calhoun_2026_sheet3_r43',
    'calhoun_2026_sheet3_r45',
    'calhoun_2026_sheet3_r46',
    'calhoun_2026_sheet3_r48',
    'calhoun_2026_sheet3_r50',
    'calhoun_2026_sheet3_r51',
    'calhoun_2026_sheet3_r52',
    'calhoun_2026_sheet3_r53',
    'calhoun_2026_sheet3_r54',
    'calhoun_2026_sheet3_r55',
    'calhoun_2026_sheet3_r57',
    'calhoun_2026_sheet3_r58',
    'calhoun_2026_sheet3_r60',
    'calhoun_2026_sheet3_r62',
    'calhoun_2026_sheet3_r64',
    'calhoun_2026_sheet3_r66',
    'calhoun_2026_sheet3_r67',
    'calhoun_2026_sheet3_r69',
    'calhoun_2026_sheet3_r70',
    'calhoun_2026_sheet3_r71',
    'calhoun_2026_sheet3_r72'
  );
DELETE FROM staging.sources WHERE source_key = 'il_calhoun_county_herbicide_spot_treatments_2026';
SELECT staging.build_state_page('IL');
COMMIT;
