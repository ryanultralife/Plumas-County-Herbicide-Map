# GEAA Edwards Aquifer county-by-year table

Prepared for the Greater Edwards Aquifer Alliance (GEAA). Data only. Built 2026-12-23 from
Supabase project `aykhwsermojstiyrfcnv` (schema `staging`) and the official USGS files listed below.

## Files

- `geaa_edwards_aquifer_county_year.csv`: one row per county and year, 16 counties x 1992-2019 = 448 rows.
- `counties_zones.csv`: the county list with the zone(s) each county falls in and approximate overlap acres.

## County list and how it was chosen

The repo has no Edwards zone boundaries. The TCEQ Edwards Aquifer regulatory-zone service
(https://gisweb.tceq.texas.gov/arcgis/rest/services/Public/EdwardsAquifer/MapServer, layer 0 "Edwards Aquifer";
TCEQ open data item https://www.arcgis.com/home/item.html?id=f4892e5b45a84764bfbb6b139872aaf2) returned
HTTP 522 on 2026-12-23. The zone polygons were therefore taken from two public copies of the same TCEQ
30 TAC Chapter 213 layer ("Edwards Aquifer Protection Program, Chapter 213 Rules - Recharge Zone,
Transition Zone, Contributing Zone, and Contributing Zone Within the Transition Zone"). Both copies
have the same 24 polygons and gave identical county overlaps:

- TxDOT Water Resources Companion, layer 8 "Edwards Aquifer Recharge, Contributing, and Transition Zones":
  https://services.arcgis.com/KTcxiTD9dsQw4r7Z/arcgis/rest/services/WatersHandbook/FeatureServer/8
- Hays County GIS, "Edwards_Aquifer" (its description points to TCEQ open data):
  https://services5.arcgis.com/bVphnK8rPe5MHUSr/arcgis/rest/services/Edwards_Aquifer/FeatureServer/0
- TCEQ metadata listing the Chapter 213 quadrangles and counties:
  https://www.tceq.texas.gov/gis/metadata/edwards_met.html

The zones were overlaid on TxDOT Texas county boundaries
(https://services.arcgis.com/KTcxiTD9dsQw4r7Z/arcgis/rest/services/Texas_County_Boundaries/FeatureServer/0)
in NAD83 Texas Centric Albers (EPSG:3083). Overlap acres are approximate and only describe which zones touch each county.

The TCEQ Chapter 213 regulatory zones touch 11 counties: Bandera, Bexar, Burnet, Comal, Hays, Kendall,
Kinney, Medina, Travis, Uvalde and Williamson. Bandera (57.3 ac), Burnet (315.1 ac) and Kendall
(6.8 ac recharge, 5.5 ac contributing) hold only small edge areas. Bell County touches the TCEQ
recharge zone by about 0.2 ac, which is treated as a boundary sliver, so Bell is not included.

The Edwards Aquifer Authority publishes a wider zone map that includes the contributing zone of the
southern segment beyond the TCEQ regulatory area:
https://services2.arcgis.com/p0kPTvyvhLmiT5Ha/arcgis/rest/services/Edwards_Aquifer_Zones/FeatureServer/52
On that map, Blanco, Edwards, Gillespie, Kerr and Real counties lie in the southern contributing zone,
and Kerr, Bandera, Real and Edwards were named for this table. They are included and flagged
`in_tceq_213_regulatory_zones = no` in `counties_zones.csv`.

The EAA northern-segment contributing zone also reaches Lampasas, Mills, Hamilton and Coryell, and the
northern recharge zone reaches Bell. Those counties are outside the TCEQ Chapter 213 area and were not
requested, so they are not in this table.

| County | TCEQ 30 TAC 213 zones | EAA zones |
|---|---|---|
| Bandera | Contributing (57.3 ac edge) | Contributing (Southern) |
| Bexar | Recharge, Contributing, Transition, Contributing within Transition | Recharge and Contributing (Southern) |
| Blanco | none | Contributing (Southern) |
| Burnet | Contributing (315.1 ac edge) | Contributing (Northern) |
| Comal | Recharge, Contributing, Transition, Contributing within Transition | Recharge and Contributing (Southern) |
| Edwards | none | Contributing (Southern) |
| Gillespie | none | Contributing (Southern) |
| Hays | Recharge, Contributing, Transition, Contributing within Transition | Recharge and Contributing (Southern and Barton Springs) |
| Kendall | Recharge (6.8 ac), Contributing (5.5 ac) edges | Contributing (Southern), Recharge (Southern) 6.8 ac |
| Kerr | none | Contributing (Southern) |
| Kinney | Recharge, Contributing | Recharge and Contributing (Southern) |
| Medina | Recharge, Contributing, Transition | Recharge and Contributing (Southern) |
| Real | none | Contributing (Southern) |
| Travis | Recharge, Contributing, Transition, Contributing within Transition | Recharge and Contributing (Northern and Barton Springs) |
| Uvalde | Recharge, Contributing | Recharge and Contributing (Southern) |
| Williamson | Recharge, Contributing, Transition | Recharge and Contributing (Northern) |

## Columns in geaa_edwards_aquifer_county_year.csv

- `county`, `county_fips`: county name and 5-digit FIPS code.
- `year`: calendar year for USGS; for staged sources, the year or fiscal year stored in staging.
- `tceq_213_zones`, `eaa_zones_recharge_contributing`: zones touching the county, with approximate overlap acres. Repeated on each yearly row.
- `usgs_glyphosate_epest_low_kg`, `usgs_glyphosate_epest_high_kg`: USGS Pesticide National Synthesis Project county-level estimated agricultural use of glyphosate, EPest-low and EPest-high, in kilograms, copied exactly as published.
- `usgs_estimate_status`: `final` for 1992-2017, `preliminary` for 2018-2019 (USGS labels 2018 and 2019 preliminary).
- `usgs_source_key`, `usgs_source_url`: the file or data release the row came from.
- `tx_doi_fuels_chemical_records`, `tx_doi_fuels_chemical_acres`, `tx_doi_fuels_chemical_lbs`: DOI chemical and herbicide fuels treatments staged as `tx_doi_fuels_chemical`. County was assigned by point-in-polygon from the staged coordinates, because staging stores no county for this source. Pounds are not published by this source, so the pounds column is empty.
- `tx_usfs_facts_chem_fy2010_2019_records`, `_acres`: USFS FACTS Texas historical chemical treatments.
- `usfs_facts_chem_fy2020_2027_records`, `_acres`: USFS FACTS national chemical treatments, Texas rows.
- `other_staged_tx_sources_records`: reserved for other staged Texas sources; empty throughout (see below).
- `staged_sources_with_records`: staged source keys with records in that county and year.
- `source_urls`: URLs for every source that has a value in the row.

## USGS sources

- 1992-2012, one file per year: https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/PesticideUseEstimates/EPest.county.estimates.1992.txt through .../EPest.county.estimates.2012.txt (index: https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/)
- 2013-2017 (v2.0): https://www.sciencebase.gov/catalog/item/5e95c12282ce172707f2524e (file EPest_county_estimates_2013_2017_v2.txt), doi:10.5066/P9F2SRYH
- 2018 preliminary: https://www.sciencebase.gov/catalog/item/6081a706d34e8564d686618e (file EPest_county_estimates_2018.txt), doi:10.5066/P920L09S
- 2019 preliminary: https://www.sciencebase.gov/catalog/item/6081a924d34e8564d68661a1 (file EPest_county_estimates_2019.txt), doi:10.5066/P9EDTHQL

Every one of the 16 counties has both an EPest-low and an EPest-high glyphosate value in every year
1992-2019, so no USGS cell is empty. USGS publishes no county-level estimates after 2019, so the table
stops at 2019. The 2013-2019 values were checked against `staging.us_county_estimates`
(sources `usgs_pnsp_2013_2017`, `usgs_pnsp_2018`, `usgs_pnsp_2019`): all 112 county-year pairs match
exactly. Nothing was added to staging.

## Other staged Texas sources

| source_key | staging table | rows | county placement | result for these counties |
|---|---|---|---|---|
| tx_doi_fuels_chemical | staging.state_records | 61 | by coordinates | 2 records in Bexar (San Antonio Missions National Historic Park, NPS): 2005, 27 ac; 2006, 30 ac |
| tx_usfs_facts_chem_fy2010_2019 | staging.state_records | 127 | county field, checked by coordinates | none in these counties (east Texas, Wise, Dallam; 23 rows have no county and no location, and 2 Sabine County rows have no location) |
| usfs_facts_chem_fy2020_2027 | staging.usfs_facts_chem | 10 Texas rows | county_name in raw_props | none in these counties (Angelina, Houston, Montgomery, Shelby, Trinity) |
| tx_tpwd_approved_aquatic_proposals | staging.state_records | 162 | no county or coordinates | cannot be placed by county; approved proposals, not completed treatments |
| tx_harris_county_mvcd_ulv_2026 | staging.state_records | 187 | Harris | outside these counties |
| tx_tyler_herbicide_spray_areas_2023 | staging.state_records | 148 | Smith | outside these counties |

Source URLs:
- tx_doi_fuels_chemical: https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/Integrated_Interagency_Fuels_Treatments_View/FeatureServer/0
- tx_usfs_facts_chem_fy2010_2019 and usfs_facts_chem_fy2020_2027: https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0
- tx_tpwd_approved_aquatic_proposals: https://tpwd.texas.gov/landwater/water/environconcerns/nuisance_plants/treat_proposals.phtml
- tx_harris_county_mvcd_ulv_2026: https://www.gis.hctx.net/arcgis/rest/services/HCPHES/MVCD_Proposed_And_Cumulative_ULV_Treatments_Public_MapService_06262018_01/MapServer/1
- tx_tyler_herbicide_spray_areas_2023: https://services5.arcgis.com/RmXXW3PwBZGOxlSe/ArcGIS/rest/services/Herbicide_Spray_Area_2023/FeatureServer/0

No TxDOT herbicide source is staged for Texas.

## Empty cells

An empty cell means no value is available or no staged record exists for that county and year. It does
not mean zero. No cell in the file contains 0.

## Confidence and caveats

- USGS EPest figures are modeled estimates of agricultural pesticide use by county, built from farm
  surveys and crop acreage. They are not measured applications, do not include non-agricultural use
  (rights-of-way, lawns, aquatic treatments), and cover the whole county, not only the part inside an
  aquifer zone. EPest-low and EPest-high are two estimation methods, not a confidence interval in the
  statistical sense. 2018 and 2019 are preliminary.
- The staged DOI and USFS records are completed treatment records with acres, not pounds. They cover
  only federal lands.
- Zone overlaps are approximate and depend on the boundary copies used.
- No private names are included.
