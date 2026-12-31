-- Register the December 30, 2026 records releases for the interactive state pages.
-- Run only after loading all releases listed in this file, including Lancaster and Albuquerque (steps 07 through 11) and Calhoun, Barre and LaSalle (steps 12 through 15).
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
 },
 {
  "source_key": "pa_lancaster_county_park_facility_spray_records_2025",
  "st": "PA",
  "rows": 11,
  "mapped": 3,
  "label": "Lancaster County park and facility herbicide applications, 2025 (4 clear, 7 partly clear)",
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
  "fingerprint": "04491d8ed2743955057facf2a65c49d0"
 },
 {
  "source_key": "pa_lancaster_county_park_facility_spray_records_2024",
  "st": "PA",
  "rows": 30,
  "mapped": 14,
  "label": "Lancaster County park and facility herbicide applications, 2024 (20 clear, 10 partly clear)",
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
  "fingerprint": "f487daca2d658db8ad2002796acacbf3"
 },
 {
  "source_key": "pa_lancaster_county_park_facility_spray_records_2023",
  "st": "PA",
  "rows": 34,
  "mapped": 15,
  "label": "Lancaster County park and facility herbicide applications, 2023 (21 clear, 13 partly clear)",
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
  "fingerprint": "a5b8cee29e0b1e83099e62a5169f1ac3"
 },
 {
  "source_key": "nm_albuquerque_park_management_pesticide_applications_2025",
  "st": "NM",
  "rows": 104,
  "mapped": 82,
  "label": "Albuquerque park pesticide applications, 2025 (32 clear, 72 partly clear)",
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
  "fingerprint": "302a85182c54a68c40177ff008ab656f"
 },
 {
  "source_key": "nm_albuquerque_park_management_pesticide_applications_2024",
  "st": "NM",
  "rows": 139,
  "mapped": 99,
  "label": "Albuquerque park pesticide applications, 2024 (78 clear, 61 partly clear)",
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
  "fingerprint": "5fbfd2bd1493fa62f48f44051d0418d3"
 },
 {
  "source_key": "il_calhoun_county_herbicide_spot_treatments_2026",
  "st": "IL",
  "rows": 46,
  "mapped": 0,
  "label": "Calhoun County, IL herbicide spot treatments, 2026",
  "kind": "treated",
  "coarse": true,
  "place": "46 dated spot treatments by county staff on numbered roads in Calhoun County, Illinois. No points are drawn.",
  "date_key": "date",
  "filing_key": null,
  "method_key": null,
  "fields": {
   "Date": "date",
   "Period": "period",
   "Road as recorded": "place_as_recorded",
   "Record type": "record_type"
  },
  "field_list": [
   "date",
   "period",
   "place_as_recorded",
   "record_type"
  ],
  "fingerprint": "fba62c6c0498b5bbf004ff511d72dcd6",
  "class": "unknown"
 },
 {
  "source_key": "il_calhoun_county_herbicide_annual_totals_2026",
  "st": "IL",
  "rows": 4,
  "mapped": 0,
  "label": "Calhoun County herbicide product quantities, by year",
  "kind": "summary",
  "coarse": true,
  "place": null,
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
  "fingerprint": "e072516fd08f9c990b85a9cc734cae23",
  "class": "unknown"
 },
 {
  "source_key": "vt_barre_city_pesticide_applications_2023_2026",
  "st": "VT",
  "rows": 13,
  "mapped": 13,
  "label": "City of Barre, VT pesticide applications, 2023-2026",
  "kind": "treated",
  "coarse": true,
  "place": "13 product rows from 6 visits. Approximate points at Hope Cemetery and City Hall Park in Barre, Vermont; not the treated extent.",
  "date_key": "date",
  "filing_key": "application_id",
  "method_key": null,
  "fields": {
   "Date": "date",
   "Place": "place",
   "Product as recorded": "product_as_recorded",
   "Amount as recorded": "product_amount",
   "Unit": "product_amount_unit",
   "Mix as recorded": "mix_as_recorded",
   "Target": "target_as_recorded",
   "Totals status": "totals_status"
  },
  "field_list": [
   "date",
   "mix_as_recorded",
   "place",
   "product_amount",
   "product_amount_unit",
   "product_as_recorded",
   "target_as_recorded",
   "totals_status"
  ],
  "fingerprint": "163d38bfb5544be69e27aa1ded003fa1",
  "class": "unknown"
 },
 {
  "source_key": "il_lasalle_county_guardrail_herbicide_2020",
  "st": "IL",
  "rows": 14,
  "mapped": 0,
  "label": "LaSalle County, IL guard rail herbicide spraying, 2020",
  "kind": "treated",
  "coarse": true,
  "place": "14 rows representing 13 daily applications on guard rails along numbered county highways in LaSalle County, Illinois. No points are drawn.",
  "date_key": "date",
  "filing_key": "application_id",
  "method_key": null,
  "fields": {
   "Date": "date",
   "Locations as recorded": "place_as_recorded",
   "Mix as recorded": "mix_as_recorded",
   "Rate as recorded": "application_rate_as_recorded",
   "Length as recorded": "length_as_recorded",
   "Additional amount": "additional_amount_as_recorded"
  },
  "field_list": [
   "additional_amount_as_recorded",
   "application_rate_as_recorded",
   "date",
   "length_as_recorded",
   "mix_as_recorded",
   "place_as_recorded"
  ],
  "fingerprint": "522c5dfbfe497685f1b763962fe227ce",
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

 IF (SELECT count(*) FROM staging.state_page_payload WHERE state IN ('CO','CT','IL','NC','WI','NM','PA','VT')) <> 8 THEN
   RAISE EXCEPTION 'A state page document for Colorado, Connecticut, Illinois, North Carolina, Wisconsin, New Mexico, Pennsylvania or Vermont is missing.';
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
 IF EXISTS (
   SELECT 1 FROM staging.state_records
   WHERE source_key IN ('nm_albuquerque_park_management_pesticide_applications_2024','nm_albuquerque_park_management_pesticide_applications_2025')
     AND record_id IN ('abq2025_m05_007','abq2025_m04_007','abq2025_m04_048','abq2024_m09_005','abq2024_m08_002','abq2024_m08_008','abq2024_m07_002','abq2024_m06_002','abq2024_m03_020','abq2024_m02_002','abq2025_m04_026','abq2025_m04_029','abq2025_m04_033')
 ) THEN
   RAISE EXCEPTION 'An Albuquerque form held out of the load is present.';
 END IF;

 IF (SELECT count(*) FROM staging.state_records WHERE source_key='il_calhoun_county_herbicide_annual_totals_2026' AND raw_props->>'counts_toward_totals'='summary' AND raw_props->>'count_as_application'='false') <> 4 THEN
   RAISE EXCEPTION 'Calhoun annual totals are not all marked as summaries.';
 END IF;
 IF (SELECT count(DISTINCT raw_props->>'application_id') FROM staging.state_records WHERE source_key='vt_barre_city_pesticide_applications_2023_2026') <> 6 THEN
   RAISE EXCEPTION 'Barre rows do not represent 6 visits.';
 END IF;
 IF (SELECT count(DISTINCT raw_props->>'application_id') FROM staging.state_records WHERE source_key='il_lasalle_county_guardrail_herbicide_2020') <> 13 THEN
   RAISE EXCEPTION 'LaSalle rows do not represent 13 daily applications.';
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
SELECT staging.build_state_page('NM');
SELECT staging.build_state_page('PA');
SELECT staging.build_state_page('VT');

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

 -- Expected state totals after the December 30, 2026 load and these releases.
 FOR w IN SELECT * FROM (VALUES ('NM',3839,3716),('PA',10020,9851)) AS totals(st,rows,mapped) LOOP
   IF NOT EXISTS (
     SELECT 1 FROM (
       SELECT p.state,
              coalesce(sum((s->>'rows')::bigint),0) AS rows,
              coalesce(sum((s->>'mapped')::bigint),0) AS mapped,
              max(p.records) AS records
       FROM staging.state_page_payload p
       LEFT JOIN LATERAL jsonb_array_elements(p.payload::jsonb->'sources') s ON true
       WHERE p.state=w.st
       GROUP BY p.state
     ) a
     WHERE a.rows=w.rows AND a.mapped=w.mapped AND a.records=w.mapped
   ) THEN
     RAISE EXCEPTION 'State % page does not show the expected % rows and % mapped.',w.st,w.rows,w.mapped;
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
