# Nationwide agency universe for yearly records requests

Data: `data/agency_universe.json`. Built 2026-12-22. Scope: 50 states and DC.

## Why

SprayMap aims to cover every public agency in the country that holds herbicide or pesticide application records, and to re-request updated records from each one every year. This census sizes that universe so the daily records-request floor can be set from counted numbers.

## Tiers

| Tier | What it adds | Total |
|---|---|---|
| Core | State agencies (roster of 5 per state, raised where the tracker shows more), state DOT districts where sourced, all counties, municipalities of 10,000+ people, vegetation-managing special districts, federal land units | 19,610 |
| Expanded | Core + municipalities under 10,000, townships, conservation districts, public university campuses, highway/port/electric/transit special districts | 59,857 |
| Maximal | Expanded + all school districts (independent and dependent) | 73,281 |

## Counts by type (national)

| Type | Universe | In tracker | Sent or answered |
|---|---|---|---|
| state_agency | 267 | 200 | 164 |
| state_dot_district | 193 | 12 | 12 |
| county | 3,032 | 248 | 210 |
| municipality_all | 19,490 | 467 | 330 |
| municipality_10k | 3,150 | see municipality_all |  |
| township | 16,214 | 0 | 0 |
| special_district_vegetation | 11,284 | 109 | 105 |
| special_district_transport_utility | 1,851 | 0 | 0 |
| conservation_district | 2,562 | 10 | 10 |
| public_university_campus | 3,280 | 0 | 0 |
| school_district | 13,424 | 2 | 2 |
| federal_usfs_ranger_district | 502 | 1 | 1 |
| federal_blm_field_office | 124 | 3 | 3 |
| federal_nps_unit | 414 | 1 | 1 |
| federal_fws_refuge_wmd | 588 | 0 | 0 |
| federal_usace_district | 38 | 3 | 3 |
| federal_bor_area_office | 18 | 0 | 0 |
| federal_total | 1,684 | 8 | n/a |

## Sources and method

- **state_agency** (roster (estimate of the minimum), adjusted upward from data/records_requests.json): Defined roster of 5 state agencies per state (pesticide/agriculture lead, transportation HQ, natural resources/forestry/parks, environmental/water quality, fish and wildlife); raised to the number of distinct state agencies already in the tracker where that is higher
- **state_dot_district** (counted where sourced; partial): State DOT GIS district/region/division boundary layers on ArcGIS (24 states sourced); 0 means not sourced, not that the state has no districts <https://www.arcgis.com/home/search.html?q=DOT%20districts>
- **county** (counted): U.S. Census Bureau, 2022 Census of Governments, Government Units list, General Purpose tab, UNIT_TYPE 1 - COUNTY (City and County of Honolulu counted as a county) <https://www2.census.gov/programs-surveys/gus/datasets/2022/govt_units_2022.ZIP>
- **municipality_all** (counted): U.S. Census Bureau, 2022 Census of Governments, Government Units list, General Purpose tab, UNIT_TYPE 2 - MUNICIPAL (Honolulu moved to county) <https://www2.census.gov/programs-surveys/gus/datasets/2022/govt_units_2022.ZIP>
- **municipality_10k** (counted): Same Census list, municipalities with POPULATION >= 10,000 (2021 estimates in the file) <https://www2.census.gov/programs-surveys/gus/datasets/2022/govt_units_2022.ZIP>
- **township** (counted): U.S. Census Bureau, 2022 Census of Governments, Government Units list, General Purpose tab, UNIT_TYPE 3 - TOWNSHIP (all townships; road-maintaining subset not identifiable in the source) <https://www2.census.gov/programs-surveys/gus/datasets/2022/govt_units_2022.ZIP>
- **special_district_vegetation** (counted): U.S. Census Bureau, 2022 Census of Governments, Special District tab: functions 51 drainage, 59 other natural resources, 61 parks and recreation, 63 flood control, 64 irrigation, 86 reclamation, 91 water supply, 97 natural resources and water supply, 98 sewerage and water supply, plus mosquito/vector/weed/pest districts identified by name in other functions <https://www2.census.gov/programs-surveys/gus/datasets/2022/govt_units_2022.ZIP>
- **special_district_transport_utility** (counted): Same Census tab: functions 44 highways, 45 toll highways, 87 ports, 92 electric power utility, 94 public mass transit <https://www2.census.gov/programs-surveys/gus/datasets/2022/govt_units_2022.ZIP>
- **conservation_district** (counted): Same Census tab: function 88 soil and water conservation, plus Nebraska Natural Resources Districts classed under functions 59/99 (NACD describes nearly 3,000 conservation districts nationally) <https://www2.census.gov/programs-surveys/gus/datasets/2022/govt_units_2022.ZIP>
- **public_university_campus** (counted): IPEDS 2022 directory via Urban Institute Education Data API: active, degree-granting, public sectors 1, 2, 4, 5 (campuses, not systems) <https://educationdata.urban.org/api/v1/college-university/ipeds/directory/2022/>
- **school_district** (counted): U.S. Census Bureau, 2022 Census of Governments: School District tab (excluding post-secondary and non-operating) plus DEP School Dist tab (dependent school systems) <https://www2.census.gov/programs-surveys/gus/datasets/2022/govt_units_2022.ZIP>
- **federal_usfs_ranger_district** (counted): USDA Forest Service EDW Ranger District Boundaries, national extent; state assigned by representative point against Census cartographic state boundaries <https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_RangerDistricts_01/MapServer/0>
- **federal_blm_field_office** (counted): BLM National Administrative Unit Boundaries, field office layer (BLM_ORG_TYPE Field); the Eastern States Office is not counted as a field office <https://gis.blm.gov/arcgis/rest/services/admin_boundaries/BLM_Natl_AdminUnit/MapServer/3>
- **federal_nps_unit** (counted): NPS Land Resources Division boundary service, Status = Official; multi-state units assigned to the first listed state <https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/NPS_Land_Resources_Division_Boundary_and_Tract_Data_Service/FeatureServer/2>
- **federal_fws_refuge_wmd** (counted): USFWS FWS Approved boundaries, RSL_TYPE NWR or WMD; state assigned by representative point. Many refuges are managed as complexes, so request count may be lower <https://services.arcgis.com/QVENGdaPbd4LUkLV/arcgis/rest/services/FWSApproved_Authoritative/FeatureServer/0>
- **federal_usace_district** (counted): USACE civil works districts layer (39 districts incl. Caribbean/Puerto Rico, excluded); assigned to headquarters state <https://services7.arcgis.com/n1YM8pTrFmm7L4hs/arcgis/rest/services/usace_cw_districts/FeatureServer/0>
- **federal_bor_area_office** (counted): Bureau of Reclamation area office list (19 offices) on usbr.gov; assigned to headquarters state <https://www.usbr.gov/lc/>
- NACD describes nearly 3,000 conservation districts nationally: <https://www.nacdnet.org/about-nacd/about-districts/>
- Bureau of Reclamation area offices: <https://www.usbr.gov/lc/> (lists all 19 area offices), <https://www.usbr.gov/gp/area_offices.html>
- State boundaries for point-in-state assignment: Census cartographic boundary file <https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_state_20m.zip>

Notes and limits:
- The state-agency count is a roster, not a census: 5 per state (pesticide/agriculture lead, transportation headquarters, natural resources/forestry/parks, environmental/water quality, fish and wildlife). Where the tracker already holds more distinct state agencies for a state, the count is raised to that number.
- State DOT districts were counted from state DOT GIS layers for 24 states (193 districts). The other 27 states and DC are recorded as 0 because they were not sourced, so the DOT-district total is a lower bound. Connecticut is counted by its 4 maintenance districts.
- Municipalities: the core cutoff is 10,000 residents. `municipality_all` gives the count with no cutoff. City and County of Honolulu is counted as a county.
- Townships: all 16,214 Census townships are counted. The source does not say which ones maintain roads.
- Special districts: Census function codes stand in for "manages vegetation". Some water, sewer and park districts may do little spraying, and some districts in other functions may spray.
- Federal units: USFS is counted by ranger district (502 in the 50 states; 1 more in Puerto Rico excluded). FWS counts refuges and wetland management districts (588); many are run as complexes, so fewer requests may be needed. Federal requests are often filed with a regional or state office that covers many units.
- Public universities are counted by IPEDS campus (3,280), not by system.

## Tracker comparison

`data/records_requests.json` has 1,151 rows, which group into 1,056 distinct agencies. 841 have been sent or answered; 215 are drafted but not yet sent. Rows were grouped into distinct agencies (same agency or same county government counted once), assigned a state from the id prefix, agency or county text (early rows without a state are California), and an agency type by name rules with manual fixes.

**Fee-deferred: 19 agencies.** Agencies that quoted, required or estimated a fee, deposit or paid media for the records, or where a fee decision is pending. Parked for later; excluded from the yearly re-ask pool. Rate notices and fee schedules without an amount are not counted. Tracker ids: `al-aldot-roadside`, `atlanta-ga-city-herbicide`, `co-arapahoe-county-herbicide`, `fid-canal-herbicide`, `fl-lee-county-hyacinth-control-herbicide`, `ga-gda-pesticide-records`, `hi-honolulu-dpr-parks-herbicide`, `la-ldaf-pesticide-records`, `la-st-tammany-parish-herbicide`, `md-mda-pesticide-regulation-alt`, `me-brunswick-town-herbicide`, `mo-chesterfield-city-herbicide`, `mo-clay-county-herbicide`, `nd-bismarck-parks-district-herbicide`, `nd-williston-city-herbicide`, `ri-providence-water-herbicide`, `sd-aberdeen-city-herbicide`, `trpa`, `vtrans-roadside`.

## Daily rates

Remaining counts agencies not yet sent, including drafted rows. The yearly re-ask pool is the tier total minus fee-deferred agencies. Combined = first-pass rate to finish by the target date + yearly re-ask load.

| Tier | Universe | In tracker | Sent | Remaining to send | Yearly re-ask per day (per weekday) | Finish by Mar 31, 2027 | Finish by Jun 30, 2027 | Finish by Dec 31, 2027 |
|---|---|---|---|---|---|---|---|---|
| core | 19,610 | 1,056 | 841 | 18,769 | 53.7 (75.3) | 243.3 -> **245** | 152.5 -> **155** | 103.9 -> **105** |
| expanded | 59,857 | 1,056 | 841 | 59,016 | 163.9 (230.1) | 760.1 -> **765** | 474.6 -> **475** | 321.7 -> **325** |
| maximal | 73,281 | 1,056 | 841 | 72,440 | 200.7 (281.8) | 932.4 -> **935** | 582.0 -> **585** | 394.4 -> **395** |

Daily rates start the day after 2026-12-22. Re-asks are best timed January-March, after spray seasons close and the year's records are complete; the yearly load can be concentrated in those months instead of spread evenly. Recommended floor = first-pass rate to finish by the target date + yearly re-ask load, rounded up to the next 5.

## Top 10 states by remaining gap

- core: IL 1,801, CA 1,481, TX 1,341, NM 781, PA 695, MO 678, WA 621, CO 592, KS 571, OR 507
- expanded: IL 4,604, PA 3,399, MN 3,016, OH 2,825, TX 2,771, KS 2,596, MO 2,499, WI 2,297, CA 2,180, ND 2,141
- maximal: IL 5,455, PA 3,898, TX 3,800, OH 3,483, MN 3,344, CA 3,159, MO 3,017, KS 2,882, WI 2,721, MI 2,656

## Always learning

The universe keeps growing. **Every records run appends newly found agencies** that are not already counted to the `discovered` list in `data/agency_universe.json`, with `source` and `found_on`, and updates the matching state x type count when the agency falls outside the counted universe. Each entry follows `discovered_schema`. When rates are recomputed, discovered agencies are added to the tier totals. Agencies that start charging fees are marked `fee_deferred: true` and parked.
