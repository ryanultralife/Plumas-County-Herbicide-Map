# Rhode Island, Connecticut, Oklahoma, Iowa and Minnesota open-data harvest (2026-12-24)

Public, downloadable data only (no sign-in, no records request). Writes are limited to `staging.*` and `states/`. Nothing was loaded into `public.*`, and the root `index.html`, `states/index.html` and `CELLS_KEY` were not changed.

## Staging summary

| State | staging.state_records before | added | after |
|---|---:|---:|---:|
| RI | 31 | 0 | 31 |
| CT | 45 | 0 | 45 |
| OK | 150 | 0 | 150 |
| IA | 172 | 0 | 172 |
| MN | 178 | 1,800 | 1,978 |

Note: the brief listed MN as 0, but MN already had 178 rows (`mn_mda_spongy_moth_treatments`, source 21) before this harvest.

| source id | source_key | rows | years | acres | notes |
|---|---|---:|---|---:|---|
| 153 | mn_usfs_facts_chem_addl | 1,781 | FY2006-2019 | 96,632.1 | USFS FACTS completed chemical treatments in Minnesota not already staged |
| 154 | mn_doi_fuels_chemical | 19 | FY2022-2026 | 2,661 | NIFC Integrated Interagency Fuels Treatments, Minnesota, USFWS and BIA, chemical/herbicide |

## Minnesota

### Source 153: USFS FACTS additional completed chemical treatments
- Layer: https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0 (pulled with `pull.py`; the service needs HTTP/1.1 with TLS 1.2 from this environment).
- 2,207 MN rows have a method containing "Chemical". Excluded: 409 completed FY2020-2026 method Chemical rows already in `staging.usfs_facts_chem` (matched by FACTS objectid; all 409 staged objectids are still in the live layer), and 17 planned rows with no completion year (8 Chemical, 4 Manual Chemical, 5 Aerial Chemical "Insect Control").
- Added 1,781 rows, 96,632.1 acres:

| FACTS method | Rows |
|---|---:|
| Chemical (FY2006-2019) | 574 |
| Manual Chemical | 407 |
| Mechanical Chemical | 792 |
| Aerial Chemical (FY2009-2011) | 8 |

| Fiscal year completed | Rows |
|---|---:|
| 2006 | 134 |
| 2007 | 890 |
| 2008 | 113 |
| 2009 | 94 |
| 2010 | 77 |
| 2011 | 46 |
| 2012 | 41 |
| 2013 | 39 |
| 2014 | 59 |
| 2015 | 58 |
| 2016 | 56 |
| 2017 | 54 |
| 2018 | 51 |
| 2019 | 69 |

- Activities kept as given: 1,772 "Invasives - Pesticide Application"; 6 "Invasives - Mechanical /Physical" that record sprayer equipment (hand or backpack sprayer, mobile ground sprayer); 3 "Tree Release and Weed" (hack and squirt / NA). The FACTS method is kept in `raw_props.method`.
- Location: 427 rows have coordinates (426 from the FACTS latitude/longitude fields, 1 from the polygon centroid). 1,354 rows have no coordinates and are kept unmapped, as in the earlier OK/WV/TN/AL/AR FACTS additions. County is filled for 517 rows (St. Louis 185, Lake 164, Cook 157, Itasca 11).
- `helicopter` is true for the 15 rows with Aerial sprayer equipment or Aerial Chemical method, false for ground equipment, null for the 1 row with equipment NA.
- Product is not recorded in FACTS, so chemical is "Herbicide / Chemical (USFS FACTS)", the same label as earlier FACTS additions.
- Confidence: high that these are completed chemical treatments recorded by the Forest Service; location confidence is limited because 76% of rows have no coordinates.
- `mn_usfs_facts_chem_addl.csv` sha256 c53b020578778913093360c164d6ae12095603741f669ff5609628b4436528a0.

### Source 154: DOI NIFC fuels treatments, Minnesota
- Layer: https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/Integrated_Interagency_Fuels_Treatments_View/FeatureServer/0
- Filter: State = MN, Agency in (FWS, BIA), and TreatmentCategory = Chemical or TreatmentType in (Chemical, Herbicide). 19 completed polygons: USFWS 14 (Glacial Ridge NWR and regional refuge units), BIA 5 (Midwest Regional Office units, including treatment names "BIL PIIC Invasives removal spraying", "2024 USC Buckthorn Spray", "Prairie Island Spray 2025"). FY2022 1, FY2023 2, FY2024 2, FY2025 2, FY2026 12. 2,661 acres as reported.
- TreatmentType kept as given (Herbicide 16, Chemical 3). The point is the polygon centroid; one multipart polygon (objectid 428790) has a centroid that falls in Pierce County, Wisconsin, so a representative point inside the polygon is used instead (Goodhue County).
- Same pattern as the existing `ia_fws_fuels_chemical`, `ok_doi_fuels_chemical` and `ri_doi_fuels_chemical` sources.
- Confidence: high (federal treatment records with geometry); product not recorded.
- `mn_doi_fuels_chemical.csv` sha256 497610c2e95ba49261850cbdaf656694c2369735128ed2059c213efddee24ca8.

### Checked, not staged
- MN MDA "Gypsy Moth Treatments, Minnesota" (Minnesota Geospatial Commons): 105 polygons, a subset of the 178 spongy moth treatment blocks already staged (source 21).
- MN DNR "DNR Hydrography - Fisheries Reclamation Events": 364 lake polygons flagged as reclaimed, with a count of reclamation applications (1-5) but no dates, products or amounts. Lake-level summary, not dated application records. Not staged.
- MN DNR terrestrial and aquatic invasive species observation layers, listed infested waters, MDA emerald ash borer detections: inventories/observations, not applications.
- MN MDA Agricultural Chemical Incidents: spill/incident reports, not applications.
- Minnesota Geospatial Commons (MDA, DNR, MnDOT, MPCA services) and ArcGIS Online searches for MnDOT, county and park district herbicide/treatment layers found no other public application layer. MnDOT roadside records request mndot-roadside was sent 2026-12-18; MN DNR request mn-dnr-herbicide-records was sent 2026-12-20.
- USFS FACTS: RI, CT and IA have no FACTS rows with a chemical method.

## Oklahoma
Nothing new staged; OK stays at 150.
- USFS FACTS: all 110 completed OK chemical-method rows are already staged (72 as `ok_usfs_facts_chem_fy2010_2019`, 38 as `ok_usfs_facts_chem_completed_pre2020_addl`, matched by objectid). The other 29 OK chemical-method rows are planned (no completion year) and are not staged.
- Oklahoma Forestry Services Treatments layer (295 records): still no chemical treatments (Fire 233, Mechanical 31, none 31).
- DOI NIFC fuels: OK chemical/herbicide rows = 4, already staged as `ok_doi_fuels_chemical`.
- Oklahoma Conservation Commission "Invasive Woody Species Cost Share" (5 polygons) and watersheds (21), "Brush Free Zones (Cedar Removal)": program/cost-share area boundaries, not treatment records.
- ODOT roadside request ok-odot-roadside was sent 2026-12-24; ODAFF request ok-odaff-pesticide-records is drafted.

## Iowa
Nothing new staged; IA stays at 172.
- Iowa DOT `WeedSprayLocations_NonEditable`: layer 0 Spray Locations still 51 (already staged as `ia_dot_weed_spray_locations`); layer 1 Weed Locations 1,923 is a weed-patch inventory (documented in `../mi-pa-ia-area-audit-harvest/`), not applications.
- Johnson County Hoover Trail Herbicide Areas layer 1 still 102 (already staged).
- DOI NIFC fuels: IA chemical rows = 15, already staged as `ia_fws_fuels_chemical`.
- Iowa DNR aquatic chemical treatments (4) unchanged.
- Monitoring (monitoring results, not applications; for the later monitoring table): Iowa DNR `21IOWA_WQX` and legacy `21IOWA`, USGS `USGS-IA`, Iowa State `IOWAST_WQX`, Northeast Iowa RC&D and IIHR/CHEEC summaries are catalogued in `../iowa-dnr-water-pesticides/`, `../iowa-usgs-wqp-river-pesticides/` and `../mi-pa-ia-area-audit-harvest/`.

## Rhode Island
Nothing new staged; RI stays at 31.
- Earlier checks (`../ri-ct-application-harvest/`) found no new public RI application dataset; rechecked ArcGIS Online and the RIGIS organisation: RI Forest Health Works Project points are rapid inventories of invasive plants (inventory, not applications); RI aquatic invasive species layers are observations.
- DOI NIFC fuels: RI herbicide rows = 1, already staged as `ri_doi_fuels_chemical`.
- Barrington (14 herbicide-combination rows) and Charlestown (3 mosquito/tick events) files in `../barrington-ri/` and `../charlestown-ri/` came from town APRA records requests, not open downloads, so they are outside this open-data harvest and were not staged here.
- Monitoring: Newport County WQP pesticide results are catalogued in `../ri-newport-water-pesticides/` (monitoring, not applications).

## Connecticut
Nothing new staged; CT stays at 45.
- CT DEEP ArcGIS organisation: `Aquatic_Pesticide_Review_Waterbody` is a review layer, not permits or applications; phragmites layers are distribution maps. `data.ct.gov` has no pesticide application dataset (see `../ct-deep-pesticide-permits/`).
- USACE New England hydrilla demonstration sites: still 8 proposed polygons (already staged as `ct_usace_hydrilla_treatments`).
- Old Saybrook phragmites web map: 7 "Treated 2011" sites of type "Spray/Mow", spray vs mow not distinguishable; not staged (as before).
- Westport CT DEEP aquatic pesticide permits (37) are permits, already staged and labelled as permits.

## Records-request candidates
- Most state and local candidates for these five states already have requests sent or drafted (see `data/records_requests.json`). Possible additions: Metropolitan Mosquito Control District (MN) treatment records; MN DNR fisheries lake reclamation treatment history (dates, chemical, amounts); Iowa county weed commissioners' roadside spray records; Oklahoma Conservation Commission invasive woody species cost-share treatment records.

## Files
- `mn_usfs_facts_chem_addl.csv`, `mn_doi_fuels_chemical.csv`: staged rows as inserted.
- `pull.py` (FACTS pull), `build_mn_rows.py`, `build_mn_nifc.py`, `shp_poly.py`, `render_mn_map.py`. The renderer needs `counties_cb/` (Census cb_2023_us_county_20m), a `glyph_mn.json` of MN county glyphosate sums from `staging.us_county_estimates`, and point files built from the staged rows.
