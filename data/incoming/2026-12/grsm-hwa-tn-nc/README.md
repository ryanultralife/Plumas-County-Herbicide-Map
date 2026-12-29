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
