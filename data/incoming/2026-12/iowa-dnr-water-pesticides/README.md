# Iowa DNR Surface-Water Pesticide Monitoring (2020–2025, Document-Only)

## Source
- **Agency / Organization:** Iowa Department of Natural Resources (`21IOWA_WQX`, published from Iowa DNR AQuIA to the federal Water Quality Portal)
- **License / Terms:** Public domain / U.S. & State of Iowa open environmental monitoring data via Water Quality Portal (waterqualitydata.us)
- **Results Query URL:** `https://www.waterqualitydata.us/data/Result/search?organization=21IOWA_WQX&characteristicType=Organics%2C%20Pesticide&siteType=Stream&siteType=Lake%2C%20Reservoir%2C%20Impoundment&startDateLo=01-01-2020&mimeType=csv&zip=no`
- **Stations Query URL:** `https://www.waterqualitydata.us/data/Station/search?organization=21IOWA_WQX&characteristicType=Organics%2C%20Pesticide&siteType=Stream&siteType=Lake%2C%20Reservoir%2C%20Impoundment&startDateLo=01-01-2020&mimeType=csv&zip=no`
- **Scope note:** All-time `21IOWA_WQX` holds 326,523 pesticide results across 757 sites (plus 253,226 legacy `21IOWA` results). This harvest pulls recent surface-water (`Stream`, `Lake, Reservoir, Impoundment`) results from `2020-01-01` forward.

## Harvested Counts & Checksums
- **Date range:** 2020-01-06 to 2025-04-08 (2020: 3,370; 2024: 9,598; 2025: 2,498)
- **Stations:** 62 (`iowa-dnr-surface-water-stations-2020-2026.csv`)
- **Results:** 15,466 (`iowa-dnr-surface-water-pesticides-2020-2026.csv`), including **430 detections** (top detected: Metolachlor 164, Atrazine 111, Acetochlor 72, DEET 34, Desethylatrazine 24, Dimethenamid 8, Dicamba 6, Dichlorprop 4, 2,4-D 3)
- **Site types:** River/Stream (15,209), Canal Drainage (257)
- **SHA256 (raw WQP results payload):** `2355ac6874a5e7e1bdaa056e3c3826d639407852ccce521f3b1ac6326879ceb9`
- **SHA256 (raw WQP stations payload):** `025443ab3630cc10a261ee9bb2a4d102cb640e553d2a2565f0042b20686ebba7`
- **SHA256 (`iowa-dnr-surface-water-pesticides-2020-2026.csv`):** `910258d452163a55adfffe1624f87c9e31553af428edee2e3c40ecb0cec8247f`
- **SHA256 (`iowa-dnr-surface-water-stations-2020-2026.csv`):** `194f6e9547a88c3db49549d1e836b7504a4f3b733349a90d59b42ad2ef7f9f32`

## Normalized Fields
- Results CSV: `organization_id, activity_date, location_id, location_name, location_type, lat, lon, media, characteristic, detection_condition, measure_value, measure_unit, sample_fraction, detection_limit, detection_limit_unit, provider`
- Stations CSV: `organization_id, organization_name, location_id, location_name, location_type, huc8, lat, lon, state_fips, county_fips, provider`
- Free-text comments and personnel fields are stripped.

## Staging Status
- **Document-only (0 rows staged).** Water-monitoring measurements are not pesticide applications, and `staging.*` has no water-monitoring table.
