# Iowa DOT Roadside Herbicide / Vegetation Management — Public Open-Data Check (2026-12-23)

## Findings
- **Existing staged dataset (no new rows):** Iowa DOT's ArcGIS Online FeatureServer `WeedSprayLocations_NonEditable` (`https://services.arcgis.com/8lRhdTsQyJpO52F1/arcgis/rest/services/WeedSprayLocations_NonEditable/FeatureServer/0`, Districts 2 & 6, 2020–2021) is already staged in `staging.state_records` under `source_key = 'ia_dot_weed_spray_locations'` with **51 rows**. Queried live on 2026-12-23: current feature count remains **51** (0 new rows).
- **RoadsideVegetation FeatureServer (not herbicide):** `https://services.arcgis.com/8lRhdTsQyJpO52F1/ArcGIS/rest/services/RoadsideVegetation/FeatureServer` contains 3 polyline layers (`Existing Native`, `Erosion Control`, `Project Completion`) tracking native prairie / erosion-control seeding projects with no herbicide or chemical application fields.
- **Additional Iowa DOT roadside herbicide datasets:** **Not found.** All 246 services in Iowa DOT's ArcGIS Online directory (`https://services.arcgis.com/8lRhdTsQyJpO52F1/ArcGIS/rest/services?f=json`) and the Iowa DOT Open Data Hub OGC search API (`https://data.iowadot.gov/api/search/v1/collections/dataset/items`) returned no additional roadside herbicide or chemical vegetation-management datasets.

## Staging Status
- **0 new rows staged.** Iowa `staging.state_records` remains unchanged at 70 rows.
