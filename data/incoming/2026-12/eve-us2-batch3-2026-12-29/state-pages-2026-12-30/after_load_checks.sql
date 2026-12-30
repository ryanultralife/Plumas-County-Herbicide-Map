-- Read-only after-load checks for December 30, 2026. Run after pending/state_page_registration.sql.
-- Every check below is expected to return passed = true.

-- Interactive page documents: all rows and mapped rows, by state.
WITH expected(state, expected_rows, expected_mapped) AS (
 VALUES ('PA',9945,9819),('NM',3609,3548),('IL',21394,19971),('MI',59435,58875),
        ('ND',60597,52175),('MN',4179,2807),('MS',13008,13008)
), actual AS (
 SELECT p.state,p.records,
        coalesce(sum((s->>'rows')::bigint),0) AS rows,
        coalesce(sum((s->>'mapped')::bigint),0) AS mapped
 FROM staging.state_page_payload p
 LEFT JOIN LATERAL jsonb_array_elements(p.payload::jsonb->'sources') s ON true
 GROUP BY p.state,p.records
)
SELECT e.state,e.expected_rows,a.rows,e.expected_mapped,a.mapped,a.records AS payload_records,
       coalesce(a.rows=e.expected_rows AND a.mapped=e.expected_mapped AND a.records=e.expected_mapped,false) AS passed
FROM expected e LEFT JOIN actual a USING(state)
ORDER BY e.state;

-- Each newly registered source, including sources with no mapped rows.
WITH expected(state,source_key,expected_rows,expected_mapped) AS (
 VALUES
 ('PA','pa_lancaster_county_park_facility_spray_records_2026',28,10),
 ('NM','nm_albuquerque_park_management_pesticide_applications_2026',532,471),
 ('IL','il_clinton_county_highway_spraying_log',212,0),
 ('MI','mi_huron_county_buildings_grounds_contractor_applications_2026',4,3),
 ('MI','mi_newaygo_crc_brush_control_daily_records_2020_2026',35,0),
 ('ND','nd_cass_county_vector_inspections_applications',19005,10774),
 ('MN','nd_cass_county_vector_inspections_applications',1774,1774)
)
SELECT e.state,src.id AS staging_source_id,e.source_key,p.published,
       (a.s->>'rows')::bigint AS rows,(a.s->>'mapped')::bigint AS mapped,
       e.expected_rows,e.expected_mapped,
       coalesce(p.published AND (a.s->>'rows')::bigint=e.expected_rows
                AND (a.s->>'mapped')::bigint=e.expected_mapped,false) AS passed
FROM expected e
LEFT JOIN staging.sources src ON src.source_key=e.source_key
LEFT JOIN staging.state_page_sources p ON p.source_key=e.source_key
LEFT JOIN LATERAL (
 SELECT s FROM staging.state_page_payload d, jsonb_array_elements(d.payload::jsonb->'sources') s
 WHERE d.state=e.state AND s->>'key'=e.source_key
) a ON true
ORDER BY e.state,e.source_key;

-- Public field allowlists. Compare these exact values with RUN_ORDER.md.
SELECT source_key,label,kind,coarse,date_key,fields,
       ARRAY(SELECT jsonb_object_keys(fields) ORDER BY 1) AS display_labels
FROM staging.state_page_sources
WHERE source_key IN (
 'pa_lancaster_county_park_facility_spray_records_2026',
 'nm_albuquerque_park_management_pesticide_applications_2026',
 'il_clinton_county_highway_spraying_log',
 'mi_huron_county_buildings_grounds_contractor_applications_2026',
 'mi_newaygo_crc_brush_control_daily_records_2020_2026')
ORDER BY source_key;

-- Amounts: expected 0 rows with acres, and 0 Clinton rows with an amount.
SELECT r.source_key,count(*) AS rows,count(r.acres) AS rows_with_acres,
       count(*) FILTER (WHERE r.source_key='il_clinton_county_highway_spraying_log'
                         AND nullif(r.raw_props->>'amount_as_recorded','') IS NOT NULL) AS clinton_amounts,
       (count(r.acres)=0 AND count(*) FILTER (
          WHERE r.source_key='il_clinton_county_highway_spraying_log'
            AND nullif(r.raw_props->>'amount_as_recorded','') IS NOT NULL)=0) AS passed
FROM staging.state_records r
WHERE r.source_key IN (
 'pa_lancaster_county_park_facility_spray_records_2026',
 'nm_albuquerque_park_management_pesticide_applications_2026',
 'il_clinton_county_highway_spraying_log',
 'mi_huron_county_buildings_grounds_contractor_applications_2026',
 'mi_newaygo_crc_brush_control_daily_records_2020_2026')
GROUP BY r.source_key ORDER BY r.source_key;

-- Legibility shown in the page documents and on individual records.
SELECT
 (SELECT count(*) FROM staging.state_page_rows WHERE st='IL'
   AND source_key='il_clinton_county_highway_spraying_log'
   AND staging.state_page_extra(raw_props,fields)->>'Legibility'='partly clear') AS clinton_partly_clear,
 (SELECT count(*) FROM staging.state_page_rows WHERE st='NM'
   AND source_key='nm_albuquerque_park_management_pesticide_applications_2026'
   AND staging.state_page_extra(raw_props,fields)->>'Legibility' IN ('clear','partly clear')) AS albuquerque_legibility,
 (SELECT count(*) FROM staging.state_page_rows WHERE st='PA'
   AND source_key='pa_lancaster_county_park_facility_spray_records_2026'
   AND staging.state_page_extra(raw_props,fields)->>'Legibility (handwriting transcription confidence)' IN ('high','medium')) AS lancaster_legibility,
 EXISTS (SELECT 1 FROM staging.state_page_payload p,jsonb_array_elements(p.payload::jsonb->'sources') s
   WHERE p.state='IL' AND s->>'key'='il_clinton_county_highway_spraying_log'
     AND s->>'label' LIKE '%71 partly clear%') AS clinton_label_visible;

-- Mississippi: no 749.09 acres in stored records, the public view, or page documents.
WITH src AS (
 SELECT * FROM staging.state_records
 WHERE source_key='ms_mfc_cogongrass_treatments_2020_2026'
), msdoc AS MATERIALIZED (
 SELECT payload::jsonb->'sources' AS sources,
        payload::jsonb->'r'->'s' AS s,
        payload::jsonb->'r'->'y' AS y,
        payload::jsonb->'r'->'ac' AS ac
 FROM staging.state_page_payload WHERE state='MS'
), msindex AS MATERIALIZED (
 SELECT (x.n-1)::int AS i
 FROM msdoc d, jsonb_array_elements(d.sources) WITH ORDINALITY x(e,n)
 WHERE e->>'key'='ms_mfc_cogongrass_treatments_2020_2026'
), groups AS MATERIALIZED (
 SELECT 'ms_mfc_cogongrass_treatments_2020_2026'::text AS key,
        yi.value::int AS year,
        coalesce(ai.value::numeric,0) AS acres
 FROM msdoc d
 CROSS JOIN LATERAL jsonb_array_elements_text(coalesce(nullif(d.s,'null'::jsonb),'[]'::jsonb)) WITH ORDINALITY si(value,n)
 JOIN LATERAL (SELECT d.y->>(si.n::int-1) AS value OFFSET 0) yi ON true
 JOIN LATERAL (SELECT d.ac->>(si.n::int-1) AS value OFFSET 0) ai ON true
 WHERE si.value::int IN (SELECT i FROM msindex)
), checks AS (
 SELECT 'Cleared Mississippi 2024-2026 acre rows' AS check_name,
   count(*) FILTER (WHERE acres IS NULL)=7301
   AND count(*) FILTER (WHERE acres IS NOT NULL)=0 AS passed,
   count(*) FILTER (WHERE acres IS NOT NULL)::text AS detail
 FROM src WHERE raw_props->>'layer' IN ('Cogongrass_Treated_2024&2025','Cogongrass_Treated_2026')

 UNION ALL
 SELECT 'Mississippi earlier acreage retained',
   round(sum(acres),3)=1200.301,
   coalesce(round(sum(acres),3)::text,'null')
 FROM src

 UNION ALL
 SELECT 'No Mississippi 2024-2026 acres in interactive view',
   count(*)=0,count(*)::text
 FROM staging.state_page_rows
 WHERE source_key='ms_mfc_cogongrass_treatments_2020_2026' AND year>=2024 AND acres IS NOT NULL

 UNION ALL
 SELECT 'No Mississippi 2024-2026 acres in page documents',
   coalesce(sum(acres),0)=0,coalesce(sum(acres),0)::text
 FROM groups WHERE key='ms_mfc_cogongrass_treatments_2020_2026' AND (year>=2024 OR year=0)

 UNION ALL
 SELECT 'No Mississippi acre value of 749.09',
   count(*)=0,count(*)::text
 FROM staging.state_records
 WHERE (state_abbr='MS' OR source_key='ms_mfc_cogongrass_treatments_2020_2026')
   AND round(acres,2)=749.09

 UNION ALL
 SELECT 'No 749.09 acre text in any state page document',
   count(*)=0,coalesce(string_agg(state,','),'none')
 FROM staging.state_page_payload
 WHERE payload ~ '(^|[^0-9.])749[.]09([^0-9]|$)'

 UNION ALL
 SELECT 'No retired acres basis on Mississippi records',
   count(*)=0,count(*)::text
 FROM src WHERE raw_props->>'layer' IN ('Cogongrass_Treated_2024&2025','Cogongrass_Treated_2026')
   AND (raw_props ? 'acres_basis' OR acres::text LIKE '749.09%')
)
SELECT * FROM checks;

-- Broad read-only scan of Mississippi rows for the retired number, excluding source values
-- explicitly retained as spot size. Expected: no rows.
SELECT source_key,count(*) AS rows
FROM staging.state_records r
WHERE (r.state_abbr='MS' OR r.source_key='ms_mfc_cogongrass_treatments_2020_2026')
  AND (coalesce(r.acres::text,'')||' '||(coalesce(r.raw_props,'{}'::jsonb)-'spot_size_as_recorded')::text)
      ~ '(^|[^0-9.])749[.]09([^0-9]|$)'
GROUP BY r.source_key;

SELECT id,source_key
FROM staging.sources s
WHERE s.source_key='ms_mfc_cogongrass_treatments_2020_2026'
  AND coalesce(s.notes,'') ~ '(^|[^0-9.])749[.]09([^0-9]|$)';

-- IRWD remains held and is not an interactive state-page source.
SELECT count(*) AS irwd_page_registrations,count(*)=0 AS passed
FROM staging.state_page_sources
WHERE source_key ILIKE '%irwd%';

-- Clinton roads and privacy: expected passed = true.
WITH c AS (
 SELECT r.*,p.fields
 FROM staging.state_records r
 LEFT JOIN staging.state_page_sources p USING(source_key)
 WHERE r.source_key='il_clinton_county_highway_spraying_log'
), checks AS (
 SELECT count(*) AS rows,
 count(*) FILTER (WHERE nullif(raw_props->>'location_as_recorded','') IS NOT NULL) AS rows_with_roads,
 count(*) FILTER (WHERE position('[landmark withheld]' in coalesce(raw_props->>'location_as_recorded',''))>0) AS withheld_rows,
 count(*) FILTER (WHERE fields->>'Roads as recorded'='location_as_recorded') AS published_rows,
 md5(string_agg(
   concat_ws(chr(31),coalesce(c.record_id,''),coalesce(c.operator,''),coalesce(c.activity,''),
   coalesce(c.chemical,''),coalesce(c.county,''),
   (SELECT string_agg(coalesce(c.raw_props->>f.key,''),chr(31) ORDER BY f.key COLLATE "C")
    FROM unnest(ARRAY['application_date','legibility','location','location_as_recorded','mix_as_recorded','target_as_recorded']::text[]) f(key))),
   chr(30) ORDER BY c.record_id COLLATE "C")) AS fingerprint
 FROM c
)
SELECT rows,rows_with_roads,withheld_rows,published_rows,fingerprint,
 coalesce(rows=212 AND rows_with_roads=211 AND withheld_rows=23 AND published_rows=212
          AND fingerprint='6230021dd72dec94b40fd9a9bf9f340d',false) AS passed
FROM checks;

-- Albuquerque: four verified public-park addresses retained; one unverified address withheld.
SELECT
 count(*) FILTER (WHERE record_id='abq2026_r4_099'
   AND position('[address withheld]' in coalesce(raw_props->>'specific_area_as_recorded',''))>0) AS withheld,
 count(*) FILTER (WHERE
   (record_id IN ('abq2026_r8_007','abq2026_r8_008') AND raw_props->>'location_basis' LIKE '%8300 Mendocino%')
   OR (record_id IN ('abq2026_r9_029','abq2026_r9_032') AND raw_props->>'note' LIKE '%7001 Osuna%')) AS retained_public_parks,
 (count(*) FILTER (WHERE record_id='abq2026_r4_099'
   AND position('[address withheld]' in coalesce(raw_props->>'specific_area_as_recorded',''))>0)=1
  AND count(*) FILTER (WHERE
   (record_id IN ('abq2026_r8_007','abq2026_r8_008') AND raw_props->>'location_basis' LIKE '%8300 Mendocino%')
   OR (record_id IN ('abq2026_r9_029','abq2026_r9_032') AND raw_props->>'note' LIKE '%7001 Osuna%'))=4
 ) AS passed
FROM staging.state_records
WHERE source_key='nm_albuquerque_park_management_pesticide_applications_2026';
