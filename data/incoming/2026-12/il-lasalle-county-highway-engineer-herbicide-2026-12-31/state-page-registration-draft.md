# Draft state page registration (Illinois) - not applied

Use ../records-releases-state-pages-2026-12-31/state_page_registration.sql (06_state_page_registration.sql in the run order). It registers these sources as published after their rows are loaded and checks their counts and fingerprints. The earlier draft SQL below is retained for reference only; do not run it, because it sets published to FALSE.

- il_lasalle_county_guardrail_herbicide_2020: 14 rows, 0 mapped, fingerprint 522c5dfbfe497685f1b763962fe227ce.

source_key: il_lasalle_county_guardrail_herbicide_2020
st: IL
rows: 14 rows representing 13 daily applications
mapped: 0
label: LaSalle County, IL guard rail herbicide spraying, 2020
kind: treated
class: unknown
coarse: true
place: 14 rows representing 13 daily applications on guard rails along numbered county highways in LaSalle County, Illinois. No points are drawn.
filing_key: application_id (13 distinct)
fields: Date = date; Locations as recorded = place_as_recorded; Mix as recorded = mix_as_recorded; Rate as recorded = application_rate_as_recorded; Length as recorded = length_as_recorded; Additional amount = additional_amount_as_recorded

Public text: 14 rows representing 13 daily applications of guard rail herbicide in LaSalle County, Illinois, from June 3 to June 24, 2020: 11 daily handwritten sheets and 3 additional dated groups from the county summary table. The two June 16 rows count as one daily application. Not mapped. The records give daily gallons or spray mix, lengths and rates; no individual product quantities are recorded except as rates. Independent second reading of the scan completed. Page 1 prints Esplanade EPA # as 452-1516; this may be a misprint for 432-1516. The printed number is retained as written. Page 4 (June 3) records 4 gal/ acres. Page 5 (June 4) records GALLONS 225 and names Ru / Hyvar on a separate line beside 7.16 / Acre. Page 6 (June 5) records Hyvar / RU mix, 275 gal. Page 7 (June 9) has an unclear CH 21 E21 length and a CH 21 subtotal of 1865.5; the readable CH 21 E2175 lengths, 475 and 715.5, sum to 1190.5. Subtotal for main daily entries with a clear amount and a written gallon unit: 1,575 gallons, of which 1,125 gallons are explicitly labeled as mix and 450 gallons are labeled only as gallons; page 9 (June 11, 225 with no unit), page 11 (June 16, unclear amount), and the two additional 50-gallon entries are excluded.

```sql
-- Draft only. NOT RUN. NOT TEST-RUN.
-- Second reading completed. Page 1 prints Esplanade EPA # as 452-1516; this may be a misprint for 432-1516. The printed number is retained as written. Main daily subtotal: 1,575 gallons, including 1,125 gallons labeled as mix.
-- Sets published to FALSE until review is complete.
BEGIN;
SET LOCAL lock_timeout = '10s';
DO $registration$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'il_lasalle_county_guardrail_herbicide_2020';
  IF n <> 14 THEN
    RAISE EXCEPTION 'registration expected 14 rows for il_lasalle_county_guardrail_herbicide_2020, found %', n;
  END IF;
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_lasalle_county_guardrail_herbicide_2020' AND lat IS NOT NULL AND lon IS NOT NULL;
  IF n <> 0 THEN
    RAISE EXCEPTION 'registration expected 0 mapped rows for il_lasalle_county_guardrail_herbicide_2020, found %', n;
  END IF;
END $registration$;
INSERT INTO staging.state_page_sources (source_key, label, kind, class, place, coarse, fields, date_key, filing_key, published)
SELECT 'il_lasalle_county_guardrail_herbicide_2020', 'LaSalle County, IL guard rail herbicide spraying, 2020', 'treated', 'unknown', '14 rows representing 13 daily applications on guard rails along numbered county highways in LaSalle County, Illinois. No points are drawn.', TRUE,
       '{"Date": "date", "Locations as recorded": "place_as_recorded", "Mix as recorded": "mix_as_recorded", "Rate as recorded": "application_rate_as_recorded", "Length as recorded": "length_as_recorded", "Additional amount": "additional_amount_as_recorded"}'::jsonb,
       'date', 'application_id', FALSE
WHERE NOT EXISTS (SELECT 1 FROM staging.state_page_sources WHERE source_key = 'il_lasalle_county_guardrail_herbicide_2020');
SELECT staging.build_state_page('IL');
COMMIT;
```
