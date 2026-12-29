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

Public source: NPS GRSM historic HWA treatment layer.

1. Records 47525, 47526, 47527, 47528 and 47529 are 2017 points in Greene County, Tennessee, in or within about 1 km of Cherokee National Forest, and about 42 to 53 km outside Great Smoky Mountains National Park. Are these park treatments, partner treatments, or coordinate errors?

