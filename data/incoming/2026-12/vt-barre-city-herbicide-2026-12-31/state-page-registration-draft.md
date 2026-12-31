# Draft state page registration (Vermont) - not applied

Use ../records-releases-state-pages-2026-12-31/state_page_registration.sql (06_state_page_registration.sql in the run order). It registers these sources as published after their rows are loaded and checks their counts and fingerprints. The earlier draft SQL below is retained for reference only; do not run it, because it sets published to FALSE.

- vt_barre_city_pesticide_applications_2023_2026: 13 rows, 13 mapped, fingerprint 163d38bfb5544be69e27aa1ded003fa1.

source_key: vt_barre_city_pesticide_applications_2023_2026
st: VT
rows: 13 product rows from 6 visits
mapped: 13
label: City of Barre, VT pesticide applications, 2023-2026
kind: treated
class: unknown
coarse: true
place: 13 product rows from 6 visits. Approximate points at Hope Cemetery and City Hall Park in Barre, Vermont; not the treated extent.
filing_key: application_id (6 distinct)
fields: Date = date; Place = place; Product as recorded = product_as_recorded; Amount as recorded = product_amount; Unit = product_amount_unit; Mix as recorded = mix_as_recorded; Target = target_as_recorded; Totals status = totals_status

Public text: 13 product rows from 6 visits at Hope Cemetery and City Hall Park in Barre, Vermont, May 19, 2023 to June 6, 2026. Count 6 visits, not 13 applications. All 13 product rows are mapped approximately to the named public place. The oversized values and the areas recorded as 3999996 sqft are kept as recorded and excluded from every total.

```sql
-- Draft only. NOT RUN. NOT TEST-RUN.
-- Sets published to FALSE until review is complete.
BEGIN;
SET LOCAL lock_timeout = '10s';
DO $registration$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM staging.state_records WHERE source_key = 'vt_barre_city_pesticide_applications_2023_2026';
  IF n <> 13 THEN
    RAISE EXCEPTION 'registration expected 13 rows for vt_barre_city_pesticide_applications_2023_2026, found %', n;
  END IF;
  SELECT count(*) INTO n FROM staging.state_records
  WHERE source_key = 'vt_barre_city_pesticide_applications_2023_2026' AND lat IS NOT NULL AND lon IS NOT NULL;
  IF n <> 13 THEN
    RAISE EXCEPTION 'registration expected 13 mapped rows for vt_barre_city_pesticide_applications_2023_2026, found %', n;
  END IF;
END $registration$;
INSERT INTO staging.state_page_sources (source_key, label, kind, class, place, coarse, fields, date_key, filing_key, published)
SELECT 'vt_barre_city_pesticide_applications_2023_2026', 'City of Barre, VT pesticide applications, 2023-2026', 'treated', 'unknown', '13 product rows from 6 visits. Approximate points at Hope Cemetery and City Hall Park in Barre, Vermont; not the treated extent.', TRUE,
       '{"Date": "date", "Place": "place", "Product as recorded": "product_as_recorded", "Amount as recorded": "product_amount", "Unit": "product_amount_unit", "Mix as recorded": "mix_as_recorded", "Target": "target_as_recorded", "Totals status": "totals_status"}'::jsonb,
       'date', 'application_id', FALSE
WHERE NOT EXISTS (SELECT 1 FROM staging.state_page_sources WHERE source_key = 'vt_barre_city_pesticide_applications_2023_2026');
SELECT staging.build_state_page('VT');
COMMIT;
```
