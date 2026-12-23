# Connecticut DEEP Utility Right-of-Way & Aquatic Herbicide Permits — Public Open-Data Check (2026-12-23)

## Findings
- **Downloadable statewide CT DEEP utility ROW or aquatic herbicide permit dataset:** **Not found.**
  - `data.ct.gov` Socrata catalog (`domains=data.ct.gov`) returns **0** datasets for `pesticide` and **0** permit/application datasets for `herbicide` or `aquatic`.
  - CT DEEP GIS Open Data Hub (`https://deepmaps.ct.gov/api/search/v1/collections/dataset/items`) returns **0** datasets for `pesticide` and **0** for `herbicide`.
  - CT DEEP's ArcGIS Online directory (`https://services1.arcgis.com/FjPcSmEFuDYlIdKC/ArcGIS/rest/services?f=json`, 502 services) contains only `Aquatic_Pesticide_Review_Waterbody` (78 lake polygons designating waterbodies requiring NDDB/Fisheries review prior to aquatic pesticide permitting) — a reference boundary layer, **not** issued permits or pesticide applications.
  - CT DEEP's eLicense and ezFile Document eSearch portals (`https://portal.ct.gov/deep/pesticides/information-look-up`, `https://filings.deep.ct.gov/DEEPDocumentSearchPortal`) provide only certified applicator/business rosters, product registration lookups, and per-filing PDF document searches, with no bulk downloadable statewide permit or utility ROW herbicide dataset.
- **Already staged in `staging.state_records` (unchanged):**
  - `ct_westport_deep_aquatic_pesticide_permits` (37 rows, Town of Westport GIS, 2024–2025)
  - `ct_usace_hydrilla_treatments` (8 rows, USACE New England District, 2024)

## Staging Status
- **0 new rows staged.** Connecticut `staging.state_records` remains unchanged at 45 rows.
