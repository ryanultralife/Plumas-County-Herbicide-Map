-- Register the December 30, 2026 records releases for the interactive state pages.
-- Run only after the five source inserts for these releases.
-- NOT RUN. One transaction. Safe to run again if the existing registration is identical.
-- Registers sources in staging.state_page_sources with an explicit allowlist of public fields.

BEGIN;
SET LOCAL lock_timeout = '10s';
SET LOCAL statement_timeout = '180s';

CREATE TEMP TABLE _registration_wanted ON COMMIT DROP AS
SELECT * FROM jsonb_to_recordset($config$
[
 {
  "source_key": "co_arapahoe_county_open_spaces_pesticide_applications_2025_2026",
  "st": "CO",
  "rows": 493,
  "mapped": 0,
  "label": "Arapahoe County Open Spaces pesticide applications, 2025-2026",
  "kind": "treated",
  "coarse": true,
  "place": "Entries name a county park, open space or trail. No points are drawn yet.",
  "date_key": "application_datetime",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "application_datetime",
   "Place": "place_as_recorded",
   "Product as recorded": "product_as_recorded",
   "Amount as recorded": "amount_as_recorded",
   "Dilution rate as recorded": "dilution_rate_as_recorded"
  },
  "field_list": [
   "amount_as_recorded",
   "application_datetime",
   "dilution_rate_as_recorded",
   "place_as_recorded",
   "product_as_recorded"
  ],
  "fingerprint": "42f617129c2cccb5799176d96a29984c",
  "class": "unknown"
 },
 {
  "source_key": "nc_durham_county_mosquito_applications_2025",
  "st": "NC",
  "rows": 4,
  "mapped": 4,
  "label": "Durham County, NC mosquito control applications, 2025",
  "kind": "treated",
  "coarse": true,
  "place": "4 barrier records share an approximate point on S Ellerbee Creek Trail.",
  "date_key": "date",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "date",
   "Period": "period",
   "Place": "place",
   "Product as recorded": "product_as_recorded",
   "Mix as recorded": "mix_as_recorded",
   "Location precision": "location_precision"
  },
  "field_list": [
   "date",
   "location_precision",
   "mix_as_recorded",
   "period",
   "place",
   "product_as_recorded"
  ],
  "fingerprint": "b200e3dca4ae3ac944e6ea54859960d8",
  "class": "unknown"
 },
 {
  "source_key": "nc_durham_county_ulv_summary_2025",
  "st": "NC",
  "rows": 1,
  "mapped": 0,
  "label": "Durham County, NC ULV mosquito spraying summary, fall 2025",
  "kind": "summary",
  "coarse": true,
  "place": "1 ULV summary for the Trinity Park area; not mapped.",
  "date_key": null,
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Period": "period",
   "Place": "place",
   "Product as recorded": "product_as_recorded",
   "Location precision": "location_precision"
  },
  "field_list": [
   "location_precision",
   "period",
   "place",
   "product_as_recorded"
  ],
  "fingerprint": "22fca6f049036d39d8012afa089b68d2",
  "class": "unknown"
 },
 {
  "source_key": "il_mason_county_highway_herbicide_applications_2026",
  "st": "IL",
  "rows": 6,
  "mapped": 0,
  "label": "Mason County, IL highway herbicide applications, July 2026",
  "kind": "treated",
  "coarse": true,
  "place": "County highways in Mason County, Illinois. No points are drawn.",
  "date_key": "date",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "date",
   "Place": "place",
   "Product as recorded": "product_as_recorded",
   "Application rate": "application_rate_as_recorded",
   "Mixing ratio": "mix_as_recorded"
  },
  "field_list": [
   "application_rate_as_recorded",
   "date",
   "mix_as_recorded",
   "place",
   "product_as_recorded"
  ],
  "fingerprint": "416124417f58bdc6035ca0af428be377",
  "class": "unknown"
 },
 {
  "source_key": "wi_iowa_county_highway_herbicide_applications_2024_2026",
  "st": "WI",
  "rows": 113,
  "mapped": 20,
  "label": "Iowa County Highway Department roadside herbicide applications, 2024-2026",
  "kind": "treated",
  "coarse": true,
  "place": "Entries name a road or road segment in Iowa County, Wisconsin. Points represent only road segments between recorded endpoints; 93 entries are unmapped.",
  "date_key": "date_as_recorded",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "date_as_recorded",
   "Year": "year",
   "Place": "place_as_recorded",
   "Side": "side_as_recorded",
   "Amount as recorded": "amount_as_recorded",
   "Amount kind": "amount_kind",
   "Preprinted products and rates, not confirmed": "preprinted_products_and_rates_not_confirmed",
   "Flags": "flags",
   "Location precision": "location_precision"
  },
  "field_list": [
   "amount_as_recorded",
   "amount_kind",
   "date_as_recorded",
   "flags",
   "location_precision",
   "place_as_recorded",
   "preprinted_products_and_rates_not_confirmed",
   "side_as_recorded",
   "year"
  ],
  "fingerprint": "83cdb81f86b89f8f006b1acb7bcc0ddb",
  "class": "unknown"
 },
 {
  "source_key": "ct_west_hartford_town_pesticide_annual_totals_2020_2025",
  "st": "CT",
  "rows": 47,
  "mapped": 0,
  "label": "Town of West Hartford pesticide product totals, by year",
  "kind": "summary",
  "coarse": true,
  "place": "none; do not map",
  "date_key": null,
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Period": "period",
   "Product as recorded": "product_as_recorded",
   "Annual product amount as recorded": "product_amount_as_written",
   "Totals status": "totals_status"
  },
  "field_list": [
   "period",
   "product_amount_as_written",
   "product_as_recorded",
   "totals_status"
  ],
  "fingerprint": "1c03ea44aefa5bd2477efa747c560ffc",
  "class": "unknown"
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

 IF (SELECT count(*) FROM staging.state_page_payload WHERE state IN ('CO','CT','IL','NC','WI')) <> 5 THEN
   RAISE EXCEPTION 'A state page document for Colorado, Connecticut, Illinois, North Carolina or Wisconsin is missing.';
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

 IF (SELECT count(*) FROM staging.state_records WHERE source_key='nc_durham_county_ulv_summary_2025' AND raw_props->>'counts_toward_totals'='summary' AND raw_props->>'count_as_application'='no') <> 1
    OR EXISTS (SELECT 1 FROM staging.state_records WHERE source_key='nc_durham_county_mosquito_applications_2025' AND raw_props->>'record_kind'='pesticide summary') THEN
   RAISE EXCEPTION 'Durham ULV summary is not separated from individual applications.';
 END IF;
 IF (SELECT count(*) FROM staging.state_records WHERE source_key='ct_west_hartford_town_pesticide_annual_totals_2020_2025' AND raw_props->>'counts_toward_totals'='summary') <> 47 THEN
   RAISE EXCEPTION 'West Hartford rows are not all marked as summaries.';
 END IF;
 IF (SELECT count(*) FROM staging.state_records WHERE source_key='co_arapahoe_county_open_spaces_pesticide_applications_2025_2026' AND raw_props->>'source_row'='2' AND raw_props->>'amount_as_recorded'='120lbs' AND raw_props->>'amount_in_totals'='no' AND raw_props->>'acres_in_totals'='no') <> 1 THEN
   RAISE EXCEPTION 'Arapahoe 120 lb Snapshot value is not excluded from totals.';
 END IF;
END
$guard$;

INSERT INTO staging.state_page_sources
 (source_key,label,kind,class,coarse,place,date_key,filing_key,method_key,fields,published,reviewed_at)
SELECT w.source_key,w.label,w.kind,w.class,w.coarse,w.place,w.date_key,w.filing_key,w.method_key,w.fields,true,now()
FROM _registration_wanted w
JOIN staging.sources s ON s.source_key=w.source_key
ON CONFLICT (source_key) DO NOTHING;

SELECT staging.build_state_page('CO');
SELECT staging.build_state_page('CT');
SELECT staging.build_state_page('IL');
SELECT staging.build_state_page('NC');
SELECT staging.build_state_page('WI');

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

END
$verify$;

SELECT s.id AS staging_source_id, s.source_key, p.published, p.fields
FROM staging.sources s
JOIN staging.state_page_sources p USING (source_key)
JOIN _registration_wanted w USING (source_key)
ORDER BY s.source_key;

COMMIT;
