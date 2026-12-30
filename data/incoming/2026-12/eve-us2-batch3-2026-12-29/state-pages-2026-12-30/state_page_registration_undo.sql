-- Undo pending/state_page_registration.sql before removing the five sources.
-- None of these five sources was registered for the interactive pages beforehand.
-- Rebuilds from current data, preserving the Cass and Mississippi corrections.
-- Exact previous documents: backup/state_page_payloads_before_registration.json.gz
BEGIN;
SET LOCAL lock_timeout = '10s';
SET LOCAL statement_timeout = '180s';

CREATE TEMP TABLE _registration_undo ON COMMIT DROP AS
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
  "label": "Clinton County, Illinois highway spraying log (138 clear, 74 partly clear; no amounts recorded)",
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
  "fingerprint": "b059ec6a7e4677af3140ed898d8d52cc"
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
  "fingerprint": "f5c0d9d8a3f9ccca170b045bde051d3e"
 }
]$config$::jsonb) AS x(
 source_key text, st text, rows int, mapped int, label text, kind text, class text,
 coarse boolean, place text, date_key text, filing_key text, method_key text,
 fields jsonb, field_list jsonb, fingerprint text);

DO $undo$
BEGIN
 IF NOT pg_try_advisory_xact_lock(hashtext('state_page_refresh')) THEN
   RAISE EXCEPTION 'A state page refresh is running; try again after it finishes.';
 END IF;
 LOCK TABLE staging.state_page_sources IN SHARE ROW EXCLUSIVE MODE;
 IF EXISTS (
   SELECT 1 FROM staging.state_page_sources p JOIN _registration_undo w USING(source_key)
   WHERE p.fields IS DISTINCT FROM w.fields OR p.label IS DISTINCT FROM w.label
 ) THEN
   RAISE EXCEPTION 'A registration changed after this file was prepared. Nothing was undone.';
 END IF;
END
$undo$;

DELETE FROM staging.state_page_sources p
USING _registration_undo w
WHERE p.source_key=w.source_key;

UPDATE staging.state_records
SET raw_props=raw_props - 'product_names_public'
WHERE source_key='mi_newaygo_crc_brush_control_daily_records_2020_2026'
  AND raw_props ? 'product_names_public';

SELECT staging.build_state_page('PA');
SELECT staging.build_state_page('NM');
SELECT staging.build_state_page('IL');
SELECT staging.build_state_page('MI');
SELECT staging.build_state_page('ND');
SELECT staging.build_state_page('MN');

COMMIT;
