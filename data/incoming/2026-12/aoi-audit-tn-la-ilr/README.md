# Open-Data Audit and Harvest: Tennessee River, Santa Monica / Los Angeles County, Illinois River (2026-12-23)

Checked 2026-12-23 (afternoon/evening PT) for open public data in three areas the public asked about: the Tennessee River watershed (Tennessee and north Alabama), Santa Monica / Los Angeles County, and the Illinois River watershed (NW Arkansas and eastern Oklahoma). Application/treatment records and surface-water herbicide **monitoring** were looked for separately.

**Monitoring results are monitoring results, not applications.** They are catalogued in this README for a future monitoring table only. No monitoring rows were loaded or staged, and monitoring is never counted as applications, acres or pounds. Permits and inventories are labelled as such and were not staged.

Only counts and category fields were read from public services. Staff, comment, email, phone, address and free-text note/remark fields were not requested or were dropped.

## Staging summary (`staging.state_records`, Supabase project aykhwsermojstiyrfcnv)

| State | Before | Added | After | New source keys (`staging.sources` id) |
|---|---|---|---|---|
| TN | 87,119 | 2,662 | 89,781 | `tn_usfs_facts_chem_addl` (143; 1,499), `tn_nps_grsm_ash_eab_treatments` (146; 1,163) |
| AL | 2,988 | 1,326 | 4,314 | `al_usfs_facts_chem_addl` (144; 1,326) |
| AR | 3,805 | 1,341 | 5,146 | `ar_usfs_facts_chem_addl` (145; 1,341) |
| OK | 150 | 0 | 150 | none (all completed OK FACTS chemical rows were already staged by #293) |
| NC | 536 | 0 | 536 | none (GRSM points on the North Carolina side were not staged) |

`public.*`, the root `index.html`, `states/index.html` and `CELLS_KEY` were not touched. The national `staging.usfs_facts_chem` table was read only. `staging_stats.json` holds the per-source breakdowns.

Duplicate checks:
- New FACTS rows were compared by FACTS `objectid` with `staging.usfs_facts_chem` (TN, AL, AR, OK): **0 overlap**.
- AR: `ar_usfs_facts_chem_fy2010_2019` (3,802 rows) stores no objectid (`record_id` is `usfs_ar_None` for every row). Those rows are method Chemical, FY2010-2019, and the service returns exactly 3,802 such completed rows, so they were excluded by state + method + fiscal year.
- OK: the 110 completed OK chemical rows are all staged already (`ok_usfs_facts_chem_fy2010_2019` 72 + `ok_usfs_facts_chem_completed_pre2020_addl` 38, matched by objectid).
- GRSM ash points share no coordinates with the staged GRSM HWA points (0 matches).
- After insert, each new source has distinct `record_id`s equal to its row count. (The pre-existing `ar_usfs_facts_chem_fy2010_2019` source uses one repeated `record_id`; it was not changed.)

---

## 1. Tennessee River watershed (Tennessee and north Alabama)

### Application sources staged

**USFS FACTS additional completed chemical treatments, Tennessee** (`tn-usfs-facts-chemical-additional.csv`, 1,499 rows, SHA256 `791086b536758698cb39f3dad0485b44336aa3bcff1e8e66e2f79971ffdbba78`)
- Layer: https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0
- Completed FY2004-2019, methods Chemical (1,420), Manual Chemical (63), Mechanical Chemical (16). Cherokee NF (admin_forest 04): 1,319; Land Between the Lakes (admin_forest 60): 180.
- 991 geolocated (placeholder coordinates such as 90,-90 set to null). 16,621.7 acres.
- Activities: Invasives - Pesticide Application 1,293; Tree Release and Weed 123; Site Preparation for Natural Regeneration - Chemical 64; others 19.
- TN FY2020-2027 method Chemical (825) stays in `staging.usfs_facts_chem`. TN has no completed FY2020+ Manual/Mechanical Chemical rows.
- Confidence: high (federal accomplishment records; product not named in FACTS).

**NPS Great Smoky Mountains NP ash tree treatments for emerald ash borer, Tennessee side** (`tn-nps-grsm-ash-eab-treatments.csv`, 1,163 rows, SHA256 `6beb1daaabe69ba416a83e6e2c0cae2c3b471d69c936f8f74546f0de32d8e05e`)
- Layer: https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/GRSM_ASH_TREATMENT/FeatureServer/0 (NPS describes it as "all ash trees that have been treated for Emerald Ash Borer (EAB)... treated on a three-year basis").
- 2,419 points park-wide; 1,163 fall on the Tennessee side (point-in-polygon on Census state boundaries), all `DATAACCESS = Unrestricted`. Years: 2018: 1; 2020: 161; 2021: 222; 2022: 273; 2024: 411; 2025: 95. Counties: Sevier 868, Blount 191, Cocke 104 (county from the layer, or Census county boundaries where the layer says "No County Found").
- These are insecticide treatments of individual trees, not herbicide. The product is not listed in the layer, so `chemical` says "product not listed in source". Confidence that they are pesticide applications: medium-high (NPS calls them treatments for EAB; EAB ash treatments are normally systemic insecticides, but the layer does not name the method or product).
- Not staged: the 1,256 points on the North Carolina side (a later NC update could add them); `GRSM_ASH_TREATMENT` layer 1 `ASH_SITES` (39 site polygons, a planning/priority layer, not treatments).
- GRSM historic HWA treatment points (the source of staged `tn_nps_grsm_hwa_historic`, 87,119 rows): the live layer returns 94,787 points. Assigning them by point-in-polygon on Census 20m state boundaries gives about 87,652 in Tennessee and 7,135 in North Carolina (approximate near the state line). That is roughly 500 more Tennessee-side points than are staged. This difference is documented only; nothing was changed or added.
- GRSM current HWA treatment points (288) are almost all in North Carolina (none in Tennessee); GRSM HWA treatment areas (626 polygons) are management-area designations (including bio-control, conservation and reference areas), not application records. Neither was staged.

**USFS FACTS additional completed chemical treatments, Alabama** (`al-usfs-facts-chemical-additional.csv`, 1,326 rows, SHA256 `0677b65dd6fc3455879c3765524d8d77be63ed5fffeb94af23f7e6c6cc957741`)
- National Forests in Alabama (admin_forest 01, which includes Bankhead NF). 1,232 completed FY2006-2019 (Chemical 1,151, Manual Chemical 79, Mechanical Chemical 2) and 94 completed FY2020-2026 Manual Chemical (92) / Mechanical Chemical (2), which the national FY2020-2027 load (method Chemical only) does not include.
- Excluded 3 rows whose activity is a survey, monitoring or certification (Invasives - Treatment Activity Monitoring 2, TSI Certification 1).
- 975 geolocated. 22,678.4 acres.

### TVA aquatic plant management: application records not published as data (records-request candidate)
- TVA's "Aquatic Weeds Treatment Schedule" page (https://www.tva.com/environment/environmental-stewardship/aquatic-plant-id/aquatic-weeds-treatment-schedule) says TVA staff prescribe herbicides and contractors apply them on Chickamauga, Guntersville, Melton Hill, Nickajack, Pickwick and Watts Bar reservoirs, in developed public-access areas. It posts a weekly schedule for the coming week (all six read "None at this time" for the 2027 season) and links "potential treatment maps" (management zones, not completed treatments). Direct curl got a JavaScript challenge page; the page text was read through a fetch service.
- TVA ArcGIS Online organization (`https://services.arcgis.com/w8auYAijfGK1Mydj/arcgis/rest/services`, 282 services): no aquatic-plant, herbicide or treatment layer. Keyword hits are transmission-line right-of-way route layers (corridors, not vegetation treatments).
- ArcGIS Online searches "TVA aquatic", "TVA herbicide", "aquatic plant management TVA": no TVA treatment dataset.
- Ask TVA for its aquatic plant management treatment records: reservoir, date, treatment area/polygon, acres, herbicide product, amount and application method, by year.

### TDEC surface-water pesticide monitoring: monitoring results, not applications
See the monitoring catalogue below. TDEC has almost no herbicide results in water on WQP.

### City / county open GIS: no spray layers found
- **Nashville / Metro Davidson**: Metro ArcGIS Online organization (`https://services2.arcgis.com/HdTo6HJqh92wn4D8/ArcGIS/rest/services`, 385 services) and Metro ArcGIS server (`https://maps.nashville.gov/arcgis/rest/services`, 22 folders): no herbicide, spray, mosquito or vegetation-treatment layer. Only keyword hit: `Active_Right-of-Way_Permits` (permits, not applications). The data.gov "Herbicide Spray" dataset that appears in searches is City of Baton Rouge, Louisiana, not Nashville.
- **Chattanooga**: City of Chattanooga ArcGIS Online organization (`https://services2.arcgis.com/OIAIimblRxPs0xxc/arcgis/rest/services`, 417 services; 1,023 org items): no herbicide, spray, mosquito or vegetation-treatment layer (only tree planting sites and a "Mowing Segments" web map). The "HerbicideTreatment_PublicView" layer that appears in Chattanooga searches belongs to Lane County, Oregon.
- **Knoxville / Knox County**: Knoxville-Knox County KGIS ArcGIS Online organization (`https://services1.arcgis.com/mYoihJedXzs9NvhW/arcgis/rest/services`, 75 services): no keyword hits. The KGIS and Knoxville server directories could not be reached from the check environment, and knoxvilletn.gov open data returned HTTP 403, so this is not a confirmed absence. The "Chemical Spray Operations" mosquito layer that appears in Knoxville searches belongs to Colleton County, South Carolina (5 sample lines, some labelled DDT) and was ignored.
- **Huntsville / Madison County, AL**: City of Huntsville ArcGIS Online organization (`https://services1.arcgis.com/FsRunHWuiGXWVv3B/arcgis/rest/services`, 25 services; 150 org items): no keyword hits. The Huntsville GIS server and data-depot file listings are script-driven and could not be listed from the check environment. Not a confirmed absence.
- ArcGIS Online searches for TDOT and ALDOT herbicide/vegetation layers: no results.
- DOI NIFC Integrated Interagency Fuels Treatments (non-USFS chemical/herbicide): TN 0; AL 12 (already staged `al_doi_fuels_chemical`).

---

## 2. Santa Monica / Los Angeles County (California)

No California application data was loaded. `public.*` was not changed.

### Angeles NF (USFS FACTS): 73 completed Manual Chemical treatments not in `public.applications` (CSV only)
- `../usfs-angeles-nf-manual-chemical/angeles-nf-manual-chemical-completed-not-in-public-facts.csv`: 73 rows, SHA256 `dc7e41ab65989b9aa6d3c28fecf81fc4dfd46b96dc19cee3f073d3d489b52068`. See that folder's README.
- All 1,358 Los Angeles County `public.applications` rows with source `facts` match FACTS objectids in the service. The service has 73 more completed Angeles NF rows, all method **Manual Chemical** (FY2007-2013: 37; FY2024-2026: 36), 3,661.3 acres, 53 geolocated. Planned rows (no completion year) were left out.
- These are federal records in Los Angeles County. Whether to add them to `public.applications` is a separate decision; nothing was loaded.

### LA County and regional open GIS: no herbicide application layers found
- LA County Public Works ArcGIS server (`https://dpw.gis.lacounty.gov/dpw/rest/services`, 87 services + 9 folders): no herbicide, spray, weed or vegetation-treatment layer.
- LA County ArcGIS Online organization (`https://services.arcgis.com/RmCCgQtiZLDCtblq/arcgis/rest/services`, 4,002 services): keyword hits checked:
  - `Vegetation_Removal_Schedule` (634 road segments): a vegetation **clearance schedule** (clearance month, road widths), no herbicide fields. Inventory/schedule, not applications.
  - `MRCA_Treatment_Detail_CrummerSouth3` layer 91 (141 polygons): Mountains Recreation and Conservation Authority fuels/habitat treatment detail. Types: Mastication 73, Herbivory 35, Mechanical_Thinning 18, Broadcast 10, Pile_Burning 4, none 1. "Broadcast" is not defined as herbicide in the layer, so it was not treated as an application. Not staged.
- ArcGIS Online searches for LA County herbicide, LA County Public Works weed, LA County Parks herbicide, LA County Flood Control vegetation, Metropolitan Water District vegetation/herbicide, Greater LA County Vector Control, LA West Vector, Santa Monica Mountains herbicide, MRCA invasive, Caltrans District 7 herbicide: no application layers.
- LA County Agricultural Commissioner pesticide-use data is reported through CDPR PUR (already the California map's source); site-level LA records are the subject of existing records requests.

### Surface-water herbicide monitoring: monitoring results, not applications
See the monitoring catalogue below.

---

## 3. Illinois River watershed (NW Arkansas and eastern Oklahoma)

### Application source staged
**USFS FACTS additional completed chemical treatments, Arkansas** (`ar-usfs-facts-chemical-additional.csv`, 1,341 rows, SHA256 `7e0764bcf5473e1a7f9cba88af69f12877f5689c43089a48e703a24dfa3b24f0`)
- Ozark-St. Francis NF (admin_forest 09): 308; Ouachita NF (admin_forest 10): 1,033.
- 607 method Chemical completed before FY2010, plus Manual Chemical / Mechanical Chemical of all completed years (734). FY1999-2027. 1,072 geolocated. 41,429.1 acres.
- Excludes the 3,802 FY2010-2019 method Chemical rows already staged, FY2020-2027 method Chemical rows in `staging.usfs_facts_chem` (1,877), and 1 certification activity row.
- Two rows have treatment name "Site Prep - No Chemical" but method Manual Chemical, activity "Site Preparation for Planting - Chemical" and equipment "Backpack sprayer"; they were kept on the method/activity and flagged here. Confidence: medium for those two rows.

Oklahoma: no new FACTS rows (see staging summary). The Oklahoma part of the Illinois River watershed has no national forest.

### Local / regional open GIS: no spray layers found
- Fayetteville: ArcGIS Online organization (`https://services.arcgis.com/jybuAt4W2nM6OoyQ/arcgis/rest/services`, 58 services) and city server (`https://maps.fayetteville-ar.gov/server/rest/services`, 36 folders): no herbicide/spray layer. Only hit: `Temp/Mowing_Zone_to_RFP` (mowing zones, not chemical). Three folders need a token.
- Bentonville (`https://services1.arcgis.com/KVEBkgY6kMufuFG2/arcgis/rest/services`, 40 services): no hits.
- Northwest Arkansas Regional Planning Commission (`https://services1.arcgis.com/G4bYaaas92zuKaUR/arcgis/rest/services`, 201 services; includes Washington and Benton County parcels/roads): no hits.
- Rogers (`https://gis.rogersar.gov/gis/rest/services`, 6 folders): no hits.
- Springdale: no relevant ArcGIS Online items found.
- ARDOT (`https://services.arcgis.com/7cbqsWqMe170dJ3k/arcgis/rest/services`, 762 services): hits are right-of-way corridor layers only.
- Cherokee Nation (`https://services3.arcgis.com/jmdMqrrIb2yaWJJ6/arcgis/rest/services`, 27 services): no hits.
- Searches for Arkansas Game and Fish, Arkansas State Parks, Beaver Lake, Oklahoma DOT, NWA mosquito: no application layers.
- DOI NIFC non-USFS chemical/herbicide: AR 3 (already staged `ar_fws_fuels_chemical`), OK 4 (already staged `ok_doi_fuels_chemical`).

---

## Surface-water herbicide monitoring catalogue (monitoring results, not applications; nothing loaded)

Source: Water Quality Portal (WQP), `https://www.waterqualitydata.us/data/Result/search?statecode=US%3A<fips>&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=yes` for TN (47), AL (01), AR (05), OK (40) and CA (06), with station metadata from `.../data/Station/search` (HUC, county, location type). Raw result SHA256: TN `104828fbab647e7cc3fc913c5469c6070bb0a2edd11a5f06856e9c3d1dcb17e1`, AL `b53ecfbe6a083cb515eb965fd2158c7f4a8b8dfba4c372b12734660dc58dd7ea`, AR `9d1cd9fd707faebe6b07a64557691c6097291564fb9291d58ac5cc1d21afe815`, OK `32cf626c0e266e7c2bfef8aa3fb1ab728b257b581f27a188e710a80ea0504775`, CA `784260f8ef59541d3faf6c33f4ec696035d4897db8a3a02e5e88746312055675`.

"Herbicide" uses the same analyte keyword list as the MI/PA/IA audit, extended with more herbicide names (full list in `summarize_wqp_monitoring.py`). "Surface" excludes wells, springs and test holes/piezometers. Per-organization counts are in `wqp_monitoring_summary.json`; Santa Monica Bay box counts are in `wqp_santa_monica_bay_box_summary.json`.

### Tennessee River basin (HUC 0601-0603; sites located in TN and AL)
Herbicide results in water: 37,705, of which 23,421 at 201 surface-water sites; 14,284 are groundwater/spring samples.

| WQP organization | Surface-water herbicide results | Sites | Years | Notes |
|---|---|---|---|---|
| USGS Tennessee WSC (`USGS-TN`) | 15,002 | 54 | 1975-2019 | 1,590 detected (>0) |
| USGS Alabama WSC (`USGS-AL`) | 7,952 | 12 | 1973-2011 | 1,405 detected |
| Alabama DEM (`21AWIC`) | 395 | 116 | 2002-2026 | atrazine only; 144 detected |
| NPS Water Resources (`11NPSWRD_WQX`) | 60 | 13 | 1980-2005 | |
| TDEC Division of Water Resources (`TDECWR_WQX`) | 6 | 1 | 2013 | 2,4-D, none detected. TDEC pesticide results are mostly tissue (15,332) |
| EPA NARS (`NARS_WQX`) | 6 | 5 | 2012-2017 | |
| TDEC legacy (`TDECDOE`) | 0 | 0 | 1994-2007 | sediment only (17,091 rows) |

TDEC has essentially no surface-water herbicide results on WQP. Any TDEC pesticide monitoring not sent to WQP would need a records request.

### Illinois River (HUC 11110103; sites in AR and OK)
Herbicide results in water: 4,528, of which 1,228 at 44 surface-water sites; 3,300 are groundwater/spring samples (many USGS well/spring samples from the 1990s).

| WQP organization | Surface-water herbicide results | Sites | Years |
|---|---|---|---|
| USGS Arkansas WSC (`USGS-AR`) | 483 | 22 | 1979-2011 |
| USGS Oklahoma WSC (`USGS-OK`) | 464 | 7 | 1989-2023 |
| Arkansas DEQ (`ARDEQH2O_WQX`) | 254 | 10 | 1995-2004 |
| Oklahoma DEQ (`OKDEQ`) | 26 | 4 | 2003-2004 |
| EPA NARS (`NARS_WQX`) | 1 | 1 | 2012 |
| Oklahoma Water Resources Board streams (`OKWRB-STREAMS_WQX`) | 0 | 0 | 2000-2023 (153 pesticide-category rows, no herbicides) |

Key sites:
- USGS-07195500 Illinois River near Watts, OK: 88 herbicide results, 1989-2023.
- USGS-07196500 Illinois River near Tahlequah, OK: 113 herbicide results, 1989-1995.
- USGS-07196513 Illinois R blw Tahlequah Creek nr Tahlequah, OK: 79 herbicide results, 1997-1999.

### Los Angeles County (county code 037) and Santa Monica Bay / Malibu Creek / Ballona
Los Angeles County, herbicide results in water: 5,671, of which 666 at 35 surface-water sites; 5,005 are groundwater/spring samples.
- USGS California WSC (`USGS-CA`): 445 surface-water herbicide results at 31 sites, 1974-2019.
- SWRCB CEDEN (`CEDEN`): 221 herbicide results in water at 4 sites, 2013-2018, all in the northern county (Santa Clara River / Newhall Ranch area: NRSP-SW01, NRSP-GW01, NRSP-GW02) or San Clemente Island; none in the Santa Monica Bay area.

Santa Monica Bay box (lat 33.65-34.15, lon -118.98 to -118.30):
- CEDEN: 214 pesticide-category rows at 37 sites (2003-2020). **0 herbicide results.** Water results are insecticides (diazinon, chlorpyrifos, fipronil and degradates, pyrethroids, imidacloprid) at Malibu, Ballona and Santa Monica Bay streams; tissue results are legacy organochlorines.
- USGS-CA: 322 surface-water herbicide results (streams, lakes, estuaries, coastal) at 19 sites, 1982-2009, e.g. Malibu Creek at Crater Camp (80, 1982-1988), Topanga Creek (80, 1982-1988), Cold Creek (24), Malibu Lagoon (31, 1982-1988). Later USGS herbicide results in the box (2006-2021) are from wells and test-hole piezometers, which are not surface water.
- LA Regional Water Board monitoring reaches WQP through CEDEN; no separate LA Regional Board herbicide dataset was found.

---

## Federal sources checked against staging
- USFS FACTS: staged as above for Cherokee NF / Land Between the Lakes (TN), National Forests in Alabama (incl. Bankhead NF) and Ozark-St. Francis / Ouachita NF (AR). Angeles NF difference saved as CSV only.
- DOI NIFC IFT (USFWS refuges, BLM, BIA, NPS): no unstaged non-USFS chemical rows for TN, AL, AR or OK.
- `staging.blm_treatments` holds only CO, ID, OR and UT; BLM manages little land in these areas.

## Records requests worth making
- **TVA**: aquatic plant management treatment records for Chickamauga, Guntersville, Melton Hill, Nickajack, Pickwick and Watts Bar (date, location/polygon, acres, product, amount, method), all years held.
- **TDEC**: surface-water pesticide/herbicide monitoring results not published to WQP.
- **Chattanooga, Knoxville/Knox County, Nashville/Metro, Huntsville/Madison County**: herbicide, roadside/park vegetation and mosquito spraying records (none found as open GIS).
- **LA County Public Works, Parks and Recreation, Flood Control District; Metropolitan Water District**: herbicide/vegetation-management application logs.
- **LA Regional Water Board / SWRCB**: confirm whether recent Santa Monica Bay / Malibu Creek / Ballona herbicide results exist outside CEDEN on WQP.
- **Arkansas DOT, Oklahoma DOT, Washington and Benton Counties AR, Fayetteville, Springdale, Rogers, Bentonville, Cherokee Nation**: roadside and right-of-way herbicide records.
- **NPS Great Smoky Mountains**: product and method for ash/EAB treatments, if a product-level label is wanted.

## Files
- `tn-usfs-facts-chemical-additional.csv`, `al-usfs-facts-chemical-additional.csv`, `ar-usfs-facts-chemical-additional.csv`, `tn-nps-grsm-ash-eab-treatments.csv`: staged rows as inserted.
- `staging_stats.json`: per-source counts.
- `wqp_monitoring_summary.json`, `wqp_santa_monica_bay_box_summary.json`: monitoring catalogue counts.
- `summarize_wqp_monitoring.py`, `build_staged_rows.py`, `render_state_maps.py`, `shp_poly.py`: scripts used (map rendering also needs Census cartographic boundary shapefiles and county glyphosate estimates from `staging.us_county_estimates`).

## State pages and maps
- `states/tennessee/index.html`, `states/alabama/index.html`, `states/arkansas/index.html`: counts and source lines updated. The PR #198 switcher and `/?state=ca` links are unchanged.
- `states/maps/tn.png`, `al.png`, `ar.png`: regenerated at 1540x946 RGBA.
