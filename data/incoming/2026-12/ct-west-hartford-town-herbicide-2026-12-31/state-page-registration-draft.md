# Draft state page registration (Connecticut) - not applied

source_key: ct_west_hartford_town_pesticide_annual_totals_2020_2025
st: CT
rows: 47 yearly product totals
mapped: 0
label: Town of West Hartford pesticide product totals, by year
kind: summary
class: unknown
coarse: true
place: none; do not map
date_key: none
fields: Period = period; Product as recorded = product_as_recorded; Annual product amount as recorded = product_amount_as_written; Totals status = totals_status

Public text: 47 yearly product totals from six annual pesticide reports, 2020-2025, released by the Town of West Hartford Department of Public Works. These are yearly totals, not individual applications, and none are mapped. The number of applications is not reported. Amounts are products before diluting; product pounds are not active-ingredient pounds. One 2024 amount is retained as written and excluded from totals.

Register only as summary, never as treated. Keep all coordinates empty.

```sql
-- Draft only. NOT RUN. NOT TEST-RUN.
INSERT INTO staging.state_page_sources (source_key, label, kind, class, place, coarse, fields, date_key, published)
SELECT 'ct_west_hartford_town_pesticide_annual_totals_2020_2025', 'Town of West Hartford pesticide product totals, by year', 'summary', 'unknown', NULL, TRUE,
       '{"Period": "period", "Product as recorded": "product_as_recorded", "Annual product amount as recorded": "product_amount_as_written", "Totals status": "totals_status"}'::jsonb,
       NULL, TRUE
WHERE NOT EXISTS (SELECT 1 FROM staging.state_page_sources WHERE source_key = 'ct_west_hartford_town_pesticide_annual_totals_2020_2025');
```
