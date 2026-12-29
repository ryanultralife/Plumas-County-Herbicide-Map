# Minnesota Cedar River headwaters and Houston Buffalo Bayou / Addicks / Barker monitoring catalogue

**Monitoring data, not applications. Nothing staged. No monitoring table built or loaded.** Counts below are catalogue figures for the future water-monitoring table. Water monitoring never counts in spray totals.

Regenerate with `python3 summarize_mn_houston_monitoring.py` (downloads from the Water Quality Portal and the Harris County Flood Control District watershed layer).

Herbicide results are a fixed list of herbicide characteristic names (parent herbicides and degradates) in the script, so herbicide counts are approximate. "Pesticide results" are rows the Water Quality Portal returns for `characteristicType=Organics, Pesticide`, excluding dioxins, furans and PCBs, which that group also contains.

## 1. Minnesota: Cedar River headwaters, Dodge County

Catalogue: `mn_cedar_headwaters_monitoring_catalogue.csv`. Sites: `monitoring_sites.csv`.

Dodge County Cedar headwater sites are the surface-water stations in Dodge County (county FIPS 039) in HUC 07080201 (Upper Cedar).

| Source | Stations in area | Stations with any results | All results (any analyte) | Pesticide results | Herbicide results | Dates |
|---|---:|---:|---:|---:|---:|---|
| MPCA ambient surface water `MNPCA` | 21 | 20 | 4,798 | 0 | 0 | all results 1980-07-23 to 2025-10-22 |
| USGS Minnesota `USGS-MN` | 1 (USGS-05455900, Cedar River near Blooming Prairie) | 0 | 0 | 0 | 0 | |
| MDA pesticide monitoring `MNDA_PESTICIDE` | 0 | 0 | 0 | 0 | 0 | |

- **No public pesticide or herbicide results exist for the Cedar River headwaters in Dodge County** in the Water Quality Portal. MPCA stations there carry conventional chemistry (nitrate, phosphorus, TSS, bacteria, field measurements), not pesticides.
- The only MDA pesticide monitoring site in Dodge County is `MNDA_PESTICIDE-S001-729` (S Br Mid Fork Zumbro River, 3.3 mi E of Mantorville), which is in the Zumbro watershed, not the Cedar: 349 pesticide results, 195 herbicide results (39 numeric), 25 herbicide analytes, 12 sample dates, 2005-05-26 to 2007-07-17. The 8 MPCA pesticide-group results in Dodge County (2025-09-11) are also on Zumbro-watershed sites and are not herbicides.
- MDA groundwater: no MDA stations of type Well in Dodge County on the portal. MPCA and DNR ambient groundwater stations in Dodge County returned no pesticide-group results.
- MDA says most of its historic pesticide monitoring data is on the Water Quality Portal (https://www.mda.state.mn.us/pesticide-monitoring-reports).

Downstream context, Upper Cedar HUC 07080201 outside Dodge County (Mower and Freeborn counties), surface water:

| Source | Sites | Pesticide results | Sample site-dates | Herbicide results | Herbicide numeric | Herbicide analytes | Dates |
|---|---:|---:|---:|---:|---:|---:|---|
| MDA `MNDA_PESTICIDE` | 11 | 23,244 | 225 | 10,448 | 1,954 | 76 | 1991-05-15 to 2025-09-23 |
| MPCA `MNPCA` | 4 | 177 | 44 | 57 | 10 | 16 | 1969-09-08 to 2014-09-30 |
| USGS `USGS-MN` | 3 | 2,654 | 14 | 890 | 257 | 75 | 2009-09-08 to 2013-08-07 |

The MDA downstream record is dominated by Cedar River 1.5 mi S of Austin (`MNDA_PESTICIDE-S000-001`, 22,041 results, 2002-2025).

Download endpoints:
- Results: `https://www.waterqualitydata.us/data/Result/search?organization=MNDA_PESTICIDE&huc=07080201&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no` (swap the organization for `MNPCA` or `USGS-MN`; use `countycode=US%3A27%3A039` for Dodge County; drop `characteristicType` to get every analyte).
- Stations: same query on `https://www.waterqualitydata.us/data/Station/search`.

## 2. Houston: Buffalo Bayou, Addicks Reservoir and Barker Reservoir watersheds

Catalogue: `houston_buffalo_bayou_monitoring_catalogue.csv`. Sites: `monitoring_sites.csv`.

Watersheds are the Harris County Flood Control District watershed polygons "BUFFALO BAYOU", "ADDICKS RESERVOIR" and "BARKER RESERVOIR" (`https://services2.arcgis.com/nLl0k0Mja5hnSeSl/arcgis/rest/services/HCFCD_Watershed_Layer/FeatureServer/0`). Stations in Harris, Fort Bend and Waller counties were placed in a watershed by coordinates.

| Watershed | Source | Medium | Sites with pesticide results | Pesticide results | Sample site-dates | Herbicide results | Herbicide numeric | Herbicide analytes | Dates |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Buffalo Bayou | TCEQ `TCEQMAIN` | all | 2 | 2 (diazinon) | 2 | 0 | 0 | 0 | 1982-09-23 |
| Buffalo Bayou | USGS `USGS-TX` | surface water | 8 | 3,065 | 139 | 575 | 270 | 31 | 1969-02-14 to 1993-06-20 |
| Buffalo Bayou | USGS `USGS-TX` | groundwater | 28 | 2,572 | 48 | 868 | 4 | 99 | 2002-09-11 to 2016-08-09 |
| Addicks Reservoir | TCEQ `TCEQMAIN` | all | 0 | 0 | 0 | 0 | 0 | 0 | |
| Addicks Reservoir | USGS `USGS-TX` | surface water | 3 | 280 | 10 | 26 | 26 | 2 | 1978-11-28 to 1979-09-21 |
| Addicks Reservoir | USGS `USGS-TX` | groundwater | 12 | 1,724 | 21 | 621 | 43 | 99 | 2002-09-04 to 2015-07-14 |
| Barker Reservoir | TCEQ `TCEQMAIN` | all | 0 | 0 | 0 | 0 | 0 | 0 | |
| Barker Reservoir | USGS `USGS-TX` | surface water | 3 | 299 | 12 | 32 | 32 | 3 | 1978-11-28 to 1981-08-12 |
| Barker Reservoir | USGS `USGS-TX` | groundwater | 3 | 903 | 7 | 296 | 9 | 68 | 2003-12-13 to 2011-01-25 |

- **TCEQ SWQMIS (`TCEQMAIN`) has no herbicide results in these three watersheds on the Water Quality Portal.** There are 91 TCEQ stations inside the three watersheds (Buffalo Bayou 56, Addicks 21, Barker 14); 81 have results, 119,978 results in all, 1970-09-30 to 2026-08-12, almost all conventional chemistry, bacteria, dioxins and PCBs. The only pesticide-group results inside the watersheds are 2 diazinon results (insecticide) on 1982-09-23 and dioxin results.
- Downstream, `TCEQMAIN-11292` (Houston Ship Channel / Buffalo Bayou turning basin) has 98 pesticide results, 1974-05-15 to 2019-07-24, mostly legacy organochlorine insecticides, and 2 herbicide results (bromacil, chlorthal-dimethyl).
- USGS surface-water herbicide monitoring in these watersheds is historical: mostly 2,4-D and silvex, ending in 1993. USGS groundwater pesticide results are newer (2002-2016) but are wells, not surface water.
- Texas Stream Team (`TXSTRMTM_WQX`) has 31 stations in the three watersheds and no pesticide-group results in Harris County.
- EPA NARS and EMAP have one Houston Ship Channel site inside the Buffalo Bayou polygon (2000-09-06), sediment and tissue only, legacy insecticides, no herbicides.
- TCEQ's own SWQMIS query tools (CRP Data Tool and Surface Water Quality Web Reporting Tool) returned HTTP 522 when checked, and the H-GAC Clean Rivers Program basin files returned HTTP 403, so TCEQ counts here come from the Water Quality Portal copy of TCEQ data. TCEQ fills SWQMIS data requests by form (https://www.tceq.texas.gov/waterquality/data-management).

Download endpoints:
- Results in the watershed bounding box: `https://www.waterqualitydata.us/data/Result/search?bBox=-95.97%2C29.66%2C-95.27%2C29.96&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no`
- TCEQ stations: `https://www.waterqualitydata.us/data/Station/search?organization=TCEQMAIN&countycode=US%3A48%3A201&mimeType=csv&zip=no` (also county codes 157 Fort Bend and 473 Waller).
- All results at one station: `https://www.waterqualitydata.us/data/Result/search?siteid=TCEQMAIN-11345&mimeType=csv&zip=no`

## 3. Houston and Harris County vegetation-management GIS

No public City of Houston, Harris County or Harris County Flood Control District GIS layer with vegetation-management or herbicide treatment records was found. Nothing staged.

- City of Houston GIS ArcGIS Online organization (`NummVBqZSIJKUeVR`): searches for herbicide, pesticide, weed and spray return nothing. "Mowing" returns Houston Land Bank (MRA) lot inventory and inspection layers, which are property inventories with owner and address fields, not treatment records. Not used.
- City of Houston Open Data (https://data.houstontx.gov) CKAN search: 0 datasets for herbicide, pesticide, mowing, vegetation or weed.
- Harris County GIS and Harris County Precinct 2 ArcGIS Online owners: no herbicide, pesticide, weed or spray items. Precinct 2 "Maintenance Camps" is facility locations.
- Harris County Flood Control District organization (`nLl0k0Mja5hnSeSl`, 237 services): no herbicide or pesticide layers. "HCFCD Mowing Status" layers (for example `HCFCDMowingStatus2_0`, 4,458 mowing-unit polygons) track mowing progress (unit, start, completed, status, notes). Mowing status, not herbicide treatment records. Not staged.
- Search hits named "HerbicideTreatment_PublicView" belong to Lane County, Oregon, and "herbicide_application_polygons" belongs to a Nature Conservancy storm-recovery survey. Neither is Houston.

## Records-request candidates

- MDA or MPCA: ask whether any pesticide samples were collected on the Cedar River headwaters in Dodge County that are not on the Water Quality Portal.
- TCEQ SWQMIS: ask for herbicide and pesticide parameter results for Buffalo Bayou, Addicks and Barker stations, to confirm the portal copy is complete. A TCEQ request for atrazine results in 18 coastal counties was already sent on 2026-12-27.
- Herbicide application records: City of Houston request sent 2026-12-24; Harris County Flood Control District request sent 2026-12-27 and acknowledged; Harris County Office of the County Engineer request drafted, not sent.
