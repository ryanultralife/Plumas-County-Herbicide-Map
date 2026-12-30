-- Undo vt_barre_city_pesticide_applications_2023_2026_pending_insert.sql.
-- Removes this source, its 13 inserted rows, and its page registration if the registration was added.
-- Rebuilds the state page from the remaining data. NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';

DO $undo$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'vt_barre_city_pesticide_applications_2023_2026'
    AND (record_id IS NULL OR record_id NOT IN (
    'barre_hope_20230519_p1',
    'barre_hope_20230519_p2',
    'barre_hope_20230703_p1',
    'barre_hope_20230703_p2',
    'barre_hope_20230901_p1',
    'barre_hope_20230901_p2',
    'barre_hope_20230901_p3',
    'barre_hope_20230901_p4',
    'barre_cityhall_20250630_p1',
    'barre_cityhall_20250630_p2',
    'barre_cityhall_20250714_p1',
    'barre_hope_20260606_p1',
    'barre_hope_20260606_p2'
    ));
  IF n <> 0 THEN
    RAISE EXCEPTION 'Undo stopped: vt_barre_city_pesticide_applications_2023_2026 has % unexpected record ids', n;
  END IF;
END $undo$;

DELETE FROM staging.state_page_sources WHERE source_key = 'vt_barre_city_pesticide_applications_2023_2026';
DELETE FROM staging.state_records
WHERE source_key = 'vt_barre_city_pesticide_applications_2023_2026'
  AND record_id IN (
    'barre_hope_20230519_p1',
    'barre_hope_20230519_p2',
    'barre_hope_20230703_p1',
    'barre_hope_20230703_p2',
    'barre_hope_20230901_p1',
    'barre_hope_20230901_p2',
    'barre_hope_20230901_p3',
    'barre_hope_20230901_p4',
    'barre_cityhall_20250630_p1',
    'barre_cityhall_20250630_p2',
    'barre_cityhall_20250714_p1',
    'barre_hope_20260606_p1',
    'barre_hope_20260606_p2'
  );
DELETE FROM staging.sources WHERE source_key = 'vt_barre_city_pesticide_applications_2023_2026';
SELECT staging.build_state_page('VT');
COMMIT;
