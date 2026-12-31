# Draft state page registrations (Illinois) - not applied

Use ../records-releases-state-pages-2026-12-31/state_page_registration.sql (06_state_page_registration.sql in the run order). It registers these sources as published after their rows are loaded and checks their counts and fingerprints. The earlier draft SQL below is retained for reference only; do not run it, because it sets published to FALSE.

- il_calhoun_county_herbicide_spot_treatments_2026: 46 rows, 0 mapped, fingerprint fba62c6c0498b5bbf004ff511d72dcd6.
- il_calhoun_county_herbicide_annual_totals_2026: 4 rows, 0 mapped, fingerprint e072516fd08f9c990b85a9cc734cae23.

## Dated treatments

source_key: il_calhoun_county_herbicide_spot_treatments_2026
st: IL
rows: 46
mapped: 0
label: Calhoun County, IL herbicide spot treatments, 2026
kind: treated
class: unknown
coarse: true
place: 46 dated spot treatments by county staff on numbered roads in Calhoun County, Illinois. No points are drawn.
fields: Date = date; Period = period; Road as recorded = place_as_recorded; Record type = record_type

Public text: 46 dated records of herbicide spot treatments by Calhoun County staff, May 20 to October 1, 2026, covering 35 dates. Count as 46 applications. 25 repeated spreadsheet rows are held and not loaded. None are mapped.

```sql
-- Draft only. NOT RUN. NOT TEST-RUN.
-- Sets published to FALSE until review is complete.
BEGIN;
SET LOCAL lock_timeout = '10s';
DO $registration$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'il_calhoun_county_herbicide_spot_treatments_2026';
  IF n <> 46 THEN
    RAISE EXCEPTION 'registration expected 46 rows for il_calhoun_county_herbicide_spot_treatments_2026, found %', n;
  END IF;
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_spot_treatments_2026' AND lat IS NOT NULL AND lon IS NOT NULL;
  IF n <> 0 THEN
    RAISE EXCEPTION 'registration expected 0 mapped rows for il_calhoun_county_herbicide_spot_treatments_2026, found %', n;
  END IF;
END $registration$;
INSERT INTO staging.state_page_sources (source_key, label, kind, class, place, coarse, fields, date_key, published)
SELECT 'il_calhoun_county_herbicide_spot_treatments_2026', 'Calhoun County, IL herbicide spot treatments, 2026', 'treated', 'unknown', '46 dated spot treatments by county staff on numbered roads in Calhoun County, Illinois. No points are drawn.', TRUE,
       '{"Date": "date", "Period": "period", "Road as recorded": "place_as_recorded", "Record type": "record_type"}'::jsonb,
       'date', FALSE
WHERE NOT EXISTS (SELECT 1 FROM staging.state_page_sources WHERE source_key = 'il_calhoun_county_herbicide_spot_treatments_2026');
SELECT staging.build_state_page('IL');
COMMIT;
```

## Annual product quantities

source_key: il_calhoun_county_herbicide_annual_totals_2026
st: IL
rows: 4 annual product quantities
mapped: 0
label: Calhoun County herbicide product quantities, by year
kind: summary
class: unknown
coarse: true
place: none; do not map
date_key: none
fields: Period = period; Product as recorded = product_as_recorded; Annual product amount as recorded = product_amount_as_written; Totals status = totals_status

Public text: 4 approximate annual product quantities for Calhoun County, Illinois, in 2026: Crossroad 40 gal, Radar LV 15 Gal, Bullzeye 50 Gal and Tordon RTU 30 gal. These are yearly totals, not individual applications, and none are mapped.

Register only as summary, never as treated. These 4 rows must never add to an application count.

```sql
-- Draft only. NOT RUN. NOT TEST-RUN.
-- Sets published to FALSE until review is complete.
BEGIN;
SET LOCAL lock_timeout = '10s';
DO $registration$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026';
  IF n <> 4 THEN
    RAISE EXCEPTION 'registration expected 4 rows for il_calhoun_county_herbicide_annual_totals_2026, found %', n;
  END IF;
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026' AND lat IS NOT NULL AND lon IS NOT NULL;
  IF n <> 0 THEN
    RAISE EXCEPTION 'registration expected 0 mapped rows for il_calhoun_county_herbicide_annual_totals_2026, found %', n;
  END IF;
END $registration$;
INSERT INTO staging.state_page_sources (source_key, label, kind, class, place, coarse, fields, date_key, published)
SELECT 'il_calhoun_county_herbicide_annual_totals_2026', 'Calhoun County herbicide product quantities, by year', 'summary', 'unknown', NULL, TRUE,
       '{"Period": "period", "Product as recorded": "product_as_recorded", "Annual product amount as recorded": "product_amount_as_written", "Totals status": "totals_status"}'::jsonb,
       NULL, FALSE
WHERE NOT EXISTS (SELECT 1 FROM staging.state_page_sources WHERE source_key = 'il_calhoun_county_herbicide_annual_totals_2026');
SELECT staging.build_state_page('IL');
COMMIT;
```
