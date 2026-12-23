# USGS / Water Quality Portal Iowa River Pesticide Monitoring (2020–2024, Document-Only)

## Source
- **Agency / Organization:** U.S. Geological Survey — Iowa Water Science Center (`USGS-IA`, NWIS via Water Quality Portal)
- **License / Terms:** Public domain (U.S. federal government data, USGS NWIS / Water Quality Portal)
- **Results Query URL:** `https://www.waterqualitydata.us/data/Result/search?statecode=US%3A19&providers=NWIS&characteristicType=Organics%2C%20Pesticide&siteType=Stream&startDateLo=01-01-2020&mimeType=csv&zip=no`
- **Stations Query URL:** `https://www.waterqualitydata.us/data/Station/search?statecode=US%3A19&providers=NWIS&characteristicType=Organics%2C%20Pesticide&siteType=Stream&startDateLo=01-01-2020&mimeType=csv&zip=no`

## Harvested Counts & Checksums
- **Date range:** 2020-01-13 to 2024-01-09 (2020: 5,539; 2021: 6,792; 2022: 5,515; 2023: 5,669; 2024: 82)
- **Stations:** 22 Iowa stream/river sites (`iowa-usgs-river-stations-2020-2026.csv`)
- **Results:** 23,597 (`iowa-usgs-river-pesticides-2020-2026.csv`), including **6,505 detections** (top detected parent herbicides & degradates include Metolachlor 276, Metolachlor ESA 274, Atrazine 273, Acetochlor OA 263, Desethylatrazine 260, Hydroxymetolachlor 258, 2-Hydroxyatrazine 253, Dimethenamid 235, Metolachlor OA 233, Azoxystrobin 210; surrogate standards such as Carbofuran-D3 and Malathion-D10 also appear in NWIS organic schedules)
- **Site types:** Stream (23,433), Stream: Ditch (164)
- **SHA256 (raw WQP results payload):** `e2353012801e708d2c14f4c2b20d68578b3ec9d852f20319a65aede63cb4e5b7`
- **SHA256 (raw WQP stations payload):** `d919f9b1b91ac9f260952043387cf1303d519f130173d15927ca3eded8c66c41`
- **SHA256 (`iowa-usgs-river-pesticides-2020-2026.csv`):** `a13c7fc0ae15b805f4fa4f732103ac4b96d26f8e6026b2d8bd9e5fb995e7dc92`
- **SHA256 (`iowa-usgs-river-stations-2020-2026.csv`):** `e427cd82fe2066fa5ef8ad9613c23163c85b5cdb7bd2de19f3abc4874ef7c314`

## Normalized Fields
- Results CSV: `organization_id, activity_date, location_id, location_name, location_type, lat, lon, media, characteristic, detection_condition, measure_value, measure_unit, sample_fraction, detection_limit, detection_limit_unit, provider`
- Stations CSV: `organization_id, organization_name, location_id, location_name, location_type, huc8, lat, lon, state_fips, county_fips, provider`
- Free-text comments and personnel fields are stripped.

## Staging Status
- **Document-only (0 rows staged).** Water-monitoring measurements are not pesticide applications, and `staging.*` has no water-monitoring table.
