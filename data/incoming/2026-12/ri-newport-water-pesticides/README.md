# Rhode Island — Newport County, Aquidneck Island & Tiverton Surface-Water / Reservoir Pesticide Monitoring (Document-Only)

## RI DEM Surface-Water & Reservoir Pesticide Monitoring
- **RI DEM public dataset status:** **Not found.**
  - Querying all pesticide monitoring stations in Rhode Island (`statecode=US:44`, `characteristicType=Organics, Pesticide`) in the Water Quality Portal returns zero RI DEM (`RIDEM` / `21RI_WQX`) pesticide records.
  - Newport Department of Utilities' public water-quality monitoring page (`https://utilities.newportri.gov/water-quality-monitoring/`) provides live reservoir buoy telemetry for physical/algal parameters (temperature, dissolved oxygen, turbidity, chlorophyll), not pesticide sampling datasets; drinking-water compliance summaries are published only as annual Consumer Confidence Report PDFs.

## Federal Water Quality Portal (WQP) Newport County Harvest
To fill as much of the Newport County / Aquidneck Island / Tiverton water-monitoring gap as public open data allows, all federal WQP pesticide results for Newport County (`US:44:005`) were harvested:
- **Organizations:** EPA EMAP Coastal (`EMAP_CS_WQX`: 1,660; `EMAP_CS`: 506), EPA National Aquatic Resource Surveys (`NARS_WQX`: 716), USGS (`USGS-MA`: 122)
- **License / Terms:** Public domain (U.S. federal government data via Water Quality Portal)
- **Results Query URL:** `https://www.waterqualitydata.us/data/Result/search?statecode=US%3A44&countycode=US%3A44%3A005&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no`
- **Stations Query URL:** `https://www.waterqualitydata.us/data/Station/search?statecode=US%3A44&countycode=US%3A44%3A005&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no`
- **Date range:** 1969-09-08 to 2016-05-26
- **Stations:** 104 (`ri-newport-county-wqp-stations.csv`)
- **Results:** 3,004 (`ri-newport-county-wqp-pesticides.csv`), including **2,244 detections** (predominantly legacy organochlorine pesticides in estuarine/coastal sediment & water surveys: p,p'-DDE 115, Endrin 110, Aldrin 109, p,p'-DDD 109, p,p'-DDT 109, Heptachlor 109, Dieldrin 108)
- **Site types:** Estuary (2,254), Other-Surface Water (392), Ocean (324), Well (34)
- **SHA256 (raw WQP results payload):** `5fe5b62bc8b4f7eea44c7170d8daf4b825cc0f2776580c96414dc646f3ba8f66`
- **SHA256 (raw WQP stations payload):** `b5208fcdb0a8d3464f8974b716622adf8db8cebb8e06336526d08cd586d73786`
- **SHA256 (`ri-newport-county-wqp-pesticides.csv`):** `56ea89bda0301ec71d8a4702d98fb6bca3093b3571fd2f96dd87fa7da1ff2fac`
- **SHA256 (`ri-newport-county-wqp-stations.csv`):** `e4fa3739c5b0e63ea8936fa11555892360d89f89de622de755fd8e650e45a951`

## Staging Status
- **Document-only (0 rows staged).** Water-monitoring measurements are not pesticide applications, and `staging.*` has no water-monitoring table. Rhode Island `staging.state_records` remains unchanged at 31 rows.
