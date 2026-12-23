# Oregon "MARMOT / Talltrees" map: who is behind it and where its data comes from

Research date: 2026-12-23 (PT). Sources: public web pages and public ArcGIS REST metadata only. Nobody was contacted.
Nothing was loaded into Supabase, and no site files were changed.

**Confidence labels used below**
- **Verified**: read directly from the cited public URL or REST response on 2026-12-23.
- **Inferred**: a reasonable reading of the evidence that the source does not state outright.
- **Not found**: looked for and not located in public sources.

## Summary

- The linked ArcGIS Experience (`97212b986e464c119d3da0223c42f1e2`) is titled **"The Oregon Tall Tree Experience"**. Its snippet says: "A map of Oregon using LIDAR which shows tree height down to the single tree level of detail." The owner is the ArcGIS Online user `christobeatty`. (Verified)
- The organization behind it is the **Coast Range Association (CRA)**, a 501(c)(3) nonprofit. CRA's About page lists an "Oregon Tall Trees and MARMOT Project" and names Chris Beatty as the person running it. The domain `oregontalltrees.org` redirects to this Experience. (Verified)
- The map shows **forest canopy height from lidar**, plus forest boundaries, ownership, roads, trails and habitat outlines. **It contains no herbicide, pesticide, FERNS notification or other spray data.** The words "herbicide", "spray", "pesticide" and "FERNS" appear nowhere in the Experience config. (Verified)
- The tree-height imagery is **read live from DOGAMI's public image service**. The boundary layers are **hosted copies** that `christobeatty` published to ArcGIS Online on 2026-04-12. The lidar was collected between 2002 and 2020, so the data is **not real-time or current-condition** data. (Verified for the sources and dates; "not current-condition" is Inferred from the acquisition years)
- For SprayMap's own purposes, Oregon's **ODF FERNS notifications** are available as a public, queryable map service. That service includes herbicide-application notifications with polygons, dates and a helicopter-spray flag, but **no chemical names**. A 5-record sample query worked. (Verified)

## 1. Who and what organization

| Item | Finding | Confidence |
|---|---|---|
| Experience item | "The Oregon Tall Tree Experience", type Web Experience, owner `christobeatty`, public, created 2025-02-26, last modified 2026-04-12 (PT). [item JSON](https://www.arcgis.com/sharing/rest/content/items/97212b986e464c119d3da0223c42f1e2?f=json) | Verified |
| ArcGIS Online profile | [`christobeatty`](https://www.arcgis.com/sharing/rest/community/users/christobeatty?f=json): public ArcGIS account created 2025-01-26. The profile shows no full name or description. The account hosts 9 public items, all Oregon Tall Trees / forest layers. | Verified |
| Organization | Coast Range Association, PO box in Corvallis, OR. The [About page](https://coastrange.org/about-coast-range/) lists "Oregon Tall Trees and MARMOT Project. A forest protection program. Explore Oregon's forests with LIDAR." and names Chris Beatty as the person running it. | Verified |
| What MARMOT is | The [CRA MARMOT page](https://coastrange.org/marmot/) says Chris Beatty "is spearheading a CRA project to convert LIDAR data (tree height, crown diameter, etc) into forest age classes." It also says he "create[d] a website that reads the DOGAMI tree data and color-ramps trees according to height. Chris named the website Oregon Tall Trees." | Verified |
| ArcGIS organization | The Experience's data sources point at the portal `https://ORCRA.maps.arcgis.com`. "ORCRA" probably stands for Oregon Coast Range Association (Inferred). The portal's public self-description is private, so the org name could not be confirmed from it. | Verified URL; name meaning Inferred |
| Public contact route | CRA's [Contact page](https://coastrange.org/contact-us/) and site: <https://coastrange.org/>. No public contact details specific to Chris Beatty were found. | Verified |

Other public items owned by `christobeatty` ([search](https://www.arcgis.com/sharing/rest/search?q=owner:christobeatty&num=100&f=json)): web map "OTT41226a", feature services "OTT41226a_WFL1", "OR_NFS_Trails", "National_Wilderness_Areas_(Feature_Layer)", "OregonTallTrees_Photos", "ODF_Managed_Lands", a web map "Whitebark Pine", and an NHD layer package. (Verified)

## 2. Data lineage of each layer

### 2.1 From the Experience to the web map

- Experience config: [`/data?f=json`](https://www.arcgis.com/sharing/rest/content/items/97212b986e464c119d3da0223c42f1e2/data?f=json). It lists 14 web map data sources, all on `ORCRA.maps.arcgis.com`, with names such as "Oregon's Tall Trees 32125" … "OregonTallTrees Mar 6 2026", "OTT 41226" and "OTT41226a". These look like dated revisions (Inferred from the names).
- The only map widget uses **`dataSource_21` = web map "OTT41226a"**, item [`abddab1e5a5d44f088224f142092cb37`](https://www.arcgis.com/sharing/rest/content/items/abddab1e5a5d44f088224f142092cb37?f=json). It is public, owned by `christobeatty`, created and modified 2026-04-12, snippet "A lidar focused map of Oregon's forests.", tags forest, trees, MOG, old-growth, lidar. (Verified)
- The other 13 web maps return "Item does not exist or is inaccessible" to anonymous requests, so their contents could not be checked. (Verified)
- The Experience has one page and seven views, used for navigation panels. Only one map widget is configured. (Verified)

### 2.2 Operational layers of web map OTT41226a

Web map data: [`/data?f=json`](https://www.arcgis.com/sharing/rest/content/items/abddab1e5a5d44f088224f142092cb37/data?f=json)

| Layer (map title) | Service URL | Service owner / publisher | Underlying dataset (agency) | Live agency service or hosted copy | Visible by default |
|---|---|---|---|---|---|
| lidar\\CANOPY_HEIGHT_MODEL_MOSAIC | <https://gis.dogami.oregon.gov/arcgis/rest/services/lidar/CANOPY_HEIGHT_MODEL_MOSAIC/ImageServer> | Oregon Dept. of Geology and Mineral Industries (DOGAMI), per `copyrightText` | DOGAMI / Oregon Lidar Consortium canopy height model mosaic, built from 171 catalogued lidar rasters | **Live DOGAMI image service** | Yes |
| OR_Nat_For | <https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/32> | `christobeatty` (hosted) | National forest boundaries (proclaimed forests; agency source not stated) | Hosted copy | Yes |
| Wilderness_Areas_OR+ | […/FeatureServer/28](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/28) | `christobeatty` (hosted) | Wilderness areas | Hosted copy | Yes |
| BLM_OR_SHP | […/FeatureServer/31](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/31) | `christobeatty` (hosted) | BLM Oregon land (name suggests BLM source; not stated) | Hosted copy | Yes |
| ACEC_WOR | […/FeatureServer/50](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/50) | `christobeatty` (hosted) | BLM Oregon Areas of Critical Environmental Concern (`copyrightText`: BLM Oregon State Office) | Hosted copy | Yes |
| All_Public_Roads | […/FeatureServer/49](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/49) | `christobeatty` (hosted) | Public roads (owner/manager fields; agency source not stated) | Hosted copy | Yes |
| BLM_OR_Roads | <https://gis.blm.gov/orarcgis/rest/services/Roads_Project/BLM_OR_Roads/MapServer> | BLM Oregon State Office | BLM Oregon Roads | **Live BLM map service** | Yes |
| OR_NFS_Trails (group) | <https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OR_NFS_Trails/FeatureServer/0> | `christobeatty` (hosted) | USDA Forest Service trails in Oregon national forests (field names match USFS trail data; Inferred) | Hosted copy | Yes |
| RoadlessArea_2001_PA | […/FeatureServer/70](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/70) | `christobeatty` (hosted) | USFS 2001 inventoried roadless areas (`copyrightText`) | Hosted copy | No |
| Marbled_Murrelet_Critical_Habitat | […/FeatureServer/68](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/68) | `christobeatty` (hosted) | USFWS-credited habitat layer (`copyrightText`) | Hosted copy | No |
| NorthernSpottedOwl_CriticalHabitat_PA | […/FeatureServer/69](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/69) | `christobeatty` (hosted) | USFWS critical habitat (`copyrightText`) | Hosted copy | No |
| BLM_OR_Counties | […/FeatureServer/73](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/73) | `christobeatty` (hosted) | BLM Oregon county boundaries (`copyrightText`) | Hosted copy | No |
| Wildfire100plus / Wildfire100minus | […/40](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/40), […/41](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer/41) | `christobeatty` (hosted) | Wildfire perimeters, FIRE_YEAR 2000–2024 | Hosted copy | No |
| National Hydrography Dataset | <https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer> | USGS | NHD | **Live USGS map service** | No |
| Public/PLSS | <https://gis.odf.oregon.gov/ags1/rest/services/Public/PLSS/MapServer> | Oregon Department of Forestry | Public Land Survey System grid | **Live ODF map service** | No |

Basemap: Esri World Hillshade and World Terrain (Esri). (Verified)

Hosted service item: [OTT41226a_WFL1](https://www.arcgis.com/sharing/rest/content/items/7463d06d656e460b998d32ce2f42c9e9?f=json), a "Hosted Service" owned by `christobeatty`, created 2026-04-12. Its 11 layers are listed at [FeatureServer](https://services5.arcgis.com/3fm3u3mQby7SauuU/arcgis/rest/services/OTT41226a_WFL1/FeatureServer?f=json). (Verified)

### 2.3 Candidate spray datasets: checked and absent

- **ODF FERNS notifications**: not referenced by the web map or the Experience config. (Verified)
- **ODA pesticide use reporting (PURS)**: not referenced. A public ArcGIS Online search for "PURS Oregon pesticide" returned 0 items. (Verified for the search; whether ODA publishes PURS data elsewhere was not determined)
- **ODF/OWEB**: ODF appears only as the PLSS grid and in lidar project names. No OWEB layer was found. (Verified)
- **BLM**: BLM appears only as land ownership, ACECs, counties and roads. (Verified)
- **MARMOT forest-age output**: CRA's page describes a separate age-class analysis. No age-class layer appears in the current web map. (Verified for the current map; the 13 inaccessible older maps were not checked)

### 2.4 The lidar source in detail

- Service metadata: [ImageServer JSON](https://gis.dogami.oregon.gov/arcgis/rest/services/lidar/CANOPY_HEIGHT_MODEL_MOSAIC/ImageServer?f=json). `copyrightText` is "Oregon Department of Geology and Mineral Industries". Capabilities: Catalog, Mensuration, Image, Metadata. 32-bit float pixels, elevation-type image service. (Verified)
- Catalog: [query](https://gis.dogami.oregon.gov/arcgis/rest/services/lidar/CANOPY_HEIGHT_MODEL_MOSAIC/ImageServer/query?where=1%3D1&outFields=Name,ZOrder&returnGeometry=false&f=json) returns 171 rasters. The `ZOrder` field holds the acquisition year: 2002 (2), 2004–2018 (most), 2019 (1), 2020 (1), one value of 2105 (probably a data error; Inferred), and 30 with no year. Project names include OLC, USDA FS, BLM, ODF, USACE and others. (Verified)
- Service metadata XML ([metadata](https://gis.dogami.oregon.gov/arcgis/rest/services/lidar/CANOPY_HEIGHT_MODEL_MOSAIC/ImageServer/info/metadata)) gives creation date 2019-12-12 and credits DOGAMI. It has no abstract or use constraints. (Verified)

## 3. Refresh

| Component | Evidence | Cadence | Confidence |
|---|---|---|---|
| Experience item | modified 2026-04-12 19:17 PT; 14 dated web map revisions from about March 2025 to April 2026 | The author republished revised maps by hand about monthly in 2025 (Inferred from the revision names) | Dates Verified |
| Web map OTT41226a and hosted service | created/modified 2026-04-12; every hosted layer `editingInfo.dataLastEditDate` = 2026-04-12 19:13–19:14 PT | Static snapshot published 2026-04-12. No sync or ETL notes in the metadata | Verified; "static" Inferred |
| OR_NFS_Trails hosted copy | `dataLastEditDate` 2025-02-14 | Static snapshot | Verified; Inferred |
| DOGAMI canopy image service | Read live by the map on each view. Lidar acquisitions 2002–2020. No last-modified date exposed | Changes only when DOGAMI adds lidar projects. Not real time | Live access Verified; update schedule Not found |
| "Pulls Oregon data in real time" | No layer carries current-condition or operational data | Not supported by the public config | Inferred |

## 4. Can SprayMap pull it, and how

### 4.1 The MARMOT/Tall Trees layers themselves

- The DOGAMI canopy service is public and needs no sign-in. It is a raster image service, so it can be read with `exportImage` or identified, but it holds tree heights, not spray records. (Verified)
- The hosted boundary copies are public and support `Query` (`maxRecordCount` 2000). They are reference boundaries, not spray records. (Verified)
- **Neither contains herbicide or pesticide application data**, so neither would add spray records to SprayMap. (Verified)

### 4.2 Oregon spray source: ODF FERNS notifications (direct agency access)

- Service: <https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer>. This is a **live ODF map service** (`copyrightText` "Oregon Department of Forestry"). Capabilities: Map, Query, Data. `maxRecordCount` 2000. Formats: JSON, geoJSON, PBF. No sign-in was needed. (Verified)
- Layers: points, lines and polygons, as "All FERNS NOAP …" layers (0–2) and per-year layers for 2020–2026 (3–23). NOAP means notification of operation. (Verified)
- Counts: 262,566 polygon features, 49,447 line features and 11,500 point features in the "All" layers. (Verified)
- Fields (polygons): NoapID, UnitID, NoapIdentifier, OperationName, OperatorName, LandOwners, UnitArea, **ActType**, **StartDate**, **EndDate**, **SubmitDate**, **IsHeliSpray**, NoapYear, SummaryLink, PDFLink, created_date, last_edited_date, and geometry. Lines and points have the same fields, with UnitLength on lines. (Verified)
- **Chemical**: no chemical, product or active-ingredient field. **Method**: only `IsHeliSpray` (helicopter). **Dates**: start, end, submit. **Geometry**: polygon, line or multipoint. (Verified)
- Herbicide activity types and counts:
  - "Herbicide Application (Unit)": 72,591 polygons, of which 11,593 are flagged helicopter spray.
  - "Herbicide Application (Road)": 1,699 lines.
  - "Herbicide Application (County-wide roadside or spot treatment…)": 2,735 points.
  - (Verified)
- Herbicide-unit polygons by NoapYear: 2014: 278; 2015: 5,787; …; 2022: 7,967; 2023: 8,515; 2024: 7,929; 2025: 7,488; 2026: 7,488; 2027: 185. (Verified)
- Freshness: the latest SubmitDate, created_date and last_edited_date on the polygon layer are all **2026-12-21**. That fits near-daily updates (Inferred).
- Each record links to a FERNS summary page and PDF (`SummaryLink`, `PDFLink`). Those pages returned HTTP 500 to anonymous requests on 2026-12-23, so whether they list chemicals is **not determined**.
- Sample query, proving access (5 newest herbicide-unit polygons):
  `https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer/0/query?where=ActType%3D%27Herbicide+Application+%28Unit%29%27&outFields=NoapIdentifier,ActType,UnitArea,StartDate,EndDate,SubmitDate,IsHeliSpray,NoapYear&returnGeometry=true&outSR=4326&resultRecordCount=5&orderByFields=SubmitDate+DESC&f=json`

| NoapIdentifier | ActType | UnitArea (ac) | StartDate | EndDate | SubmitDate | IsHeliSpray | Geometry |
|---|---|---|---|---|---|---|---|
| 2027-581-00312 | Herbicide Application (Unit) | 5.0 | 2027-01-01 | 2027-12-31 | 2026-12-21 | 0 | polygon, 1 ring |
| 2027-581-00312 | Herbicide Application (Unit) | 5.0 | 2027-01-01 | 2027-12-31 | 2026-12-21 | 0 | polygon, 1 ring |
| 2027-581-00312 | Herbicide Application (Unit) | 5.0 | 2027-01-01 | 2027-12-31 | 2026-12-21 | 0 | polygon, 1 ring |
| 2027-973-00296 | Herbicide Application (Unit) | 670.5 | 2027-01-05 | 2027-12-31 | 2026-12-21 | 0 | polygon, 1 ring |
| 2027-973-00296 | Herbicide Application (Unit) | 954.3 | 2027-01-05 | 2027-12-31 | 2026-12-21 | 0 | polygon, 1 ring |

  The sample shows that one notification can have several unit polygons, so a loader would need to dedupe or group by NoapID/UnitID. Operator and landowner names were deliberately left out of this table. (Verified)

- Caveats for any future use:
  - FERNS records are **notifications of planned operations**, not confirmed applications. The planned windows can span a whole year (for example 2027-01-01 to 2027-12-31). (Verified dates; interpretation Inferred)
  - The `OperatorName` and `LandOwners` fields can name private individuals. They would have to be withheld under SprayMap's privacy rules. `created_user` and `last_edited_user` are staff fields and must not be published. (Inferred from field names; privacy rule is SprayMap policy)
- License: Oregon GEO says state geospatial data is "in the public domain" and free to use, while advising users to read each dataset's metadata ([Oregon GEO FAQ](https://www.oregon.gov/eis/geo/pages/faq.aspx)). The FERNS service metadata states no specific license. (Verified statements; applicability to FERNS Inferred)

## 5. Recommended next steps

1. Treat the MARMOT/Tall Trees map as a **forest-structure (lidar canopy height) viewer**, not a spray-data source. There is nothing in it for SprayMap to load.
2. If SprayMap wants Oregon forestry herbicide data, pull **ODF FERNS** directly from the public MapServer above, filtered to the herbicide `ActType` values, paging at 2,000 records. Label the records as notifications, not confirmed applications. Withhold operator, landowner and staff fields.
3. Before any Oregon load, decide whether notification summaries or PDFs add chemical detail. They could not be checked because the FERNS web app returned HTTP 500. Also decide how to present planned date windows.
4. Any Oregon staging would go through the `staging.*` 50-state process and needs a separate decision. Nothing was loaded for this research.

## 6. Sources

- Experience: <https://experience.arcgis.com/experience/97212b986e464c119d3da0223c42f1e2>
- Experience item and config: <https://www.arcgis.com/sharing/rest/content/items/97212b986e464c119d3da0223c42f1e2?f=json>, <https://www.arcgis.com/sharing/rest/content/items/97212b986e464c119d3da0223c42f1e2/data?f=json>
- Web map OTT41226a: <https://www.arcgis.com/sharing/rest/content/items/abddab1e5a5d44f088224f142092cb37/data?f=json>
- Owner profile: <https://www.arcgis.com/sharing/rest/community/users/christobeatty?f=json>
- Coast Range Association: <https://coastrange.org/marmot/>, <https://coastrange.org/about-coast-range/>, <https://coastrange.org/contact-us/>
- DOGAMI canopy height: <https://gis.dogami.oregon.gov/arcgis/rest/services/lidar/CANOPY_HEIGHT_MODEL_MOSAIC/ImageServer>
- ODF FERNS notifications: <https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer>
- Oregon GEO FAQ: <https://www.oregon.gov/eis/geo/pages/faq.aspx>
