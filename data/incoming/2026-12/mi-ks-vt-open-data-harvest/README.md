# Michigan, Kansas and Vermont open-data harvest (2026-12-24)

Public, downloadable data only. Writes are limited to `staging.*` and `states/`. Nothing was loaded into `public.*`, and the root `index.html`, `states/index.html` and `CELLS_KEY` were not changed.

## Staging summary

| State | staging.state_records before | added | after |
|---|---:|---:|---:|
| MI | 38,968 | 17,978 | 56,946 |
| KS | 830 | 0 | 830 |
| VT | 255 | 1,288 | 1,543 |

| source id | source_key | rows | years | notes |
|---|---|---:|---|---|
| 147 | mi_oakland_cisma_row_invasive_treatments | 13,256 | 2020-2025 | Oakland County CISMA / Road Commission for Oakland County completed roadside invasive treatments (mostly phragmites), public view "Completed ROW (public view)", layers 1-6 and 8 |
| 148 | mi_oakland_parks_cisma_chemical_control | 3,719 | 2007-2026 | Oakland County Parks and Recreation / CISMA "View_Chemical_Control" layer 0, 13,447 acres |
| 149 | mi_cake_cisma_invasive_treatments | 31 | 2026 | CAKE CISMA December 2026 triclopyr treatments, Antrim County |
| 150 | mi_dnr_state_forest_pesticide_treatments | 972 | 2010-2024 | Michigan DNR Public Forest Inventory "Completed Treatments", TreatmentType 6 = Pesticide, 37,942 acres |
| 151 | vt_vaafm_row_herbicide_permits_2016_2025 | 1,274 | 2016-2025 | 136 distinct VAAFM final right-of-way herbicide permit numbers (the committed permit list has 138 rows), expanded to permit x town rows like the 2026 source (id 108). Count permits, not town rows. |
| 152 | vt_essex_junction_2026_parks_program | 14 | 2026 | City of Essex Junction 2026 Parks & Rec program sheet entries |

## Michigan

Sources found and staged:
- Oakland County ArcGIS organisation: `Completed_ROW_(public_view)/FeatureServer` (layers 8 pre-2023, 4 and 6 FY23, 3 and 5 FY24, 1 and 2 FY25) and `View_Chemical_Control/FeatureServer/0`.
- CAKE CISMA: `Dec_2026_CRH_Cosner_Bennett_Treatments` (24 points) and `GRNA_Cut_Stump_12.26` (7 polygons).
- Michigan DNR: `Michigan_DNR_Public_Forest_Inventory_Data/FeatureServer/2` Completed Treatments.

Exclusions:
- ROW: 80 "No Action" and 32 blank-action polygons in layer 8, 1 blank in layer 4, 240 blank-action polygons in layer 3 (mostly without a treatment year, so treatment not confirmed), 167 "No treatment" in layer 1, the 244-polygon FY23 no-treatment layer, and 37 exact duplicates (same geometry and date).
- Parks: 33 exact duplicates, 7 girdle and 3 no-action polygons. One polygon without geometry is kept unmapped.
- DNR: 8 exact duplicates (same geometry and year). Same-geometry rows in different years are kept as retreatments.
- The 2021 ROW treatment layer (1,402 polygons) is 98% contained in the pre-2023 layer and was not used separately. 53 parks polygons overlap ROW polygons but on different dates, so they are not duplicates.

Confidence:
- High for the Stantec ROW layers, the parks chemical control layer, CAKE and DNR geometry.
- Medium for the PLM ROW layers, which carry no method or product field; they are labelled "method not in public view".
- DNR rows record no product, so chemical is "Herbicide / pesticide (product not recorded)".

Not staged / already covered:
- SWxSW Corner CISMA owner layers and survey tables are subsets of the 648 rows already staged (source 115).
- `treatment_tracker_CISMA_view` holds only CISMA boundary polygons.
- MDOT: no public roadside herbicide or vegetation-treatment GIS was found (MDOT ArcGIS Online organisation, mdotgis.state.mi.us and the Michigan open data hub checked). The tracker request mi-mdot-roadside was sent 2026-12-18.

## Kansas

Nothing new staged; KS stays at 830 staging.state_records.

- County noxious-weed treatment GIS: the Ford County spray layers are already staged (ks_ford_county_weed_spray, 38). Other Ford County weed layers are surveys or inventories. No other public county noxious-weed treatment layer was found on ArcGIS Online.
- KDHE surface-water pesticide monitoring: monitoring results, not applications. Catalogued here only, for a later monitoring table.
  - Source: Water Quality Portal Result download, statecode US:20, characteristicType Organics, Pesticide (result.csv sha256 4c103dff083de78d4a4ea1fb937c7df346493750629f15d8051d09ff10d0aecc): 1,117,230 results from 16 organisations.
  - Herbicide counts are keyword matches on the characteristic name in water samples (see summarize_ks_wqp_monitoring.py).

| Organisation | Results | Sites | Years | Herbicide water results | Herbicide sites | Herbicide years |
|---|---:|---:|---|---:|---:|---|
| 21KAN001_WQX (KDHE) | 689,916 | 1,104 | 1973-2020 | 291,867 | 1,103 | 1977-2020 |
| USGS-KS | 381,384 | 1,563 | 1969-2023 | 146,307 | 1,339 | 1969-2023 |
| EPA_R7_WQX | 29,637 | 208 | 1999-2021 | 7,628 | 69 | 2006-2021 |
| PRAIRIEBAND | 8,398 | 14 | 2012-2025 | 4,252 | 14 | 2012-2025 |
| KICKAPOO07 | 2,701 | 42 | 1991-2022 | 816 | 28 | 1992-2022 |
| Other 11 organisations | 5,194 | | | 2,222 | | |

- USACE Kansas reservoir aquatic herbicide treatment records: no public dataset found; only contract solicitations (for example Kanopolis Lake vegetation management).

Request candidates:
- USACE Kansas City District: aquatic herbicide and vegetation treatment records (dates, reservoirs, products, amounts, acres) for Kansas reservoirs.
- Kansas county noxious weed departments (for example Douglas County, already sent 2026-12-24): treatment GIS or spray logs.
- KDA pesticide records and KDOT roadside portal requests remain drafted (ks-kda-pesticide-records, ks-kdot-roadside).

## Vermont

- VAAFM Right-Of-Way Permit Archive lists final permits for 2016-2021 and 2023-2025; no 2022 permits are listed. 143 links were downloaded; 3 are public-comment summaries and 2 are duplicate copies, leaving 138 unique permits. 30 scanned permits were read by OCR.
- The permits were not staged before this harvest (only the 2026 permits, source 108, and VT DEC aquatic permits, source 93).
- Staged the same way as the 2026 permits: one row per permit and authorised town, at the Census 2023 town centroid. 1,240 town rows.
- 25 utility permits (2016-2023) say the towns are listed only in an attachment to the application, and 9 AOT permits are statewide. Each is one row at the statewide point used for the 2026 AOT row (44.2601, -72.5754). The 25 attachment-only permits are therefore unlocated (medium confidence for location).
- These are permits authorising right-of-way herbicide use, not dated applications. Labelled as such in raw_props.
- Product names were mapped to active ingredients (for example Rodeo/Accord/AquaNeat/Roundup to glyphosate, Garlon to triclopyr, Polaris/Arsenal/Habitat to imazapyr).
- The permit PDFs contain contact names, addresses, phone numbers and staff details and are not committed. Only permit number, year, permittee organisation, right-of-way type, towns and active ingredients were extracted.
- Essex Junction: data/incoming/2026-12/essex-junction-vt/ held the delivered 2026 program sheet (14 entries) but it was not staged. Staged here as 14 program entries at the Census Essex Junction city centroid. It is a seasonal program schedule with label rates, not dated applications, so confidence is low-medium. Street addresses were removed from site names. Six entries are bifenthrin tick perimeter sprays (insecticide).

## Files

- mi_*.csv, vt_vaafm_row_herbicide_permits_2016_2025.csv, vt_essex_junction_2026_parks_program.csv: staged rows as inserted.
- vt-vaafm-row-permits-2016-2025-permit-list.csv: one row per permit.
- essex_junction_vt_2026_parks_program_clean.csv: the 14 entries with street addresses removed.
- ks-wqp-pesticide-monitoring-summary.json: Kansas monitoring catalogue.
- Scripts: pull_arcgis_layer.py, build_mi_rows.py, parse_vt_row_permits.py, build_vt_rows.py, build_essex_rows.py, summarize_ks_wqp_monitoring.py, render_mi_map.py, render_vt_map.py, shp_poly.py. Renderers need counties_cb/ (Census cb_2023_us_county_20m), glyph_county.json and the point exports from staging.
