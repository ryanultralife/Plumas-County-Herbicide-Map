-- Bureau of Land Management chemical weed treatment in Harding County, South Dakota, 2019.
-- 1 rows, 1 mapped. Prepared for the December 31, 2026 3 PM batch. NOT RUN.
-- Run only at the scheduled batch, with write access. No database writes have been made.
-- Safe to run twice: the source and the rows are inserted only when missing.
-- The source id is assigned by staging.sources_id_seq. Look it up afterwards by source_key.
BEGIN;
SET LOCAL lock_timeout = '10s';

DO $pre$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'sd_blm_nfpors_chemical_additional';
  IF n <> 0 AND n <> 1 THEN
    RAISE EXCEPTION 'Source sd_blm_nfpors_chemical_additional already has % rows, expected 0 before load or 1 after a previous load', n;
  END IF;
END
$pre$;

INSERT INTO staging.sources (source_key, name, url, sha256, row_count, notes)
SELECT
  'sd_blm_nfpors_chemical_additional',
  'Bureau of Land Management chemical weed treatment in Harding County, South Dakota, 2019',
  'https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/BLM_Fuels_Treatment_Polys_2000_to_2024/FeatureServer/0',
  '925e1eba273c33a7d1d1b0e16ee57719949262ce7d86e5665882004ddf392a71',
  1,
  'One completed BLM chemical treatment, activity treatment 6320536, Harding County, August 9, 2019, 190 acres. Mapped at a representative point inside the source polygon. Ten other BLM polygons for South Dakota matched existing Interior rows. No license stated.'
WHERE NOT EXISTS (
  SELECT 1 FROM staging.sources WHERE source_key = 'sd_blm_nfpors_chemical_additional'
);

INSERT INTO staging.state_records (state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
SELECT v.state_abbr, v.source_key, v.record_id, v.year::int, nullif(v.county,''), v.operator, v.activity, v.chemical, nullif(v.helicopter,'')::boolean, nullif(v.acres,'')::numeric, nullif(v.lat,'')::float8, nullif(v.lon,'')::float8, v.raw_props::jsonb
FROM (VALUES
('SD','sd_blm_nfpors_chemical_additional','sd_blm_nfpors_chemical_additional_6320536','2019','Harding','BLM — South Dakota','Other / Chemical','Chemical',NULL,'190','45.269249','-103.909116','{"activity_treatment_id":6320536,"agency":"BLM","confidence":"high that this is a completed BLM chemical weed treatment; low location precision","coordinate_note":"representative point inside source polygon","date_completed":"2019-08-09","exclude_from_totals":false,"objectid":4068,"reported_actual_acres":190,"retrieved_at":"2026-12-30T10:07:08.385397-08:00","source_attribute_latitude":45.3348,"source_attribute_longitude":-103.9222,"source_url":"https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/BLM_Fuels_Treatment_Polys_2000_to_2024/FeatureServer/0","status":"Completed","treatment_category":"Other","treatment_type":"Chemical"}')
) AS v(state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
WHERE EXISTS (SELECT 1 FROM staging.sources s WHERE s.source_key = v.source_key)
  AND NOT EXISTS (
    SELECT 1 FROM staging.state_records r WHERE r.source_key = v.source_key AND r.record_id = v.record_id
  );

DO $check$
DECLARE n int; m int; mlon int;
BEGIN
  SELECT count(*), count(lat), count(lon) INTO n, m, mlon
  FROM staging.state_records
  WHERE source_key = 'sd_blm_nfpors_chemical_additional';
  IF n <> 1 OR m <> 1 OR mlon <> 1 THEN
    RAISE EXCEPTION 'expected 1 rows with 1 mapped, found % rows and % mapped', n, m;
  END IF;
END
$check$;

SELECT id, source_key, row_count FROM staging.sources WHERE source_key = 'sd_blm_nfpors_chemical_additional';

COMMIT;
