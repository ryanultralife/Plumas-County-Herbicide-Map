# MI / PA / IA Area-Audit Open-Data Harvest Check (2026-12-23) — Document-Only

Checked 2026-12-23 (afternoon PT) for open public data covering the areas named in the Michigan, Pennsylvania and Iowa area-audit requests. **Nothing was loaded or staged.** No new public spray or treatment layer was found for the requested areas. Monitoring datasets are catalogued below as **monitoring results, not applications**; they are not staged, because `staging.*` has no water-monitoring table (same status as the earlier Iowa and Rhode Island WQP files), and they are never counted as applications, acres or pounds.

`harvest_mi_pa_ia_area_audit.py` re-runs the read-only checks and writes `harvest_check_summary.json` (counts, service lists, WQP catalogue and the SRBC parameter list). It reads only counts and category fields; staff, comment, email and note fields are never requested.

## Staging status (read-only check of `staging.state_records`, 2026-12-23)

| State | Rows | Sources |
|---|---|---|
| MI | 38,968 | `mi_saginaw_mosquito_treatments` (35,269), `mi_usfs_facts_chem_fy2010_2019` (2,905), `mi_swxsw_cisma_invasive_chemical_treatments` (648), `mi_egle_sea_lamprey_chemical_treatments` (123), `mi_midland_spongy_moth_spray_2026` (23) |
| PA | 7,461 | `pa_dep_pesticide_treatment_areas` (4,585; permitted treatment areas, permits, not applications), `pa_dep_black_fly_treatments` (1,926), `pa_usfs_facts_chem_fy2010_2019` (511), `pa_pgc_spongy_moth_spray` (426), `pa_dcnr_spongy_moth_spray_blocks` (13) |
| IA | 172 | `ia_johnson_county_hoover_trail_herbicide_areas` (102), `ia_dot_weed_spray_locations` (51), `ia_fws_fuels_chemical` (15), `ia_dnr_aquatic_chemical_treatments` (4) |

No rows were added, changed or removed. State pages and map images were not changed.

## 1. Michigan — Ingham County / City of Lansing GIS, and EGLE surface-water monitoring

### Spray / treatment GIS: none found (dead end)
- **Ingham County Drain Commissioner / Road Department ArcGIS Online organization** (`https://services3.arcgis.com/ySzhFSJfYeginRjx/arcgis/rest/services`): 48 services. None is a herbicide, roadside spray, parks spray, invasive-species treatment or mosquito treatment layer. The only keyword hits are stormwater features (`Montgomery_Drain_Treatment_Pond`, `Treatment_Pond_Floating_Islands`). The public "Road Department Viewer" and "Ingham County Drains Public Viewer" web maps show parcels, drains, drain easements and plan sheets only.
- **Ingham County Drain Office services on a consultant-hosted server** (`arcserver.spicergroup.com/.../County_Ingham_Drain_Office`, including `ICDC_Maintenance`): listed in ArcGIS Online search results but unreachable from the check environment on 2026-12-23, so not verified. Confidence: unknown, not a confirmed absence.
- **City of Lansing ArcGIS Online organization** (`https://services1.arcgis.com/pNPbgWy7hpfFGWoZ/arcgis/rest/services`): 307 services. No herbicide or spray layer. Nearest items: `MOW` (533 polygons; mowing frequency/schedule/last mow, no chemical fields), `311_Debris_Overgrowth_WFL1` (311 debris/overgrowth service requests, not treatments), and `WorkOrders_CityofLansingMI` (work orders with no treatment category; contains email and note fields, not downloaded).
- **Meridian Township (Ingham County) ArcGIS Online organization** (`https://services3.arcgis.com/HRPzojnqx690rKLQ/arcgis/rest/services`): `2024_Spray_Treatment` (98 street centerlines) is a pavement treatment grouped with the township's 2024 milling, crushing and crack-fill road layers, not herbicide. `ChipandFogTreatment2122_parcels1` is a chip-and-fog seal mailer parcel list. Neither is pesticide data.
- **ArcGIS Online searches** for "Ingham County herbicide", "Lansing herbicide", "Ingham County spray", "Lansing spray", "Ingham mosquito", "Lansing mosquito" and "MDOT herbicide": 0 results each.
- Records requests to Ingham County (Road Department and Drain Commissioner) and the City of Lansing are tracked separately; this check covers open data only.

### Michigan EGLE surface-water pesticide monitoring — monitoring results, not applications
EGLE's 2025 Water Quality Monitoring Strategy (`https://www.michigan.gov/egle/-/media/Project/Websites/egle/Documents/Programs/WRD/GLWARM/Monitoring-Watershed/Monitoring-Strategy-2025.pdf`) says most WRD monitoring data are stored in EPA's WQX / Water Quality Portal, and that six neonicotinoids and fipronil were added to probabilistic river and stream water chemistry monitoring from 2023 (planned through 2027). EGLE GIS (`https://gisagoegle.state.mi.us/arcgis/rest/services/EGLE`) publishes STORET station points (16,419 stations, no results) and Aquatic Nuisance Control vegetation survey sites (674 survey visits, plant surveys, not treatments or monitoring results).

WQP query used (all pesticide results located in Michigan, all organizations): `https://www.waterqualitydata.us/data/Result/search?statecode=US%3A26&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=yes` (raw `result.csv` sha256 `be065d754db6257c6d3c4a9a2bcdaf8ea8b0742491b3739c9c7ee7d9e0484a9b`; 369,106 rows).

| WQP organization | Coverage | Rows / sites | Analytes | Herbicide results |
|---|---|---|---|---|
| `21MICH` Michigan Department of Environmental Quality (legacy) | 1998–2004 | 2,954 (water 1,801 at 88 sites; sediment 1,153 at 31 sites) / 91 sites | Legacy organochlorine insecticides (DDT, chlordane, dieldrin, endrin, etc.) and a few fumigant/solvent compounds | **0** |
| `21MICH_WRD` Michigan EGLE WRD | 2023-07-21 to 2025-12-16 | 38 (all water) / 17 sites | Stream discharge (20), carbon disulfide, dichloroethane/dichloropropane-type compounds, acrylonitrile | **0** |
| `USGS-MI` USGS Michigan Water Science Center | 1967–2023 | 198,294 / 952 sites | Pesticides incl. herbicides | 40,817 water results at 819 sites, 60 herbicide analytes (top: atrazine 2,108; metolachlor 1,896; prometon 1,866; 2,4-D 1,664; simazine 1,460); USGS, not EGLE |

- **EGLE neonicotinoid results (2023–present) were not found on WQP**: no imidacloprid, clothianidin, thiamethoxam or fipronil results for `21MICH` or `21MICH_WRD`. They may still be held in EGLE's internal systems. Confidence: medium.
- EGLE has **no public herbicide results** in surface water on WQP. USGS-MI is the public source of Michigan surface-water herbicide monitoring.
- License: WQP data are public U.S. federal/state monitoring data (waterqualitydata.us); EGLE GIS is public State of Michigan data.

## 2. Pennsylvania — PA DEP and SRBC monitoring, PennDOT roadside GIS

### PennDOT roadside vegetation / spray GIS: none found (dead end)
- PennDOT ArcGIS server (`https://gis.penndot.gov/arcgis/rest/services`, 25 folders) and its `opendata` folder (38 services: roads, bridges, districts, traffic, boundaries, projects) contain no herbicide, spray, vegetation or roadside-management layer.
- ArcGIS Online searches "PennDOT herbicide", "PennDOT spray", "PennDOT roadside": 0 relevant results. `data.pa.gov` Socrata catalogue: 0 datasets for "herbicide", "roadside spray" or "penndot vegetation"; the only pesticide dataset is product registrations (`m9jv-zv4k`), not applications.
- The PennDOT roadside records request (`penndot-roadside`) is the route for these records.

### PA DEP surface-water herbicide monitoring — monitoring results, not applications
WQP query (all pesticide results located in Pennsylvania): `https://www.waterqualitydata.us/data/Result/search?statecode=US%3A42&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=yes` (raw `result.csv` sha256 `acc5a7708d6ca714ee4644a9645d71b37e6969d1a8359bfa2365690289e07444`; 365,122 rows).

| WQP organization | Coverage | Rows / sites | Analytes | Herbicide results |
|---|---|---|---|---|
| `21PA_WQX` PA Department of Environmental Protection | 1999–2024 | 42,027 / 600 sites (tissue 34,622; water 4,875 at 114 sites, 1999–2023; sediment 2,530) | Legacy organochlorine insecticides (chlordane, DDT/DDE/DDD, dieldrin, endrin, lindane, etc.) and a few fumigant compounds | **0** |
| `USGS-PA` USGS Pennsylvania Water Science Center | 1938–2023 | 305,524 / 3,258 sites | Pesticides incl. herbicides | 62,840 water results at 1,617 sites, 67 herbicide analytes (top: atrazine 5,391; simazine 5,050; cyanazine 4,628; metolachlor 4,436; alachlor 4,048); USGS, not PA DEP |

- PA DEP eMapPA water monitoring layers (`https://gis.dep.pa.gov/depgisprd/rest/services/emappa/eMapPA_External/MapServer/148`, Water Quality Network stations) list stations only, not results.
- PA DEP's own WQP data contain **no herbicide results**. USGS-PA is the public source of Pennsylvania surface-water herbicide monitoring.

### SRBC surface-water herbicide monitoring — monitoring results, not applications: none published
- SRBC is not a WQP organization for pesticide results in Pennsylvania (no SRBC org in the WQP organization lists for pesticide, glyphosate, atrazine, 2,4-D or metolachlor).
- SRBC Water Quality Portal (`https://mdw.srbc.net/waterqualityportal`, water chemistry 1982–2017): all 101 listed projects were queried read-only. 94 returned data; 7 returned 0 water-chemistry stations (EEL-12, FJ Sayers, Methane, NRSA 18-19, RIV-17, RIV-18, Sun Pipe). 186,719 unique results, 180 distinct parameters: field parameters, nutrients, metals, bacteria, sediment, and volatile organic compounds. **0 pesticide or herbicide results.**
- SRBC's continuous monitoring, sediment/nutrient and mine-drainage portals cover sensors, nutrients/sediment and mine drainage, not pesticides. SRBC data not published online can be requested from SRBC (records request tracked separately).

## 3. Iowa — Iowa DOT Districts 1, 3, 4 and 5, and Iowa DNR / IIHR monitoring

### Iowa DOT roadside spray GIS
- Iowa DOT ArcGIS Online directory (`https://services.arcgis.com/8lRhdTsQyJpO52F1/arcgis/rest/services`, 246 services): only `WeedSprayLocations_NonEditable` and `RoadsideVegetation` match weed/spray/vegetation keywords. `RoadsideVegetation` (3 layers, 520 features each) tracks native seeding and erosion-control projects, with no herbicide fields.
- `WeedSprayLocations_NonEditable` (`https://services.arcgis.com/8lRhdTsQyJpO52F1/arcgis/rest/services/WeedSprayLocations_NonEditable/FeatureServer`) has two layers:
  - **Layer 0, Spray Locations: 51 polygons**, all in District 6. Already staged as `ia_dot_weed_spray_locations` (51 rows). Live count on 2026-12-23 is still 51.
  - **Layer 1, Weed Locations: 1,923 polygons.** This is the layer not previously documented.
- District owner accounts: `IowaDOT_D1` publishes only construction-project maps; `IowaDOT_D3`, `IowaDOT_D4` and `IowaDOT_D5` have no public items. The Iowa DOT Open Data hub search returned only `RoadsideVegetation` for "vegetation" and "roadside", and nothing for weed, spray, herbicide or IRVM.
- Related services: `Weed_Spray/FeatureServer` requires a token (not public). `WeedSpray2022/FeatureServer` no longer exists.

### Iowa DOT Weed Locations (layer 1): documented, not staged
- **What it is:** weed-patch inventory polygons. Fields: Weed Control (a species code), Inventory Date, Garage, Route Name, Mile Post, Location Description, Inventory Comments, Weed_Contr (species name). There is **no spray date, product, rate or application field**. The "Weed Spray Reference Map" that shows it is described as being "for use by Iowa DOT weed spray contractor to locate weed patches". The Weed Control code matches the species (0 = Canada thistle 960, 1 = bull thistle 100, 2 = musk thistle 207, 3 = teasel 135, 4 = wild parsnip 243, 5 = multiple 225, 6 = other 53).
- **Districts** (polygon representative point joined to Iowa DOT maintenance district boundaries): District 2: 1,068; District 6: 845; District 1: 7; District 5: 2; Districts 3 and 4: 0; outside any district: 1.
- **Inventory years:** 2020: 828; 2021: 5; 2022: 945; 145 carry a placeholder date of 1899-12-30 (year unknown).
- **Why it is not staged:** it records where weeds were found, not where herbicide was applied. Staging it in `staging.state_records` would put inventory points next to treatment records and risk them being counted as applications. It also covers Districts 2 and 6, not the requested Districts 1, 3, 4 and 5 (only 9 polygons fall in Districts 1 and 5).
- **Should it be staged?** Not as application records. If a weed-inventory context layer is wanted later, it could be staged as a separate source labelled "weed inventory, not applications", with year null for the 1899 placeholder dates, and with Inventory Comments, Location Description and staff fields dropped. That is a Lead decision; nothing was staged here.
- Privacy note: layer 0 carries staff first names in its Staff and comment fields; those were stripped when it was staged earlier and were not downloaded here.

### Iowa DNR and IIHR / CHEEC surface-water herbicide monitoring — monitoring results, not applications
WQP query (all pesticide results located in Iowa): `https://www.waterqualitydata.us/data/Result/search?statecode=US%3A19&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=yes` (raw `result.csv` sha256 `8f9007a8231c409fa33eda5ec20cc614411a6ed3f9851a071905917219f68750`; 1,355,551 rows).

| Dataset | Coverage | Rows / sites | Herbicide water results | Status |
|---|---|---|---|---|
| Iowa DNR `21IOWA_WQX` (surface water monitoring) | 1991–2025 | 324,204 / 754 sites | 131,768 at 640 sites, 23 analytes (top: metolachlor, alachlor, acetochlor, atrazine, cyanazine) | Already documented for 2020–2025 in `../iowa-dnr-water-pesticides/` (15,466 results); document-only |
| Iowa DNR `21IOWA` (legacy) | 1991–2008 | 250,821 / 574 sites | 91,436 at 461 sites | Document-only |
| USGS Iowa `USGS-IA` | 1912–2024 | 560,641 / 2,305 sites | 166,189 at 2,192 sites, 67 analytes | Already documented for 2020–2024 streams in `../iowa-usgs-wqp-river-pesticides/` (23,597 results); document-only |
| Iowa State University `IOWAST_WQX` | 2014–2015 | 688 / 43 sites | 344 (atrazine, acetochlor, propazine, metolachlor) | Document-only |
| Northeast Iowa RC&D `NEIARCD_WQX` | 2004–2008 | 341 / 11 sites | 341 (atrazine only) | Document-only |
| IIHR / CHEEC (University of Iowa) surface-water pesticide monitoring, 2024–2026 | Turkey, Wapsipinicon, Maquoketa, Middle Cedar watersheds | Summary only: 193 surface-water samples 2024–2026; 98 samples analysed for herbicides in 2025–2026 | Reported detection rates: atrazine 91%, metolachlor 78% of 98 samples | No downloadable dataset or WQP organization found (`https://iihr.uiowa.edu/monitoring-pesticides-iowa`, `https://cheec.uiowa.edu/data`); document-only |

Herbicide counts use a keyword match on WQP characteristic names (parent herbicides and listed degradates; phenols excluded) on Water-medium results, so they are approximate catalogue figures.

## Summary
- **Staged:** nothing (0 new `staging.sources` or `staging.state_records` rows).
- **Documented only:** all findings above, including the Iowa DOT Weed Locations inventory layer and all monitoring datasets.
- **Dead ends:** Ingham County and City of Lansing herbicide/treatment GIS; PennDOT roadside vegetation/spray GIS; SRBC pesticide monitoring; Iowa DOT Districts 1, 3, 4 and 5 spray layers; EGLE and PA DEP herbicide results on WQP; IIHR/CHEEC downloadable data.
