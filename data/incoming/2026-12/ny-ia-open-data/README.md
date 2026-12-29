# New York and Iowa open spray data (staged)

Public, downloadable data only (no sign-in, no records request). Writes are limited to `staging.sources` and `staging.state_records`. Nothing was loaded into `public.applications`, `staging.us_map_agg` or `staging.water_monitoring_results`. The root `index.html`, `states/index.html`, `CELLS_KEY`, `data/records_requests.json`, the New York and Iowa state pages and `states/maps/ny.png` and `states/maps/ia.png` are unchanged. Raw downloads are not committed.

## Staging summary

| State | staging.state_records before | added | after |
|---|---:|---:|---:|
| NY | 189 | 117 | 306 |
| IA | 173 | 739 | 912 |

| source id | source_key | rows | years | notes |
|---|---|---:|---|---|
| 182 | ny_usfs_facts_chem_completed_pre2020 | 117 | FY2010-2019 | USFS FACTS completed chemical invasive-plant treatments, Finger Lakes National Forest |
| 183 | ia_franklin_county_vegetation_management_spray_points | 739 | 2020-2021 | Franklin County, IA Vegetation Management Program roadside chemical spray points |

Inserts are insert-only and skip a row when the same `source_key` and `record_id` already exist. Re-running the batches left the counts unchanged.

## 1. New York: USFS FACTS completed chemical treatments, FY2010-2019

- **Publisher:** USDA Forest Service, Enterprise Data Warehouse, FACTS Common Attributes.
- **Layer:** https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0
- **Filter:** `state_abbr = NY`, completed (`fiscal_year_completed` not null and < 2020), method in (Chemical, Manual Chemical).
- **Rows:** 117. Chemical 116, Manual Chemical 1. All are "Invasives - Pesticide Application", `admin_forest` 20 (Finger Lakes National Forest). Equipment: mobile ground sprayer 54, backpack sprayer 51, hand sprayer 7, cut and daub 2, injector 2, hand spreader 1.
- **Years:** FY2010 11, FY2011 15, FY2012 22, FY2013 7, FY2014 10, FY2015 14, FY2016 21, FY2017 9, FY2018 6, FY2019 2.
- **Overlap:** the 7 completed NY FACTS rows for FY2020-2024 are already in `staging.usfs_facts_chem`. None of their objectids are in these 117.
- **Coordinates:** 115 geolocated. Objectid 3460620 has the placeholder coordinate 45.0, -77.0, and objectid 3600890 has no coordinates. Both are stored with null latitude and longitude.
- County: Schuyler 68, Seneca 48, none 1.
- File: `ny-usfs-facts-chemical-completed-pre2020.csv`, 117 rows. SHA256 `751433a61fa3efa3bc987ea44ee7b995584f9aa3dadb2aa7187fee3113817403`.
- Free-text remarks are not copied. Some remarks contain staff initials or names.

### Acres

The 7,221.0 figure is the sum of `nbr_units_accomplished` (unit of measure ACRES) over the 117 rows. It is **not** presented as treated acres, and `acres` is left empty on all 117 staged rows. The reported value is kept in `raw_props.reported_acres_accomplished`, with `raw_props.acres_basis` = "FACTS acres accomplished, reported value; not included in treated-acre totals".

What the check found:

- **Documentation.** The Forest Service invasive-species data protocols (2014) define Acres Accomplished as "the number of acres that were actually treated", and say that for pesticide applications it equals the sum of Application Area, "the actual extent in acres of the pesticide application". So the field is defined as treated acres, not as gross unit acres. The same protocols say a treatment polygon is the site within which the activity was recorded, and that the polygon area should not exceed three times the acres accomplished.
- **Reported acres versus the unit.** `site_nbr_of_units` sums to 10,692.4 over the 117 rows. On 100 rows the accomplished acres are smaller than the site units, on 16 they are equal, and on 1 they are larger (objectid 6513425: 193.8 accomplished, 187.0 site units). The median ratio of accomplished acres to site units is 0.843.
- **Polygon acres.** 92 rows have polygon geometry and 25 do not. Where a polygon exists, its area computed in EPSG:5070 matches `gis_acres`, and `gis_acres` matches the site units. The 25 rows without geometry are mostly FY2010-2011 pasture units.
- **Distinct units and repeat passes.** The 117 rows cover 93 activity subunits (`suid`) and 47 `facts_id` sites. 24 rows are repeats of a subunit already counted. Six subunit-year combinations have more than one row. The polygons of a repeated subunit are identical.
- **Unique footprint.** The union of the 92 mapped polygons is 4,645.61 acres. The sum of those polygon acres is 7,528.35, so mapped subunits overlap one another. The sum of one `gis_acres` per mapped subunit is 5,640.75. These are polygon areas, not treated acres, and they do not cover the 25 rows without geometry.
- **Remarks in the source** (not copied) show that accomplished acres were sometimes capped at the treatment-area polygon, and that some later treatments in the same year were not entered so that acres would not be double counted. One remark says the contractor log listed 95.5 acres treated and 84.8 was entered, the size of the pasture.

Conclusion: the field is defined as acres actually treated, and on most of these rows it is smaller than the mapped unit, so it is not simply gross unit acres. The 7,221.0 sum still counts repeat treatments of the same subunits across years, and some values were limited by the unit polygon. It is therefore kept as the reported FACTS acres accomplished and left out of treated-acre totals. No treated-acre figure is estimated.

Earlier FACTS loads in this repository stored `nbr_units_accomplished` in `acres` and described the sum as acres, without calling it treated acres. This load departs from that storage so the reported value cannot be summed as treated acres.

## 2. Iowa: Franklin County Vegetation Management Program spray points

### Publisher

The layers are published by Franklin County, Iowa.

- The ArcGIS Online organization `vkK9gWXr5NOvX1LA` is named "Franklin County, Iowa", url key `franklin-ia`. Its description calls it the official government home page of Franklin County, IA and links the GIS Department at co.franklin.ia.us and http://co.franklin.ia.us/.
- Vegetation Points 2020 (item 9738bdcf5289445a8fd6e18561c3f592) and Vegetation Points 2021 (item c2697c15b6f34775b85a552259ed6d7f) are in that organization. Both are described as locations sprayed with chemical by a contractor for the Vegetation Management Program season, and tagged Franklin County, IA.
- The organization's hub site "Vegetation Management Center" (https://vegetation-management-program-franklin-ia.hub.arcgis.com) describes a collaboration among Franklin County, IA departments, including no-spray and vegetation management areas.

### Layers

- 2020: https://services7.arcgis.com/vkK9gWXr5NOvX1LA/arcgis/rest/services/Vegetation_Points_2020/FeatureServer/0 — 484 points, 2020-06-11 to 2020-09-01.
- 2021: https://services7.arcgis.com/vkK9gWXr5NOvX1LA/arcgis/rest/services/Vegetation_Points_2021/FeatureServer/0 — 295 points, 2021-04-24 to 2021-09-01, plus 1 undated point.
- No product, rate, quantity or acres are recorded. `chem_name`, `chem_rate` and `chem_qty` are empty on every 2021 row, and the 2020 layer has no chemical fields.

### Rows kept

- 739 points: 477 from 2020 and 262 from 2021.
- File: `ia-franklin-county-vegetation-management-spray-points.csv`. SHA256 `4f7755262ea78c2e19fa116270477fb83733de73c552aaa8d5deacba915bc2e3`.
- Excluded rows are listed by layer year, FID and reason in `ia-franklin-county-excluded.csv`.
- Confidence: medium-high that these are chemical spray locations, because the publisher describes the layers as locations sprayed with chemical and the kept rows are marked Sprayed_Spot or Sprayed_Area. No product is recorded.

### Exclusions

- 2020: 4 points with `done` = No (FID 10, 11, 19, 21).
- 2021: all 33 Bare_Ground points. 30 are marked `Chem_yes_n` = no, and 3 have the chemical flag blank. None is marked chemical.
- The one undated 2021 point (FID 32) is a Bare_Ground point marked `Chem_yes_n` = no, so it is excluded with the bare-ground rows. No kept row lacks a date.
- 3 true duplicates among the 12 same-coordinate pairs: 2020 FID 227 (duplicate of 226), 247 (duplicate of 246) and 251 (duplicate of 250). Each pair has the same coordinates, date and attributes apart from record ids and editor fields. The lower FID is kept.

### Same-coordinate pairs kept

Nine pairs share coordinates but are not true duplicates, and both points are kept:

- Different target plants, same date: FID 201 and 202; FID 203 and 204.
- Different dates: FID 305 and 306; FID 325 and 326; FID 335 and 372; FID 476 and 477.
- Same date, different road name: FID 337 and 338 (road and tree species differ); FID 363 and 364; FID 472 and 473.

### Dates

Every `date_start` value is midnight UTC. Reading those values in Central Time moves every date back one day. The stored date is the UTC calendar date, which keeps the source day. Kept dates run from 2020-06-11 to 2021-09-01.

### Completion flag

On the 2020 layer, `done` is Yes on 91 points, No on 4 and blank on 389. Of the 477 kept 2020 points, 387 have a blank flag and 90 are Yes. The blank flag is listed under Questions for the source.

### Not copied

Worker names, creator and editor fields, ArcGIS usernames and free-text notes are not in the public files. Road names are kept as the location.

## No-spray areas, kept as reference

- Source: https://services7.arcgis.com/vkK9gWXr5NOvX1LA/arcgis/rest/services/AGOL_Vegetation_Management_Program_Polygons_Public_View/FeatureServer/0. The No Spray Areas view is the same 99 polygons.
- 99 polygons: 97 with work type "No - Spray" and 2 with work type "Seeding - New". They are areas in the Vegetation Management Program that are not spray applications.
- These polygons can mark individual households. They are not loaded into `staging.state_records`. No existing private staging table is a fit for non-application reference polygons, so they are kept aside outside this repository. This repository gives only the count, the source link and this description. No geometry, names, addresses or notes are included.

## Catalogued, not loaded

- **Connecticut.** CT DEEP annual summaries of aquatic pesticide use, 2011-2013: https://portal.ct.gov/DEEP/Pesticides/Annual-Summaries---Pesticide-Use-for-Aquatic-Applications-and-Mosquito-Control. Statewide and by-town tables of quantity permitted and quantity applied, by product and year. They are annual summaries, not application records, and are not loaded.
- **Oklahoma, Lawton.** The Lawton Vector Control grid Notes field lists historical "Previously sprayed on" dates. The 36 completed grids are already staged as `ok_lawton_vector_control_ulv`. The historical dates are held: many date tokens are malformed, and the notes give no product or amount.
- **New York iMapInvasives treatment areas.** 25,019 treatment polygons with jurisdiction New York have no treatment method, product or amount, and the set mixes methods. They are not loaded. ny-dec-pesticide-records (W178010-122126) is still open. This gap may be raised under that request if DEC's response does not cover it.

## Questions for the source

Franklin County, Iowa Vegetation Management Program. Dataset: Vegetation Points 2020. URL: https://services7.arcgis.com/vkK9gWXr5NOvX1LA/arcgis/rest/services/Vegetation_Points_2020/FeatureServer/0. There is no records-request tracker id for Franklin County, Iowa. The earlier open-data question without a tracker id (Great Smoky Mountains National Park historic hemlock treatment locations) identified the dataset by title, URL and published contact, and this entry follows that.

1. In Vegetation Points 2020, the completion flag `done` is blank on 389 of 484 points (Yes 91, No 4). The 4 points marked No are not loaded. Likely explanation: the flag was not filled in for most 2020 points, and the layer description says these are locations sprayed with chemical by a contractor. Does a blank `done` mean the location was sprayed?

## Files

- `ny-usfs-facts-chemical-completed-pre2020.csv`: staged New York rows.
- `ia-franklin-county-vegetation-management-spray-points.csv`: staged Iowa rows.
- `ia-franklin-county-excluded.csv`: Iowa points not loaded, with the reason.
- `build_rows.py`: builds the CSVs from the raw pulls.
