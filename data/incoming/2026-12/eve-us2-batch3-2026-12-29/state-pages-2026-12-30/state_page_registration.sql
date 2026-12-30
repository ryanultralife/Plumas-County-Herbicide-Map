-- Register the December 30, 2026 sources for the interactive state pages.
-- Run only after the five source inserts and the Cass and Mississippi corrections.
-- NOT RUN. One transaction. Safe to run again if the existing registration is identical.
-- Registers sources in staging.state_page_sources as #473 did, with an explicit allowlist of public fields.

BEGIN;
SET LOCAL lock_timeout = '10s';
SET LOCAL statement_timeout = '180s';

CREATE TEMP TABLE _registration_wanted ON COMMIT DROP AS
SELECT * FROM jsonb_to_recordset($config$[
 {
  "source_key": "pa_lancaster_county_park_facility_spray_records_2026",
  "st": "PA",
  "rows": 28,
  "mapped": 10,
  "label": "Lancaster County park and facility herbicide applications, 2026 (handwriting confidence: 18 high, 10 medium)",
  "kind": "treated",
  "class": "herbicide",
  "coarse": true,
  "place": "Each dot is an approximate location of a public park, trail or county facility.",
  "date_key": "application_date",
  "filing_key": "application_id",
  "method_key": null,
  "fields": {
   "Date": "application_date",
   "Through": "application_date_end",
   "Public place": "places_as_recorded",
   "Amount as recorded": "amount_as_recorded",
   "Application rate as recorded": "application_rate_as_recorded",
   "Legibility (handwriting transcription confidence)": "confidence",
   "Location basis": "location_basis"
  },
  "field_list": [
   "amount_as_recorded",
   "application_date",
   "application_date_end",
   "application_rate_as_recorded",
   "confidence",
   "location_basis",
   "places_as_recorded"
  ],
  "fingerprint": "c2171e61070d3179c7aad31ee6f55dd6"
 },
 {
  "source_key": "nm_albuquerque_park_management_pesticide_applications_2026",
  "st": "NM",
  "rows": 532,
  "mapped": 471,
  "label": "Albuquerque park pesticide applications, 2026 (357 clear, 175 partly clear)",
  "kind": "treated",
  "class": "unknown",
  "coarse": true,
  "place": "Each dot is an approximate location for a city park, trail or public facility.",
  "date_key": "application_date",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "application_date",
   "Product as recorded": "product_as_recorded",
   "Public place": "park_as_recorded",
   "Amount of chemical as recorded": "amount_of_chemical_as_recorded",
   "Mix rate as recorded": "mix_rate_as_recorded",
   "Total amount applied as recorded": "total_amount_applied_as_recorded",
   "Legibility": "legibility",
   "Location basis": "location"
  },
  "field_list": [
   "amount_of_chemical_as_recorded",
   "application_date",
   "legibility",
   "location",
   "mix_rate_as_recorded",
   "park_as_recorded",
   "product_as_recorded",
   "total_amount_applied_as_recorded"
  ],
  "fingerprint": "2fd5da3e1ba518f7bb92a3f80831950d"
 },
 {
  "source_key": "il_clinton_county_highway_spraying_log",
  "st": "IL",
  "rows": 212,
  "mapped": 0,
  "label": "Clinton County, Illinois highway spraying log (141 clear, 71 partly clear; no amounts recorded)",
  "kind": "treated",
  "class": "herbicide",
  "coarse": true,
  "place": null,
  "date_key": "application_date",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "application_date",
   "Product as recorded": "mix_as_recorded",
   "Target": "target_as_recorded",
   "Roads as recorded": "location_as_recorded",
   "Legibility": "legibility",
   "Location basis": "location"
  },
  "field_list": [
   "application_date",
   "legibility",
   "location",
   "location_as_recorded",
   "mix_as_recorded",
   "target_as_recorded"
  ],
  "fingerprint": "6230021dd72dec94b40fd9a9bf9f340d"
 },
 {
  "source_key": "mi_huron_county_buildings_grounds_contractor_applications_2026",
  "st": "MI",
  "rows": 4,
  "mapped": 3,
  "label": "Huron County buildings and grounds contractor applications, 2026",
  "kind": "treated",
  "class": "herbicide",
  "coarse": true,
  "place": "The dot is an approximate location of the Huron County Building, not the exact treated area.",
  "date_key": "application_date",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "application_date",
   "Product as recorded": "product",
   "Target": "target_checked",
   "Public place": "location",
   "Amount as recorded": "total_applied_as_recorded",
   "Unit as recorded": "unit_as_recorded",
   "Location basis": "location_basis"
  },
  "field_list": [
   "application_date",
   "location",
   "location_basis",
   "product",
   "target_checked",
   "total_applied_as_recorded",
   "unit_as_recorded"
  ],
  "fingerprint": "3d1b64fa12b7742fa3bd2db2eb555052"
 },
 {
  "source_key": "mi_newaygo_crc_brush_control_daily_records_2020_2026",
  "st": "MI",
  "rows": 35,
  "mapped": 0,
  "label": "Newaygo County Road Commission brush control daily records (gallons are total diluted spray mixture per day, not product; not totaled)",
  "kind": "treated",
  "class": "herbicide",
  "coarse": true,
  "place": null,
  "date_key": "application_date",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "application_date",
   "Product as recorded": "product_names_public",
   "Public area": "location_as_written",
   "Gallons of diluted spray mixture (not totaled)": "gallons_as_recorded",
   "Location basis": "location"
  },
  "field_list": [
   "application_date",
   "gallons_as_recorded",
   "location",
   "location_as_written",
   "product_names_public"
  ],
  "fingerprint": "3ce8107dbb5dbf43813763bd0f0204e3"
 }
]$config$::jsonb) AS x(
 source_key text, st text, rows int, mapped int, label text, kind text, class text,
 coarse boolean, place text, date_key text, filing_key text, method_key text,
 fields jsonb, field_list jsonb, fingerprint text);

DO $guard$
DECLARE
 w record;
 sid int;
 n int;
 m int;
 got text;
BEGIN
 IF NOT pg_try_advisory_xact_lock(hashtext('state_page_refresh')) THEN
   RAISE EXCEPTION 'A state page refresh is running; try again after it finishes.';
 END IF;
 LOCK TABLE staging.state_page_sources IN SHARE ROW EXCLUSIVE MODE;

 IF (SELECT count(*) FROM staging.state_page_payload WHERE state IN ('PA','NM','IL','MI','ND','MN')) <> 6 THEN
   RAISE EXCEPTION 'One or more of the six state page documents is missing.';
 END IF;

 SELECT count(*) FILTER (WHERE state_abbr='ND'), count(*) FILTER (WHERE state_abbr='ND' AND lat IS NOT NULL AND lon IS NOT NULL)
   INTO n,m FROM staging.state_records
 WHERE source_key='nd_cass_county_vector_inspections_applications';
 IF n<>19005 OR m<>10774 OR
    (SELECT count(*) FROM staging.state_records
      WHERE source_key='nd_cass_county_vector_inspections_applications'
        AND state_abbr='MN' AND county='Clay' AND lat IS NOT NULL AND lon IS NOT NULL) <> 1774 THEN
   RAISE EXCEPTION 'Run the Cass placement first. Found % North Dakota rows and % mapped.',n,m;
 END IF;

 FOR w IN SELECT * FROM _registration_wanted ORDER BY source_key LOOP
   SELECT s.id INTO sid FROM staging.sources s WHERE s.source_key=w.source_key;
   IF sid IS NULL THEN
     RAISE EXCEPTION 'Source % is not loaded. Run its insert first.', w.source_key;
   END IF;

   PERFORM 1 FROM staging.state_records r
   WHERE r.source_key=(SELECT s.source_key FROM staging.sources s WHERE s.id=sid)
   FOR SHARE;

   SELECT count(*), count(*) FILTER (WHERE r.lat IS NOT NULL AND r.lon IS NOT NULL)
     INTO n,m
   FROM staging.state_records r
   JOIN staging.sources s ON s.id=sid AND s.source_key=r.source_key;
   IF n<>w.rows OR m<>w.mapped THEN
     RAISE EXCEPTION 'Source % (id %): expected % rows and % mapped, found % and %. Run the inserts first.',
       w.source_key,sid,w.rows,w.mapped,n,m;
   END IF;

   IF EXISTS (
     SELECT 1 FROM staging.state_records r
     WHERE r.source_key=w.source_key AND (
       r.state_abbr IS DISTINCT FROM w.st
       OR r.acres IS NOT NULL
       OR (r.lat IS NULL) <> (r.lon IS NULL)
       OR r.raw_props->>'counts_toward_totals' IS NOT NULL
       OR staging.state_page_date(r.raw_props->>'application_date') IS NULL
       OR (w.filing_key IS NOT NULL AND nullif(r.raw_props->>w.filing_key,'') IS NULL)
     )
   ) THEN
     RAISE EXCEPTION 'Source % (id %) has an unexpected state, acre value, coordinate or date.',w.source_key,sid;
   END IF;

   IF EXISTS (
     SELECT 1 FROM staging.state_page_sources p
     WHERE p.source_key=w.source_key AND (
       p.label IS DISTINCT FROM w.label OR p.kind IS DISTINCT FROM w.kind
       OR p.class IS DISTINCT FROM w.class OR p.coarse IS DISTINCT FROM w.coarse
       OR p.place IS DISTINCT FROM w.place OR p.date_key IS DISTINCT FROM w.date_key
       OR p.filing_key IS DISTINCT FROM w.filing_key OR p.method_key IS DISTINCT FROM w.method_key
       OR p.fields IS DISTINCT FROM w.fields OR p.published IS DISTINCT FROM true
     )
   ) THEN
     RAISE EXCEPTION 'Source % already has a different page registration. Nothing was changed.',w.source_key;
   END IF;
 END LOOP;

 -- Newaygo's original product list includes product registration numbers.
 -- Keep that original and add a field containing only the product names.
 CREATE TEMP TABLE _newaygo_products ON COMMIT DROP AS
 SELECT r.record_id,
        (SELECT string_agg(btrim(split_part(split_part(p.part,' (',1),' - ',1)), '; ' ORDER BY p.i)
         FROM regexp_split_to_table(r.raw_props->>'products_listed_on_record', ';') WITH ORDINALITY AS p(part,i)) AS names
 FROM staging.state_records r
 WHERE r.source_key='mi_newaygo_crc_brush_control_daily_records_2020_2026';

 IF EXISTS (
   SELECT 1 FROM staging.state_records r JOIN _newaygo_products p USING(record_id)
   WHERE r.source_key='mi_newaygo_crc_brush_control_daily_records_2020_2026'
     AND r.raw_props ? 'product_names_public'
     AND r.raw_props->>'product_names_public' IS DISTINCT FROM p.names
 ) THEN
   RAISE EXCEPTION 'Newaygo already has different public product names.';
 END IF;

 UPDATE staging.state_records r
 SET raw_props=r.raw_props || jsonb_build_object('product_names_public',p.names)
 FROM _newaygo_products p
 WHERE r.source_key='mi_newaygo_crc_brush_control_daily_records_2020_2026'
   AND r.record_id=p.record_id
   AND NOT (r.raw_props ? 'product_names_public');

 -- Abort if a value that would become public differs from the records reviewed for privacy.
 FOR w IN SELECT * FROM _registration_wanted ORDER BY source_key LOOP
   SELECT md5(string_agg(
     concat_ws(chr(31),
       coalesce(r.record_id,''),coalesce(r.operator,''),coalesce(r.activity,''),
       coalesce(r.chemical,''),coalesce(r.county,''),
       (SELECT string_agg(coalesce(r.raw_props->>f.value,''),chr(31) ORDER BY f.i)
        FROM jsonb_array_elements_text(w.field_list) WITH ORDINALITY AS f(value,i))
     ), chr(30) ORDER BY r.record_id COLLATE "C"))
   INTO got
   FROM staging.state_records r WHERE r.source_key=w.source_key;
   IF got IS DISTINCT FROM w.fingerprint THEN
     RAISE EXCEPTION 'Public values for % differ from the records reviewed for privacy.',w.source_key;
   END IF;
 END LOOP;

 IF (SELECT count(*) FROM staging.state_records
     WHERE source_key='il_clinton_county_highway_spraying_log'
       AND position('[landmark withheld]' in coalesce(raw_props->>'location_as_recorded',''))>0) <> 23 THEN
   RAISE EXCEPTION 'Clinton must contain the 23 records with withheld landmarks.';
 END IF;

 IF NOT EXISTS (
   SELECT 1 FROM staging.state_records
   WHERE source_key='nm_albuquerque_park_management_pesticide_applications_2026'
     AND record_id='abq2026_r4_099'
     AND position('[address withheld]' in coalesce(raw_props->>'specific_area_as_recorded',''))>0
 ) THEN
   RAISE EXCEPTION 'Albuquerque abq2026_r4_099 must contain the withheld address marker.';
 END IF;

 IF EXISTS (
   SELECT 1 FROM staging.state_records
   WHERE source_key='il_clinton_county_highway_spraying_log'
     AND (nullif(raw_props->>'amount_as_recorded','') IS NOT NULL OR acres IS NOT NULL)
 ) THEN
   RAISE EXCEPTION 'Clinton has an unexpected amount.';
 END IF;
END
$guard$;

INSERT INTO staging.state_page_sources
 (source_key,label,kind,class,coarse,place,date_key,filing_key,method_key,fields,published,reviewed_at)
SELECT s.source_key,w.label,w.kind,w.class,w.coarse,w.place,w.date_key,w.filing_key,w.method_key,w.fields,true,now()
FROM _registration_wanted w
JOIN staging.sources s ON s.id=(SELECT x.id FROM staging.sources x WHERE x.source_key=w.source_key)
ON CONFLICT (source_key) DO NOTHING;

-- Direct rebuilds: the daily refresh skips a document built within the last 16 hours.
SELECT staging.build_state_page('PA');
SELECT staging.build_state_page('NM');
SELECT staging.build_state_page('IL');
SELECT staging.build_state_page('MI');
SELECT staging.build_state_page('ND');
SELECT staging.build_state_page('MN');

DO $verify$
DECLARE w record;
BEGIN
 FOR w IN SELECT * FROM _registration_wanted LOOP
   IF NOT EXISTS (
     SELECT 1
     FROM staging.state_page_payload p,
          jsonb_array_elements(p.payload::jsonb->'sources') e
     WHERE p.state=w.st AND e->>'key'=w.source_key
       AND (e->>'rows')::int=w.rows AND (e->>'mapped')::int=w.mapped
       AND e->>'label'=w.label
   ) THEN
     RAISE EXCEPTION 'Rebuilt % page does not show the expected counts for %.',w.st,w.source_key;
   END IF;
 END LOOP;
END
$verify$;

SELECT s.id AS staging_source_id, s.source_key, p.published, p.fields
FROM staging.sources s
JOIN staging.state_page_sources p USING (source_key)
JOIN _registration_wanted w USING (source_key)
ORDER BY s.source_key;

COMMIT;
