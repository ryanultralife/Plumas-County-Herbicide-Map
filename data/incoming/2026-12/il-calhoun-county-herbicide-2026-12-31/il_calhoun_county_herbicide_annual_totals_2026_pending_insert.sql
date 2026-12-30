-- Calhoun County herbicide product quantities, by year
-- 4 rows, 0 mapped. Prepared for the December 31, 2026 batch. NOT RUN. NOT TEST-RUN.
-- Preparation only. Run only after approval, at the scheduled batch.
-- Staging only. Page registration is a separate draft.
BEGIN;
SET LOCAL lock_timeout = '10s';

DO $pre$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026';
  IF n <> 0 AND n <> 4 THEN
    RAISE EXCEPTION 'Existing row count for il_calhoun_county_herbicide_annual_totals_2026 is %, expected 0 or 4', n;
  END IF;
END
$pre$;

-- Exact row, mapping and id checks.
DO $exact$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026'
    AND (record_id IS NULL OR record_id NOT IN (
    'calhoun_2026_annual_01',
    'calhoun_2026_annual_02',
    'calhoun_2026_annual_03',
    'calhoun_2026_annual_04'
    ));
  IF n <> 0 THEN
    RAISE EXCEPTION 'Unexpected record ids for il_calhoun_county_herbicide_annual_totals_2026: %', n;
  END IF;
END $exact$;

INSERT INTO staging.sources (source_key, name, url, sha256, row_count, notes)
SELECT 'il_calhoun_county_herbicide_annual_totals_2026', 'Calhoun County herbicide product quantities, by year', NULL, 'd0a44751d744456064bd14f99cab83f3338fe7056b67dc87b49ccc09183a8cb5', 4, '4 approximate annual product quantities for Calhoun County, Illinois, in 2026: Crossroad 40 gal, Radar LV 15 Gal, Bullzeye 50 Gal and Tordon RTU 30 gal. These are yearly totals, not individual applications, and none are mapped.'
WHERE NOT EXISTS (SELECT 1 FROM staging.sources WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026');

INSERT INTO staging.state_records (state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
SELECT v.state_abbr, v.source_key, v.record_id, v.year::int, v.county, v.operator, v.activity, v.chemical,
       v.helicopter::boolean, v.acres::numeric, v.lat::float8, v.lon::float8, v.raw_props::jsonb
FROM (VALUES
('IL','il_calhoun_county_herbicide_annual_totals_2026','calhoun_2026_annual_01',2026,'Calhoun','Calhoun County staff','Annual approximate herbicide product quantity','Crossroad',NULL,NULL,NULL,NULL,'{"application_id": null, "source_file": "FOIA 274 Response.docx", "source_page": null, "source_row": "1", "date": null, "date_as_recorded": "2026", "period": "2026", "place_as_recorded": null, "place": "Calhoun County, Illinois", "location_precision": "county only; no treated location given", "location_status": "unmapped", "product_as_recorded": "Crossroad", "product_amount": "40", "product_amount_unit": "gal", "mix_as_recorded": null, "mix_amount": null, "mix_amount_unit": null, "application_rate_as_recorded": null, "active_ingredient_as_recorded": null, "active_ingredient_amount": null, "active_ingredient_amount_unit": null, "pounds": null, "completion_basis": "County response to FOIA 274 describes these as products used and approximate quantities for 2026.", "confidence": "approximate annual figure reported by county", "readability": "clear", "record_kind": "unmapped_annual_total", "totals_status": "include only in annual approximate reported product quantities for 2026; not an application or active-ingredient total", "flags": "Approximate, as stated by the county. Not converted to pounds.", "source_url": null, "count_as_application": "false", "record_type": "annual approximate product quantity", "source_sha256": "d0a44751d744456064bd14f99cab83f3338fe7056b67dc87b49ccc09183a8cb5", "product_amount_as_written": "Crossroad 40 gal", "counts_toward_totals": "summary", "grain": "agency_by_product_annual", "agency": "Calhoun County staff", "product": "Crossroad", "product_amount_numeric": "40", "product_gallons": "40", "quantity_basis": "approximate annual reported product quantity, not active ingredient", "counting_note": "One approximate yearly total for one product. Not an individual application. Do not map or assign to a dated treatment.", "mapped": "false", "period_start": "2026-01-01", "period_end": "2026-12-31"}'),
('IL','il_calhoun_county_herbicide_annual_totals_2026','calhoun_2026_annual_02',2026,'Calhoun','Calhoun County staff','Annual approximate herbicide product quantity','Radar LV',NULL,NULL,NULL,NULL,'{"application_id": null, "source_file": "FOIA 274 Response.docx", "source_page": null, "source_row": "2", "date": null, "date_as_recorded": "2026", "period": "2026", "place_as_recorded": null, "place": "Calhoun County, Illinois", "location_precision": "county only; no treated location given", "location_status": "unmapped", "product_as_recorded": "Radar LV", "product_amount": "15", "product_amount_unit": "Gal", "mix_as_recorded": null, "mix_amount": null, "mix_amount_unit": null, "application_rate_as_recorded": null, "active_ingredient_as_recorded": null, "active_ingredient_amount": null, "active_ingredient_amount_unit": null, "pounds": null, "completion_basis": "County response to FOIA 274 describes these as products used and approximate quantities for 2026.", "confidence": "approximate annual figure reported by county", "readability": "clear", "record_kind": "unmapped_annual_total", "totals_status": "include only in annual approximate reported product quantities for 2026; not an application or active-ingredient total", "flags": "Approximate, as stated by the county. Not converted to pounds.", "source_url": null, "count_as_application": "false", "record_type": "annual approximate product quantity", "source_sha256": "d0a44751d744456064bd14f99cab83f3338fe7056b67dc87b49ccc09183a8cb5", "product_amount_as_written": "Radar LV 15 Gal", "counts_toward_totals": "summary", "grain": "agency_by_product_annual", "agency": "Calhoun County staff", "product": "Radar LV", "product_amount_numeric": "15", "product_gallons": "15", "quantity_basis": "approximate annual reported product quantity, not active ingredient", "counting_note": "One approximate yearly total for one product. Not an individual application. Do not map or assign to a dated treatment.", "mapped": "false", "period_start": "2026-01-01", "period_end": "2026-12-31"}'),
('IL','il_calhoun_county_herbicide_annual_totals_2026','calhoun_2026_annual_03',2026,'Calhoun','Calhoun County staff','Annual approximate herbicide product quantity','Bullzeye',NULL,NULL,NULL,NULL,'{"application_id": null, "source_file": "FOIA 274 Response.docx", "source_page": null, "source_row": "3", "date": null, "date_as_recorded": "2026", "period": "2026", "place_as_recorded": null, "place": "Calhoun County, Illinois", "location_precision": "county only; no treated location given", "location_status": "unmapped", "product_as_recorded": "Bullzeye", "product_amount": "50", "product_amount_unit": "Gal", "mix_as_recorded": null, "mix_amount": null, "mix_amount_unit": null, "application_rate_as_recorded": null, "active_ingredient_as_recorded": null, "active_ingredient_amount": null, "active_ingredient_amount_unit": null, "pounds": null, "completion_basis": "County response to FOIA 274 describes these as products used and approximate quantities for 2026.", "confidence": "approximate annual figure reported by county", "readability": "clear", "record_kind": "unmapped_annual_total", "totals_status": "include only in annual approximate reported product quantities for 2026; not an application or active-ingredient total", "flags": "Approximate, as stated by the county. Not converted to pounds.", "source_url": null, "count_as_application": "false", "record_type": "annual approximate product quantity", "source_sha256": "d0a44751d744456064bd14f99cab83f3338fe7056b67dc87b49ccc09183a8cb5", "product_amount_as_written": "Bullzeye 50 Gal", "counts_toward_totals": "summary", "grain": "agency_by_product_annual", "agency": "Calhoun County staff", "product": "Bullzeye", "product_amount_numeric": "50", "product_gallons": "50", "quantity_basis": "approximate annual reported product quantity, not active ingredient", "counting_note": "One approximate yearly total for one product. Not an individual application. Do not map or assign to a dated treatment.", "mapped": "false", "period_start": "2026-01-01", "period_end": "2026-12-31"}'),
('IL','il_calhoun_county_herbicide_annual_totals_2026','calhoun_2026_annual_04',2026,'Calhoun','Calhoun County staff','Annual approximate herbicide product quantity','Tordon RTU',NULL,NULL,NULL,NULL,'{"application_id": null, "source_file": "FOIA 274 Response.docx", "source_page": null, "source_row": "4", "date": null, "date_as_recorded": "2026", "period": "2026", "place_as_recorded": null, "place": "Calhoun County, Illinois", "location_precision": "county only; no treated location given", "location_status": "unmapped", "product_as_recorded": "Tordon RTU", "product_amount": "30", "product_amount_unit": "gal", "mix_as_recorded": null, "mix_amount": null, "mix_amount_unit": null, "application_rate_as_recorded": null, "active_ingredient_as_recorded": null, "active_ingredient_amount": null, "active_ingredient_amount_unit": null, "pounds": null, "completion_basis": "County response to FOIA 274 describes these as products used and approximate quantities for 2026.", "confidence": "approximate annual figure reported by county", "readability": "clear", "record_kind": "unmapped_annual_total", "totals_status": "include only in annual approximate reported product quantities for 2026; not an application or active-ingredient total", "flags": "Approximate, as stated by the county. Not converted to pounds.", "source_url": null, "count_as_application": "false", "record_type": "annual approximate product quantity", "source_sha256": "d0a44751d744456064bd14f99cab83f3338fe7056b67dc87b49ccc09183a8cb5", "product_amount_as_written": "Tordon RTU 30 gal", "counts_toward_totals": "summary", "grain": "agency_by_product_annual", "agency": "Calhoun County staff", "product": "Tordon RTU", "product_amount_numeric": "30", "product_gallons": "30", "quantity_basis": "approximate annual reported product quantity, not active ingredient", "counting_note": "One approximate yearly total for one product. Not an individual application. Do not map or assign to a dated treatment.", "mapped": "false", "period_start": "2026-01-01", "period_end": "2026-12-31"}')
) AS v(state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
WHERE NOT EXISTS (
  SELECT 1 FROM staging.state_records s WHERE s.source_key = v.source_key AND s.record_id = v.record_id
);

DO $$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026';
  IF n <> 4 THEN
    RAISE EXCEPTION 'expected 4 rows for il_calhoun_county_herbicide_annual_totals_2026, found %', n;
  END IF;
END $$;

DO $post$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026' AND lat IS NOT NULL AND lon IS NOT NULL;
  IF n <> 0 THEN
    RAISE EXCEPTION 'expected 0 mapped rows for il_calhoun_county_herbicide_annual_totals_2026, found %', n;
  END IF;
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026' AND ((lat IS NULL) <> (lon IS NULL));
  IF n <> 0 THEN
    RAISE EXCEPTION 'il_calhoun_county_herbicide_annual_totals_2026 has % rows with only one coordinate', n;
  END IF;
  SELECT count(DISTINCT record_id) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026' AND record_id IN (
    'calhoun_2026_annual_01',
    'calhoun_2026_annual_02',
    'calhoun_2026_annual_03',
    'calhoun_2026_annual_04'
  );
  IF n <> 4 THEN
    RAISE EXCEPTION 'expected 4 distinct record ids for il_calhoun_county_herbicide_annual_totals_2026, found %', n;
  END IF;
  SELECT count(*) INTO n FROM staging.sources WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026' AND row_count = 4;
  IF n <> 1 THEN
    RAISE EXCEPTION 'source metadata count mismatch for il_calhoun_county_herbicide_annual_totals_2026';
  END IF;
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026'
    AND (lat IS NOT NULL OR lon IS NOT NULL OR acres IS NOT NULL
         OR raw_props->>'record_kind' IS DISTINCT FROM 'unmapped_annual_total'
         OR raw_props->>'counts_toward_totals' IS DISTINCT FROM 'summary'
         OR raw_props->>'count_as_application' IS DISTINCT FROM 'false'
         OR raw_props->>'application_id' IS NOT NULL
         OR raw_props->>'pounds' IS NOT NULL);
  IF n <> 0 THEN
    RAISE EXCEPTION 'il_calhoun_county_herbicide_annual_totals_2026 has % rows inconsistent with unmapped annual totals', n;
  END IF;

END $post$;

COMMIT;
