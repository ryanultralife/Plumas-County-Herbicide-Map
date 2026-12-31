-- Register the December 31, 2026 thin-state sources for the interactive state pages.
-- Run only after the four source inserts in this folder.
-- NOT RUN. One transaction. Safe to run again if the existing registration is identical.
-- Registers sources in staging.state_page_sources with an explicit allowlist of public fields.

BEGIN;
SET LOCAL lock_timeout = '10s';
SET LOCAL statement_timeout = '180s';

CREATE TEMP TABLE _registration_wanted ON COMMIT DROP AS
SELECT * FROM jsonb_to_recordset($config$
[
 {
  "source_key": "sc_charleston_mosquito_treatments",
  "st": "SC",
  "rows": 5625,
  "mapped": 5625,
  "label": "Charleston County mosquito control treatments",
  "kind": "treated",
  "class": "insecticide",
  "coarse": true,
  "place": "Most dots are the recorded treatment point. 143 backpack, container, tire or street-address records are shown at an approximate point for the county mosquito zone.",
  "date_key": "date",
  "filing_key": null,
  "method_key": "method",
  "fields": {
   "Date": "date",
   "Zone": "zone",
   "Method": "method",
   "Product": "product",
   "Location": "location_basis"
  },
  "field_list": [
   "date",
   "location_basis",
   "method",
   "product",
   "zone"
  ],
  "fingerprint": "efdcf1b45d22598806768711b8a8e132"
 },
 {
  "source_key": "sc_usfs_facts_chem_completed_pre2020",
  "st": "SC",
  "rows": 1663,
  "mapped": 531,
  "label": "USDA Forest Service treatments (FACTS), earlier years",
  "kind": "treated",
  "class": "herbicide",
  "coarse": false,
  "place": "Dot is at the treated site on national forest land.",
  "date_key": "date_completed",
  "filing_key": null,
  "method_key": "method",
  "fields": {
   "Completed": "date_completed",
   "Method": "method",
   "Equipment": "equipment"
  },
  "field_list": [
   "date_completed",
   "equipment",
   "method"
  ],
  "fingerprint": "0d8727f47d6bf8d7d7f87f40d586a89c"
 },
 {
  "source_key": "sc_usfs_facts_chem_fy2020_2025_additional",
  "st": "SC",
  "rows": 212,
  "mapped": 187,
  "label": "USDA Forest Service treatments (FACTS), additional FY2020-FY2025 rows",
  "kind": "treated",
  "class": "herbicide",
  "coarse": false,
  "place": "Dot is at the treated site on national forest land.",
  "date_key": "date_completed",
  "filing_key": null,
  "method_key": "method",
  "fields": {
   "Completed": "date_completed",
   "Method": "method",
   "Equipment": "equipment",
   "Treatment name": "treatment_name"
  },
  "field_list": [
   "date_completed",
   "equipment",
   "method",
   "treatment_name"
  ],
  "fingerprint": "7a78c618ce73ae030cd6383aa5e8dd96"
 },
 {
  "source_key": "sd_blm_nfpors_chemical_additional",
  "st": "SD",
  "rows": 1,
  "mapped": 1,
  "label": "Bureau of Land Management chemical treatment, Harding County, 2019",
  "kind": "treated",
  "class": "herbicide",
  "coarse": true,
  "place": "Dot is a representative point inside the treated area.",
  "date_key": "date_completed",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Completed": "date_completed",
   "Treatment": "treatment_type"
  },
  "field_list": [
   "date_completed",
   "treatment_type"
  ],
  "fingerprint": "c8d979c3112995de01b57c79e3e90a54"
 }
]
$config$) AS x(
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

 IF (SELECT count(*) FROM staging.state_page_payload WHERE state IN ('SC','SD')) <> 2 THEN
   RAISE EXCEPTION 'The South Carolina or South Dakota page document is missing.';
 END IF;

 FOR w IN SELECT * FROM _registration_wanted ORDER BY source_key LOOP
   SELECT s.id INTO sid FROM staging.sources s WHERE s.source_key=w.source_key;
   IF sid IS NULL THEN
     RAISE EXCEPTION 'Source % is not loaded. Run its insert first.', w.source_key;
   END IF;

   SELECT count(*), count(*) FILTER (WHERE r.lat IS NOT NULL AND r.lon IS NOT NULL)
     INTO n,m
   FROM staging.state_records r
   WHERE r.source_key=w.source_key;
   IF n<>w.rows OR m<>w.mapped THEN
     RAISE EXCEPTION 'Source % (id %): expected % rows and % mapped, found % and %. Run the inserts first.',
       w.source_key,sid,w.rows,w.mapped,n,m;
   END IF;

   IF EXISTS (
     SELECT 1 FROM staging.state_records r
     WHERE r.source_key=w.source_key AND (
       r.state_abbr IS DISTINCT FROM w.st
       OR (r.lat IS NULL) <> (r.lon IS NULL)
     )
   ) THEN
     RAISE EXCEPTION 'Source % (id %) has an unexpected state or coordinate.', w.source_key, sid;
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
     RAISE EXCEPTION 'Source % already has a different page registration. Nothing was changed.', w.source_key;
   END IF;
 END LOOP;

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
     RAISE EXCEPTION 'Public values for % differ from the records reviewed for privacy.', w.source_key;
   END IF;
 END LOOP;

 IF EXISTS (
   SELECT 1 FROM staging.state_records
   WHERE source_key='sc_charleston_mosquito_treatments'
     AND (
       raw_props ? 'FIELDTECH' OR raw_props ? 'created_user' OR raw_props ? 'COMMENTS'
       OR raw_props ? 'LOCATIONNAME' OR raw_props ? 'INSP_ID' OR raw_props ? 'REVIEWEDBY'
       OR raw_props ? 'last_edited_user'
     )
 ) THEN
   RAISE EXCEPTION 'Charleston rows contain a field that was not reviewed for publication.';
 END IF;

 IF (SELECT count(*) FROM staging.state_records
     WHERE source_key='sc_charleston_mosquito_treatments'
       AND raw_props->>'location_status'='approximate') <> 143 THEN
   RAISE EXCEPTION 'Charleston must contain the 143 approximate locations.';
 END IF;
END
$guard$;

INSERT INTO staging.state_page_sources
 (source_key,label,kind,class,coarse,place,date_key,filing_key,method_key,fields,published,reviewed_at)
SELECT w.source_key,w.label,w.kind,w.class,w.coarse,w.place,w.date_key,w.filing_key,w.method_key,w.fields,true,now()
FROM _registration_wanted w
JOIN staging.sources s ON s.source_key=w.source_key
ON CONFLICT (source_key) DO NOTHING;

SELECT staging.build_state_page('SC');
SELECT staging.build_state_page('SD');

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
     RAISE EXCEPTION 'Rebuilt % page does not show the expected counts for %.', w.st, w.source_key;
   END IF;
 END LOOP;

 IF (SELECT records FROM staging.state_page_payload WHERE state='SC') <> 8087 THEN
   RAISE EXCEPTION 'South Carolina page records expected 8087, found %', (SELECT records FROM staging.state_page_payload WHERE state='SC');
 END IF;
 IF (SELECT records FROM staging.state_page_payload WHERE state='SD') <> 1849 THEN
   RAISE EXCEPTION 'South Dakota page records expected 1849, found %', (SELECT records FROM staging.state_page_payload WHERE state='SD');
 END IF;
END
$verify$;

SELECT s.id AS staging_source_id, s.source_key, p.published, p.fields
FROM staging.sources s
JOIN staging.state_page_sources p USING (source_key)
JOIN _registration_wanted w USING (source_key)
ORDER BY s.source_key;

COMMIT;
