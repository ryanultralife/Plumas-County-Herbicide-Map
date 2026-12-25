# Idaho, Iowa and New York open-data audit (2026-12-24)

Public, downloadable data only (no sign-in, no records request). Writes are limited to `staging.*` and `states/`. Nothing was loaded into `public.*`, and the root `index.html`, `states/index.html` and `CELLS_KEY` were not changed. Raw downloads are not committed.

## Staging summary

| State | staging.state_records before | added | after |
|---|---:|---:|---:|
| ID | 6,536 | 3,051 | 9,587 |
| IA | 172 | 0 | 172 |
| NY | 189 | 0 | 189 |

| source id | source_key | rows | years | notes |
|---|---|---:|---|---|
| 157 | id_isda_cwma_chemical_noncostshare | 3,049 | 2020-2023 | ISDA CWMA chemical treatment points present only in the CWMA points layer named Internal |
| 158 | id_isda_lpo_oden_bay_uav_clearcast_2024 | 2 | 2024 | ISDA drone Clearcast treatment of flowering rush, Oden Bay, Lake Pend Oreille |

`staging.us_map_agg` has no `state_records` rows for ID, IA or NY, so it was not changed.

## 1. Idaho CWMA and noxious-weed GIS

ISDA ArcGIS Online organisation: https://services1.arcgis.com/CNPdEkvnGl65jCX8/arcgis/rest/services

### Source 157: CWMA chemical treatments outside the public cost-share layer
- Public layer already staged as source 70: `Idaho_CWMA_Costshare_points_Public/FeatureServer/0` (https://services1.arcgis.com/CNPdEkvnGl65jCX8/arcgis/rest/services/Idaho_CWMA_Costshare_points_Public/FeatureServer/0). 6,643 points; action = Chemical is still 6,037 (2020-02-13 to 2023-12-21), the same as staged. Other actions: survey/inventory 392, mechanical 152, Biological 39, re-vegetation 19, Cultural 3, blank 1. Nothing new there.
- Layer named Internal: `Idaho_CWMA_Costshare_points_Internal/FeatureServer/0` (https://services1.arcgis.com/CNPdEkvnGl65jCX8/arcgis/rest/services/Idaho_CWMA_Costshare_points_Internal/FeatureServer/0; ArcGIS item f541c77fb72441b8af179b4c7b943dc6, access public). 12,028 points. action = Chemical: 9,102.
- Of those 9,102 chemical points, 6,037 match the staged public cost-share points by location (5 decimals) and date; all 6,037 have costshare = yes. The other 3,065 chemical points are not in the public layer: costshare = no on 2,387 and blank on 678. 16 rows are exact duplicates of another row (same location, date and attributes) and were dropped, leaving **3,049 staged**.
- Years: 2020: 2,460; 2021: 500; 2022: 62; 2023: 27. By CWMA, the largest groups are Lower Weiser River (about 1,865), Henrys Fork (370), Northside Tri County (350) and Continental Divide (202). 18 rows have CWMA "NONE" and keep that label, as one staged source 70 row does. 36 counties.
- Fields used: date, CWMA, county, species flags, priority, ownership class, species type, costshare, infestation size, coordinates. `acres` is the source `sizeinfest` (infestation size), the same convention as source 70; null on 228 rows; sum 64,569.6. Six rows report 1,003 to 5,000 acres (Northside Tri County) and are kept as reported.
- Same-location, same-date rows that differ only by species (one point recorded once per target species) are kept as separate source rows, as in source 70.
- Not copied: `notes` (free text), `Data_Source_name`, and the `*_freehand` fields.
- 8 of the new points lie within about 10 m of a staged source 70 point with a different date, so they are separate visits, not duplicates.
- Confidence: high that these are CWMA chemical noxious-weed treatments (action = Chemical, dated, located); medium on acres, because `sizeinfest` is infestation size rather than a measured treated area. The layer name says Internal, although the item is publicly shared; flagged for review.
- Raw pull (not committed): Internal chemical points JSON sha256 `30dbf4db34a03991d6873bc18ab22a6872d84f8c0d7cb598b2edc4d98006370a`; public chemical points JSON sha256 `4d46612b56ec341a507f4e0d760f03fafb351612c72f9c2e47a7915c23665b24`.

### Source 158: Oden Bay flowering rush drone treatment, April 2024
- `LPO_Oden_Bay_FR_UAV_Treatment/FeatureServer`, layer 1 "Treatment Areas" (https://services1.arcgis.com/CNPdEkvnGl65jCX8/arcgis/rest/services/LPO_Oden_Bay_FR_UAV_Treatment/FeatureServer/1). Item summary: "Drone herbicide treatment of Flowering Rush in Oden Bay at Lake Pend Oreille".
- 2 polygons: Clearcast (EPA Reg. No. 241-437), application date "April 15th and 16th, 2024", 8.08 and 7.98 acres as reported. Bonner County (Census county boundaries). Representative points of the polygons.
- Not a duplicate: the staged 2024 Oden Bay rows in `id_isda_aquatic_herbicide` are August 2024 AquaStrike (flowering rush) and ProcellaCOR (Eurasian watermilfoil) treatments.
- Not copied: applicator name and website; layer 0 "Private Land Ownership" (parcel addresses).
- Confidence: high (dated treatment polygons with product and acres, described by ISDA as a completed drone treatment).
- Raw pull GeoJSON sha256 `d92c88c2d13ee52d3f11d77ba3dffc928e1c905a84e2d6390ebb5fa9dccb90ac`.

### Checked, not staged
- ISDA aquatic treatment layers: `Treatment_Areas_2022_for_webmap`, `Treatment_Areas_2023_for_webmap`, `Treatment_Areas_2024_for_webmap`, `Treatment_Areas_2025` and `Aquatic_Treatments_2026`. Completed herbicide rows match the 481 staged `id_isda_aquatic_herbicide` rows (2026: 34 completed herbicide polygons, all staged). Rows with status Approved, Scheduled or In Progress are plans, not completed treatments. Diver, hand pull and mechanical rows are not herbicide applications.
- `ISDA_Applicator_Treatment_Record_2025_view`: applicator treatment record form, 0 rows; contains applicator and recommender names and license numbers and owner addresses.
- `ISDA_Aquatic_Treatments`, `Aquatic_Treatments_FS`, `ISDA_Aquatic_Treatments_Survey_Results`, `Active_Treatment_Waterbodies`, `Notification_Areas_for_Herbicide_Treatments`: 0 treatment rows (waterbody lists or empty layers).
- Treatment notification zones (2021, 2023, 2024, 2025) and `Flowering_Rush_Proposed_Treatments` (101 polygons, 2020): notification areas and proposed treatments, not completed treatments.
- 2013-2018 ISDA / BSU / Parks treatment area layers: polygons with only an Id and sometimes acres; no date, product or status. Not staged.
- Caldwell, Pocatello and Acequia "Treatment Areas" layers (ISDA): parcel lists for areas planned for treatment, with owner names and site addresses, consent status and no treatment dates. Planned areas, not applications. Nothing copied.
- Hydrilla survey forms (2024-2026), aquatic noxious weed survey forms (2025-2026, 41,785 points), flowering rush and phragmites survey layers for southeast Idaho (2022-2025), Coeur d'Alene Lake treatment evaluation 2025, noxious weed distribution layers (2020-2026), CWMA boundaries: surveys, evaluations and inventories, not applications.
- CWMA post-treatment monitoring forms (2020, 2021): monitoring of treated sites, not treatment records.
- Idaho County `IDCO_CWMA`: CWMA boundary polygons only.
- Blaine County CWMA weed report forms: public weed reports (inventory).
- "Weed Treatment 2018" web map (Teton County rights-of-way): 175 road-segment polygons with a treatment status code (0, 1, 2), no date, product or acres. Status map, not treatment records.
- Idaho Army National Guard `Pesticide_Application_Point`: 4 points, mostly test entries ("test", "nasty weed"), three of them in Nevada. Not usable.
- BLM Idaho chemical treatments (source 7) and DOI fuels treatments (source 72) were not re-pulled.

## 2. Iowa DNR and USGS herbicide monitoring, Cedar River and Shell Rock River

**Monitoring data, not applications. Nothing staged. IA stays at 172.** Catalogue for the separate monitoring table: `ia_cedar_shellrock_herbicide_monitoring_catalogue.csv`.

Source: Water Quality Portal, all pesticide results located in Iowa: `https://www.waterqualitydata.us/data/Result/search?statecode=US%3A19&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=yes` (1,355,551 rows; zip sha256 `201fc95dee1aa1630ccdafcd7c049d3359b69883c3918998a4c6818be6d25027`). Stations: same query on `/data/Station/search`. Mainstem sites were picked by station name (Cedar River or Shell Rock River; Little Cedar River, West Fork Cedar River and tributary creeks excluded), water medium only. Herbicide results are a keyword match on characteristic names (parent herbicides and degradates; surrogates excluded), so counts are approximate catalogue figures.

| River | Dataset | Sites | Herbicide water results | Sample site-dates | Years | Analytes |
|---|---|---:|---:|---:|---|---:|
| Cedar River | Iowa DNR `21IOWA_WQX` | 9 | 18,498 | 945 | 1999-2025 (gaps 2007, 2009-2011, 2015-2017, 2021-2023) | 39 |
| Cedar River | Iowa DNR legacy `21IOWA` | 9 | 12,473 | 698 | 1999-2008 | 32 |
| Cedar River | USGS `USGS-IA` | 27 | 12,406 | 608 | 1984-2023 | 133 |
| Cedar River | Iowa snapshot `IASNAPST_WQX` | 19 | 179 | 20 | 2001-2003 | 15 |
| Shell Rock River | Iowa DNR `21IOWA_WQX` | 1 (Shell Rock River at Shell Rock) | 2,525 | 131 | 1999-2025 | 39 |
| Shell Rock River | Iowa DNR legacy `21IOWA` | 1 | 1,549 | 89 | 1999-2008 | 32 |
| Shell Rock River | USGS `USGS-IA` | 3 | 815 | 55 | 1984-2012 | 67 |
| Shell Rock River | Iowa snapshot `IASNAPST_WQX` | 4 | 32 | 4 | 2001 | 8 |

- The legacy `21IOWA` rows cover the same 1999-2008 monitoring as the early part of `21IOWA_WQX` under different station identifiers; do not add the two together.
- Most frequent analytes: atrazine, metolachlor, acetochlor, alachlor, cyanazine, metribuzin, trifluralin, simazine, dimethenamid, and degradates such as acetochlor ESA/OA, metolachlor OA and desisopropyl atrazine.
- Other Cedar River pesticide results, not water herbicide monitoring: EPA Region 7 fish tissue (7 Cedar River sites, 186 results, 2002-2012), one USGS soil sample of bank material (2008), and MPCA results at the Minnesota state line (1969-1973, DDT/dieldrin).
- Earlier Iowa monitoring catalogues: `../iowa-dnr-water-pesticides/`, `../iowa-usgs-wqp-river-pesticides/`, `../mi-pa-ia-area-audit-harvest/`.

## 3. New York pesticide reporting and aquatic pesticide permits

**Nothing staged. NY stays at 189.** Catalogue: `ny_psur_dart_aquatic_permits_catalogue.csv`.

- **data.ny.gov:** catalog search for pesticide, herbicide, pesticide sales, pesticide use and PSUR finds no sales or use dataset. Pesticide datasets there are `c7db-kwpj` Current Certified Pesticide Applicators and `h8u2-6ejg` Currently Registered Pesticide Businesses and Agencies: rosters of people and businesses, not use records. Not used.
- **Pesticide Sales and Use Reporting (PSUR)**, Cornell and NYSDEC, https://psur.cce.cornell.edu/ (the site did not respond from the audit environment; its description was read from an archived copy and from NYSDEC pages). Public summary data: commercial applicator applications, sales to private applicators and restricted-use sales, summarised by product or active ingredient, report year, and county or ZIP code, 1997-2024, downloadable from search results. Record-level detail (date and location) is available only to qualified health researchers through the NYS Department of Health. Annual aggregates by county or ZIP code, not treatment locations. Not staged.
- **NYSDEC PRL annual summary reports**, https://dec.ny.gov/environmental-protection/pesticides/pesticide-reporting-law/annual-report-data/prl-reports (PDF reports 1997-2024). The 2024 report (https://dec.ny.gov/sites/default/files/2026-03/prl2024.pdf) gives county totals of all pesticide products applied by commercial applicators (Table 3; statewide 73,691,687 lb of product, 9,716,304 lb of active ingredient) and sales to private applicators (Table 4). All pesticides combined, county and year only. Not staged.
- **Aquatic pesticide permits:** NYSDEC DART permit applications on data.ny.gov (`mbk7-f2r2`, https://data.ny.gov/Energy-Environment/DART-Department-Application-Review-and-Tracking-on/mbk7-f2r2), permit type "Aquatic Pesticides": 764 application rows, 457 distinct application IDs, 282 facilities; date received 1989-06-01 to 2025-03-05; final disposition Issued on 677. Rows include renewals and modifications. Fields include applicant, facility, a street-address location, town, and DEC contact. These are permit applications, not records of treatments carried out, and they have no coordinates, product amounts or treated acres. Permits, not applications. Catalogue only, not staged; no row-level data copied.

## Records-request candidates
- ISDA: CWMA treatment records for 2024-2026 (the CWMA point layers end in 2023), and product and amount fields for CWMA treatments (the point layers have no product). The existing tracker entry isda-pesticide-records is already sent.
- NYSDEC: aquatic pesticide permit files with treatment reports (waterbody, date, product, amount), if post-treatment reports are filed; PSUR record-level application data is restricted to qualified health researchers.
- Iowa: no application records are published for county roadside spraying outside the staged Iowa DOT District 6 layer; county weed commissioner spray records remain a candidate (already noted in earlier harvests).

## Files
- `id_isda_cwma_chemical_noncostshare.csv`, `id_isda_lpo_oden_bay_uav_clearcast_2024.csv`: staged rows as inserted.
- `ia_cedar_shellrock_herbicide_monitoring_catalogue.csv`: Iowa monitoring catalogue (not staged).
- `ny_psur_dart_aquatic_permits_catalogue.csv`: New York catalogue (not staged).
- `build_id_rows.py`: builds the Idaho CSVs from the raw pulls. `render_id_map.py` with `shp_poly.py`: renders `states/maps/id.png`; needs `counties_cb/` (Census cb_2023_us_county_20m), `glyph_county.json` and point exports from staging.
