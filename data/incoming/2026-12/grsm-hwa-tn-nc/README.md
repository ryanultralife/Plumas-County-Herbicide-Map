# GRSM historic hemlock treatments: Tennessee-side additions and North Carolina correction

Historic HWA layer points, assigned by point-in-polygon on Census 2023 20m state boundaries:

- Tennessee side: 87,652
- North Carolina side: 7,135

Before this change, Tennessee source 52 had 87,119 rows. 834 Tennessee-side points were not in source 52 (Cocke 829, Greene 5; 2018: 791, 2013: 38, 2017: 5). None of those 834 share an OBJECTID or a coordinate with the earlier source 52 rows. They are added to source 52 in `tn_grsm_hwa_historic_834.csv`.

301 points already in source 52 fall on the North Carolina side (Haywood County, 2017). They were stored with county Cocke. They were backed up to `tn_source52_nc_side_301_backup.csv`, then moved to North Carolina source 173, with county set to Haywood. They were not already in source 173, so they are not double counted.

After:

- source 52: 87,652 Tennessee-side rows
- source 173: 7,135 North Carolina-side rows

State records: Tennessee 89,781 to 90,314; North Carolina 8,913 to 9,214. Tennessee page local treatments are 88,815 (87,652 historic HWA + 1,163 ash/EAB). The other Tennessee staged rows are USFS and stay in the USFS count.

## Why 7,121 and 7,135 are different counts

The #382 North Carolina map card labeled "NPS Great Smoky Mtns NC-side HWA treatments: 7,121". That figure is historic source 173 (6,834) plus current source 174 (287).

This change adds the 301 historic points moved from source 52 to source 173 only. Source 173 goes from 6,834 to 7,135. Current source 174 stays 287. Historic plus current is then 7,135 + 287 = 7,422, which is the HWA figure on the updated North Carolina map card.

Before and after:

| Source | What | Before | After |
|---|---|---:|---:|
| 52 | Tennessee historic HWA | 87,119 | 87,652 |
| 173 | North Carolina historic HWA | 6,834 | 7,135 |
| 174 | North Carolina current HWA | 287 | 287 |
| 172 | North Carolina ash/EAB | 1,256 | 1,256 |
| 146 | Tennessee ash/EAB | 1,163 | 1,163 |

Source 52 after = 87,119 + 834 Tennessee-side additions - 301 moved to North Carolina.

## Greene County points

Source: NPS GRSM historic HWA layer, `tn_nps_grsm_hwa_historic` (source 52). Record ids 47525, 47526, 47527, 47528 and 47529, all 2017.

The original layer attributes for these five points have year 2017 and data access Unrestricted. Location name, location id, treatment type, county, state, and the layer latitude and longitude fields are empty. The coordinates are the layer geometry, and they match the staged coordinates.

| Record | Latitude | Longitude | Cherokee National Forest |
|---|---:|---:|---|
| 47525 | 36.037058 | -82.840504 | about 1.0 km outside |
| 47526 | 36.076919 | -82.771472 | about 0.7 km outside |
| 47527 | 36.052013 | -82.725402 | inside |
| 47528 | 36.053941 | -82.723015 | inside |
| 47529 | 36.054442 | -82.722333 | inside |

All five are in Greene County, Tennessee, and about 42 to 53 km outside the Great Smoky Mountains National Park boundary. Neighboring record 47524 is also outside the park, in Cocke County, and about 2.2 km from Cherokee National Forest.

A sign flip, a latitude/longitude swap, or swapping two digits in the longitude does not place these points in or within 2 km of the park. The values are already geographic degrees, so they are not a projected-coordinate mixup. They are not moved out of the mapped data. The forest proximity is consistent with treatment near Cherokee National Forest, but the empty source attributes do not confirm a partner treatment.

## Questions for the source

Cass County Vector Control workbook `InspectionsAndApplications.xlsx`. The record id is the workbook column `ID`. The date is `field_TreatmentDate`. The location columns are `field_TownshipRange` and `field_Section`. Tracker id: `nd-cass-county-herbicide`.

1. In `field_Section`, what do the codes 48, 49, 80, 87 and 89 through 99 mean? Please answer with the meaning of each code, or say if a code is a site type such as a catch basin, storm drain or ditch.

2. For these Altosid XR briquet records, does `field_AcresTreated` hold treated acres or a briquet count?
   - `ID` 41078, `field_TreatmentDate` 2023-05-16, `field_TownshipRange` and `field_Section` blank, `field_AcresTreated` 14
   - `ID` 41265, `field_TreatmentDate` 2023-05-16, `field_TownshipRange` 14049, `field_Section` 23, `field_AcresTreated` 366
   - `ID` 41382, `field_TreatmentDate` 2023-05-16, `field_TownshipRange` 14049, `field_Section` 25, `field_AcresTreated` 306
   - `ID` 41397, `field_TreatmentDate` 2023-05-16, `field_TownshipRange` 14049, `field_Section` 25, `field_AcresTreated` 172
   - `ID` 44032, `field_TreatmentDate` 2023-05-25, `field_TownshipRange` 13949, `field_Section` 5, `field_AcresTreated` 63

3. Some sections in range 48 are crossed by the Red River, including 14048-32, 14048-17 and 14048-20. Does any field in this workbook indicate the city or the state for those records? If yes, please name the column.

4. For `ID` 56606, `field_TreatmentDate` 2023-06-29, `field_Section` is 20, but `field_SiteCode` begins with 1404817. Which section is correct?

Great Smoky Mountains National Park historic hemlock treatment locations. Dataset title: `GRSM_HWA_TREATMENT_HISTORIC`. URL: https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/GRSM_HWA_TREATMENT_HISTORIC/FeatureServer . Published contact: Great Smoky Mountains National Park, Resource Management & Science, Vegetation Management Branch.

5. Are these 2017 points park treatments, partner treatments outside the park, or coordinate errors? The source ids are the layer `OBJECTID` and `GlobalID`.
   - `OBJECTID` 47525, `GlobalID` b5a52341-3ac3-4254-8559-266b41121bb4, year 2017, latitude 36.037058, longitude -82.840504
   - `OBJECTID` 47526, `GlobalID` 59673c5d-838a-4aa3-8df4-299649300063, year 2017, latitude 36.076919, longitude -82.771472
   - `OBJECTID` 47527, `GlobalID` 380f36a2-0da0-436f-8ad8-7a6a28ecb08e, year 2017, latitude 36.052013, longitude -82.725402
   - `OBJECTID` 47528, `GlobalID` b2403af5-71de-42c4-99f6-e152f1a4d10c, year 2017, latitude 36.053941, longitude -82.723015
   - `OBJECTID` 47529, `GlobalID` 0fc95049-c237-454e-aa40-c02ba8f815b3, year 2017, latitude 36.054442, longitude -82.722333
