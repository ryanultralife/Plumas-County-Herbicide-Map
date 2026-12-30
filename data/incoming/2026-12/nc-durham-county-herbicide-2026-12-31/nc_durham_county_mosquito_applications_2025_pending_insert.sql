-- Durham County, NC mosquito control applications, 2025
-- 4 barrier treatments and 1 separate ULV summary. Prepared for the December 31, 2026 batch. NOT RUN. NOT TEST-RUN.
-- Preparation only. Run only after approval, at the scheduled batch.
-- The source and rows are inserted only when missing. Page registration is a separate draft.
BEGIN;
SET LOCAL lock_timeout = '10s';

DO $pre$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'nc_durham_county_mosquito_applications_2025';
  IF n <> 0 AND n <> 4 THEN
    RAISE EXCEPTION 'Existing row count for nc_durham_county_mosquito_applications_2025 is %, expected 0 or 4', n;
  END IF;
END
$pre$;

DO $summary_pre$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'nc_durham_county_ulv_summary_2025';
  IF n <> 0 AND n <> 1 THEN
    RAISE EXCEPTION 'Existing row count for nc_durham_county_ulv_summary_2025 is %, expected 0 or 1', n;
  END IF;
END
$summary_pre$;

INSERT INTO staging.sources (source_key, name, url, sha256, row_count, notes)
SELECT 'nc_durham_county_ulv_summary_2025', 'Durham County, NC ULV mosquito spraying summary, fall 2025', 'https://durhamcountync.nextrequest.com/requests/26-708', NULL, 1,
'Summary record of ULV spraying in the Trinity Park area in fall 2025. The number of applications is unknown. Not an individual application.'
WHERE NOT EXISTS (SELECT 1 FROM staging.sources WHERE source_key = 'nc_durham_county_ulv_summary_2025');

INSERT INTO staging.sources (source_key, name, url, sha256, row_count, notes)
SELECT 'nc_durham_county_mosquito_applications_2025', 'Durham County, NC mosquito control applications, 2025', 'https://durhamcountync.nextrequest.com/requests/26-708', '3ebffe9c6b165652be273c532e6a9f578e548c7f39045527e612017604528797', 4, '4 completed mosquito and tick barrier treatments along the S Ellerbee Creek Trail on August 26, September 16, October 9 and October 21, 2025, plus 1 summary record of ULV spraying with RemoaTri in the Trinity Park area in fall 2025. The 4 barrier records share 1 approximate point on the trail, not exact spray locations. The ULV summary is not mapped, and the number of ULV applications is unknown. No amounts or acres were reported.'
WHERE NOT EXISTS (SELECT 1 FROM staging.sources WHERE source_key = 'nc_durham_county_mosquito_applications_2025');

INSERT INTO staging.state_records (state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
SELECT v.state_abbr, v.source_key, v.record_id, v.year::int, v.county, v.operator, v.activity, v.chemical, v.helicopter::boolean, v.acres::numeric, v.lat::float8, v.lon::float8, v.raw_props::jsonb
FROM (VALUES
('NC','nc_durham_county_mosquito_applications_2025','durham_barrier_20250826',2025,'Durham','Mosquito Squad of Burlington, Chapel Hill, and Durham','Traditional Mosquito & Tick Treatment','EBI; Adjourn SC',NULL,NULL,36.0144783,-78.9011689,'{"application_id": "durham_barrier_20250826", "source_file": "4-treatments_Mosquito Squad_serviceminder_Octobers_All 4 months.pdf", "source_page": "2", "source_row": "1", "date": "2025-08-26", "date_as_recorded": "Tuesday, August 26", "period": "2025", "place_as_recorded": "South Ellerbe Trail", "place": "S Ellerbee Creek Trail, Durham", "location_precision": "approximate trail-level point; public trail marker supplied by the county, not the treated extent or an exact spray point", "location_status": "approximate", "product_as_recorded": "EBI; Adjourn SC", "product_amount": null, "product_amount_unit": null, "mix_as_recorded": "EBI mixed with Adjourn SC (county cover email; no ratio or amount given)", "mix_amount": null, "mix_amount_unit": null, "application_rate_as_recorded": null, "active_ingredient_as_recorded": null, "active_ingredient_amount": null, "active_ingredient_amount_unit": null, "pounds": null, "completion_basis": "Appointment schedule status: Completed. County cover email confirms 4 barrier applications along the S Ellerbee Creek Trail.", "confidence": "completed treatment confirmed by contractor record and county; product names from county cover email, which did not assign products to individual dates", "readability": "clear", "record_kind": "pesticide", "totals_status": "count as one completed barrier treatment; no quantities available", "flags": "Year 2025 taken from payments and payment schedule for the same dates; weekdays match 2025. Appointment schedule warns that dates are estimated and depend on final schedule and weather, but marks this appointment Completed. Product list supplied for the barrier treatments as a group.", "source_url": "https://durhamcountync.nextrequest.com/documents/76831775"}'),
('NC','nc_durham_county_mosquito_applications_2025','durham_barrier_20250916',2025,'Durham','Mosquito Squad of Burlington, Chapel Hill, and Durham','Traditional Mosquito & Tick Treatment','EBI; Adjourn SC',NULL,NULL,36.0144783,-78.9011689,'{"application_id": "durham_barrier_20250916", "source_file": "4-treatments_Mosquito Squad_serviceminder_Octobers_All 4 months.pdf", "source_page": "3", "source_row": "2", "date": "2025-09-16", "date_as_recorded": "Tuesday, September 16", "period": "2025", "place_as_recorded": "South Ellerbe Trail", "place": "S Ellerbee Creek Trail, Durham", "location_precision": "approximate trail-level point; public trail marker supplied by the county, not the treated extent or an exact spray point", "location_status": "approximate", "product_as_recorded": "EBI; Adjourn SC", "product_amount": null, "product_amount_unit": null, "mix_as_recorded": "EBI mixed with Adjourn SC (county cover email; no ratio or amount given)", "mix_amount": null, "mix_amount_unit": null, "application_rate_as_recorded": null, "active_ingredient_as_recorded": null, "active_ingredient_amount": null, "active_ingredient_amount_unit": null, "pounds": null, "completion_basis": "Appointment schedule status: Completed. County cover email confirms 4 barrier applications along the S Ellerbee Creek Trail.", "confidence": "completed treatment confirmed by contractor record and county; product names from county cover email, which did not assign products to individual dates", "readability": "clear", "record_kind": "pesticide", "totals_status": "count as one completed barrier treatment; no quantities available", "flags": "Year 2025 taken from payments and payment schedule for the same dates; weekdays match 2025. Appointment schedule warns that dates are estimated and depend on final schedule and weather, but marks this appointment Completed. Product list supplied for the barrier treatments as a group.", "source_url": "https://durhamcountync.nextrequest.com/documents/76831775"}'),
('NC','nc_durham_county_mosquito_applications_2025','durham_barrier_20251009',2025,'Durham','Mosquito Squad of Burlington, Chapel Hill, and Durham','Traditional Mosquito & Tick Treatment','EBI; Adjourn SC',NULL,NULL,36.0144783,-78.9011689,'{"application_id": "durham_barrier_20251009", "source_file": "4-treatments_Mosquito Squad_serviceminder_Octobers_All 4 months.pdf", "source_page": "3", "source_row": "3", "date": "2025-10-09", "date_as_recorded": "Thursday, October 9", "period": "2025", "place_as_recorded": "South Ellerbe Trail", "place": "S Ellerbee Creek Trail, Durham", "location_precision": "approximate trail-level point; public trail marker supplied by the county, not the treated extent or an exact spray point", "location_status": "approximate", "product_as_recorded": "EBI; Adjourn SC", "product_amount": null, "product_amount_unit": null, "mix_as_recorded": "EBI mixed with Adjourn SC (county cover email; no ratio or amount given)", "mix_amount": null, "mix_amount_unit": null, "application_rate_as_recorded": null, "active_ingredient_as_recorded": null, "active_ingredient_amount": null, "active_ingredient_amount_unit": null, "pounds": null, "completion_basis": "Appointment schedule status: Completed. County cover email confirms 4 barrier applications along the S Ellerbee Creek Trail.", "confidence": "completed treatment confirmed by contractor record and county; product names from county cover email, which did not assign products to individual dates", "readability": "clear", "record_kind": "pesticide", "totals_status": "count as one completed barrier treatment; no quantities available", "flags": "Year 2025 taken from payments and payment schedule for the same dates; weekdays match 2025. Appointment schedule warns that dates are estimated and depend on final schedule and weather, but marks this appointment Completed. Product list supplied for the barrier treatments as a group.", "source_url": "https://durhamcountync.nextrequest.com/documents/76831775"}'),
('NC','nc_durham_county_mosquito_applications_2025','durham_barrier_20251021',2025,'Durham','Mosquito Squad of Burlington, Chapel Hill, and Durham','Traditional Mosquito & Tick Treatment','EBI; Adjourn SC',NULL,NULL,36.0144783,-78.9011689,'{"application_id": "durham_barrier_20251021", "source_file": "4-treatments_Mosquito Squad_serviceminder_Octobers_All 4 months.pdf", "source_page": "3", "source_row": "4", "date": "2025-10-21", "date_as_recorded": "Tuesday, October 21", "period": "2025", "place_as_recorded": "South Ellerbe Trail", "place": "S Ellerbee Creek Trail, Durham", "location_precision": "approximate trail-level point; public trail marker supplied by the county, not the treated extent or an exact spray point", "location_status": "approximate", "product_as_recorded": "EBI; Adjourn SC", "product_amount": null, "product_amount_unit": null, "mix_as_recorded": "EBI mixed with Adjourn SC (county cover email; no ratio or amount given)", "mix_amount": null, "mix_amount_unit": null, "application_rate_as_recorded": null, "active_ingredient_as_recorded": null, "active_ingredient_amount": null, "active_ingredient_amount_unit": null, "pounds": null, "completion_basis": "Appointment schedule status: Completed. County cover email confirms 4 barrier applications along the S Ellerbee Creek Trail.", "confidence": "completed treatment confirmed by contractor record and county; product names from county cover email, which did not assign products to individual dates", "readability": "clear", "record_kind": "pesticide", "totals_status": "count as one completed barrier treatment; no quantities available", "flags": "Year 2025 taken from payments and payment schedule for the same dates; weekdays match 2025. Appointment schedule warns that dates are estimated and depend on final schedule and weather, but marks this appointment Completed. Product list supplied for the barrier treatments as a group.", "source_url": "https://durhamcountync.nextrequest.com/documents/76831775"}'),
('NC','nc_durham_county_ulv_summary_2025','durham_ulv_2025_fall_summary',2025,'Durham',NULL,'ULV mosquito spraying','RemoaTri',FALSE,NULL,NULL,NULL,'{"application_id":"durham_ulv_2025_fall_summary","source_file":"Durham County cover email, December 30, 2026 (public records request 26-708)","source_page":null,"source_row":null,"date":null,"date_as_recorded":"last fall","period":"fall 2025","place_as_recorded":"Trinity Park area of Durham","place":"Trinity Park area, Durham","location_precision":"neighborhood area name only; no coordinates","location_status":"unmapped","product_as_recorded":"RemoaTri","product_amount":null,"product_amount_unit":null,"mix_as_recorded":null,"mix_amount":null,"mix_amount_unit":null,"application_rate_as_recorded":null,"active_ingredient_as_recorded":null,"active_ingredient_amount":null,"active_ingredient_amount_unit":null,"pounds":null,"completion_basis":"County cover email states that ULV spraying took place in the Trinity Park area of Durham last fall and that RemoaTri was used.","confidence":"completed spraying confirmed by county; exact dates and number of applications not given","readability":"clear","record_kind":"pesticide summary","totals_status":"one summary record; do not count as a single application and do not infer two applications","flags":"Summary of ULV spraying with unknown number of applications. Operator, exact date, quantities and acres left blank. Contracted dates, mileage and number of applications were not copied into this record.","source_url":"https://durhamcountync.nextrequest.com/requests/26-708","counts_toward_totals":"summary","count_as_application":"no"}')
) AS v(state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
WHERE NOT EXISTS (
  SELECT 1 FROM staging.state_records s WHERE s.source_key = v.source_key AND s.record_id = v.record_id
);

DO $$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'nc_durham_county_mosquito_applications_2025';
  IF n <> 4 THEN
    RAISE EXCEPTION 'expected 4 rows for nc_durham_county_mosquito_applications_2025, found %', n;
  END IF;
END $$;

DO $summary_post$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'nc_durham_county_ulv_summary_2025';
  IF n <> 1 THEN
    RAISE EXCEPTION 'expected 1 row for nc_durham_county_ulv_summary_2025, found %', n;
  END IF;
END
$summary_post$;

COMMIT;
