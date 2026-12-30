-- Huron County, Michigan: contractor application forms for county buildings and grounds, 2026.
-- 4 forms, one product each. 3 are mapped at an approximate point; page 2 is unmapped. Prepared for the December 30 daily batch. NOT RUN.
-- Run only at the scheduled batch, with write access. No database writes have been made.
-- Safe to run twice: the source and the rows are inserted only when missing.
-- The source id is assigned by staging.sources_id_seq. Look it up afterwards by source_key.
BEGIN;

INSERT INTO staging.sources (source_key, name, sha256, row_count, notes)
SELECT
  'mi_huron_county_buildings_grounds_contractor_applications_2026',
  'Huron County, MI contractor application records for county buildings and grounds, 2026',
  '251a15f0e1b5332efa8591b4a6955d8c8c0dde4d40913e6bca1136e477b73f40',
  4,
  'Four scanned contractor forms dated April 15, May 12, May 26 and July 30, 2026, read by eye. Three herbicide applications and one grub insecticide application. Amounts are the handwritten total applied, in pounds or gallons as written. Three forms give 250 E Huron Ave, the Huron County Building in Bad Axe, and are mapped at an approximate address point. The form on page 2 gives no location and is unmapped. Applicator names and certification numbers are not stored.'
WHERE NOT EXISTS (
  SELECT 1 FROM staging.sources WHERE source_key = 'mi_huron_county_buildings_grounds_contractor_applications_2026'
);

INSERT INTO staging.state_records (state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
SELECT v.state_abbr, v.source_key, v.record_id, v.year::int, v.county, v.operator, v.activity, v.chemical, v.helicopter::boolean, v.acres::numeric, v.lat::float8, v.lon::float8, v.raw_props::jsonb
FROM (VALUES
('MI','mi_huron_county_buildings_grounds_contractor_applications_2026','huron_mi_2026_p1',2026,'Huron','Huron County','County buildings and grounds contractor application','Barricade',false,NULL,43.802056,-82.997918,'{"source_page": 1, "application_date": "2026-04-15", "location_as_written": "250 E Huron Ave", "service_checked": "Applied Crabgrass Control and Fertilizer", "target_checked": "", "product": "Barricade", "active_ingredient": "Prodiamine", "epa_reg_no": "9198-163", "total_applied_as_recorded": "62", "unit_as_recorded": "lbs", "time_in": "7:19", "time_out": "9:42", "kind": "herbicide application", "location_status": "approximate", "location_basis": "Approximate point: 250 E Huron Ave is the Huron County Building in Bad Axe, Michigan, according to Huron County (https://www.co.huron.mi.us/departments). The form gives no town; the town is taken from the county release and the county address. Coordinates are the U.S. Census Bureau address-range geocode for 250 E Huron Ave, Bad Axe, MI 48413, not the exact treated area.", "confidence": "high", "note": "", "location": "Huron County Building, 250 E Huron Ave, Bad Axe, MI (approximate)"}'),
('MI','mi_huron_county_buildings_grounds_contractor_applications_2026','huron_mi_2026_p2',2026,'Huron','Huron County','County buildings and grounds contractor application','Escalade 2',false,NULL,NULL,NULL,'{"source_page": 2, "application_date": "2026-05-26", "location_as_written": "", "service_checked": "Applied Weed Control and Fertilizer", "target_checked": "Broadleaf Weeds", "product": "Escalade 2", "active_ingredient": "2-4D, Dicamba, Fluroxypyr", "epa_reg_no": "228-442", "total_applied_as_recorded": "10", "unit_as_recorded": "gal", "time_in": "9:42", "time_out": "10:10", "kind": "herbicide application", "location_status": "unmapped", "location_basis": "Unmapped: the form gives no verified location.", "confidence": "medium", "note": "Location Applied is blank on this form. The form does not say whether gallons are product or diluted mix.", "location": "unmapped; the form gives no location"}'),
('MI','mi_huron_county_buildings_grounds_contractor_applications_2026','huron_mi_2026_p3',2026,'Huron','Huron County','County buildings and grounds contractor application','4 Speed XT',false,NULL,43.802056,-82.997918,'{"source_page": 3, "application_date": "2026-05-12", "location_as_written": "250 E Huron Ave", "service_checked": "Applied Weed Control and Fertilizer", "target_checked": "Broadleaf Weeds", "product": "4 Speed XT", "active_ingredient": "2-4D, Fluroxypyr, Triclopyr, Dicamba", "epa_reg_no": "228-590", "total_applied_as_recorded": "6", "unit_as_recorded": "gal", "time_in": "8:01", "time_out": "8:38", "kind": "herbicide application", "location_status": "approximate", "location_basis": "Approximate point: 250 E Huron Ave is the Huron County Building in Bad Axe, Michigan, according to Huron County (https://www.co.huron.mi.us/departments). The form gives no town; the town is taken from the county release and the county address. Coordinates are the U.S. Census Bureau address-range geocode for 250 E Huron Ave, Bad Axe, MI 48413, not the exact treated area.", "confidence": "high", "note": "The form does not say whether gallons are product or diluted mix.", "location": "Huron County Building, 250 E Huron Ave, Bad Axe, MI (approximate)"}'),
('MI','mi_huron_county_buildings_grounds_contractor_applications_2026','huron_mi_2026_p4',2026,'Huron','Huron County','County buildings and grounds contractor application','Mineiro 2F',false,NULL,43.802056,-82.997918,'{"source_page": 4, "application_date": "2026-07-30", "location_as_written": "250 E Huron", "service_checked": "Applied Grub Control", "target_checked": "Grubs", "product": "Mineiro 2F", "active_ingredient": "Imidacloprid", "epa_reg_no": "91234-137", "total_applied_as_recorded": "6", "unit_as_recorded": "gal", "time_in": "8:06", "time_out": "8:30", "kind": "insecticide application", "location_status": "approximate", "location_basis": "Approximate point: 250 E Huron Ave is the Huron County Building in Bad Axe, Michigan, according to Huron County (https://www.co.huron.mi.us/departments). The form gives no town; the town is taken from the county release and the county address. Coordinates are the U.S. Census Bureau address-range geocode for 250 E Huron Ave, Bad Axe, MI 48413, not the exact treated area.", "confidence": "high", "note": "The form does not say whether gallons are product or diluted mix. Insecticide for grubs, not a herbicide.", "location": "Huron County Building, 250 E Huron Ave, Bad Axe, MI (approximate)"}')
) AS v(state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
WHERE NOT EXISTS (
  SELECT 1 FROM staging.state_records s WHERE s.source_key = v.source_key AND s.record_id = v.record_id
)
AND EXISTS (
  SELECT 1 FROM staging.sources src WHERE src.source_key = v.source_key
);
-- Expect 4 rows inserted on the first run and 0 on a rerun.

DO $$
DECLARE n int; m int;
BEGIN
  SELECT count(*), count(lat) INTO n, m
  FROM staging.state_records
  WHERE source_key = 'mi_huron_county_buildings_grounds_contractor_applications_2026';
  IF n <> 4 OR m <> 3 OR (SELECT count(lon) FROM staging.state_records WHERE source_key = 'mi_huron_county_buildings_grounds_contractor_applications_2026') <> 3 THEN
    RAISE EXCEPTION 'expected 4 Huron County rows with 3 mapped, found % rows and % mapped', n, m;
  END IF;
END $$;

SELECT id, source_key, row_count FROM staging.sources WHERE source_key = 'mi_huron_county_buildings_grounds_contractor_applications_2026';

COMMIT;
