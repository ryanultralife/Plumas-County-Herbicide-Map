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
