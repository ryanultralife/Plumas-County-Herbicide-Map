# Michigan DNR and EGLE harvest (2026-12-28)

Public, downloadable data only. Writes are limited to `staging.*` and `states/michigan/`, `states/maps/mi.png`. Nothing was loaded into `public.*`, and the root `index.html`, `states/index.html` and `CELLS_KEY` were not changed.

## Staging summary

| staging.state_records MI before | added | after |
|---:|---:|---:|
| 56,946 | 245 | 57,191 |

| source id | source_key | rows | distinct applications | years | acres |
|---|---|---:|---:|---|---:|
| 164 | mi_dnr_state_forest_pesticide_treatment_history | 245 | 241 | 2017-2026 (2017: 1, 2018: 3, 2021: 2, 2024: 124, 2025: 103, 2026: 12) | 9,116.7 |

Source: Michigan DNR "Mi State Forest - Treatment History", `https://services3.arcgis.com/Jdnp1TjADvSDxMAX/arcgis/rest/services/Mi_State_Forest/FeatureServer/1`, filtered to TreatmentType 6 (Pesticide) and ApprovalStatus 11 (completed). The layer was updated 2026-12-09 and carries completed pesticide treatments through 2026, while source 150 (Public Forest Inventory "Completed Treatments") stops at 2024.

Dedupe against source 150:
- 1,202 pesticide features in Treatment History. 956 share a treatment name with a source 150 row and were not staged again.
- Of the 246 remaining, 245 were staged. None of their polygons overlaps a source 150 polygon, except `45137013-Spray` (2025), which covers the same stand as `45137013.8_Spray` (2020) and is kept as a retreatment, the same rule source 150 used for same-geometry rows in different years.
- 1 feature (`32204005-Spray`, 2,935.3 acres) has completed status but a proposed start of 2027-10-01 and an approval-date placeholder of 1899-12-30. It is catalogued, not staged, because it has no usable treatment year.

Counting: 245 stand polygons are 241 distinct applications. Two treatments are split into three polygons each (`45140045-Spray`, `-Sprayx`, `-Sprayxx`, 2024; `32227056-Spray`, `-Sprayx`, `-Sprayxx`, 2025). The Michigan page reports staged records, as before.

Fields: product and method are not recorded, so chemical is "Herbicide / pesticide (product not recorded)". Year is the proposed start year. The point is the polygon representative point. County comes from US Census county boundaries. No staff, comment or notes fields were downloaded.

Files:
- `mi_dnr_state_forest_pesticide_treatment_history.csv`: the 245 staged rows (sha256 `ca620d3ca36e9006a9190c2b61dc621034b86e2179c13ca683236153a7b91ff3`).
- `build_mi_dnr_history.py`: builds the staged rows from the layer pull (raw pulls are not committed). Needs `shp_poly.py` and `counties_cb/` (Census cb_2023_us_county_20m).
- `michigan_dnr_egle_catalogue.csv`: every Michigan DNR, EGLE, Midland County and Oakland County dataset checked, with disposition.
- `render_mi_map.py`: renders `states/maps/mi.png` (1540x946 RGBA).

## Catalogued, not staged

- DNR Parks and Recreation Division invasive plant contract bid maps (phragmites, garlic mustard, knapweed, sweet clover, buckthorn and others), about 6,800 observation points. They are bid maps of mapped populations with an "active management" yes/no flag, but no treatment date, product or amount, so they are treated as inventories.
- DNR Parks buckthorn treatment zones at Bay City: 11 polygons marked proposed, plus 12 in a second copy with no status or date.
- DNR Mi State Forest on-going pesticide treatments (296) and proposed pesticide treatments (3): not completed.
- Midland County spongy moth spray blocks for 2021 (55), 2024 (64) and 2025 (22): planned blocks. The 2026 layer in this series is described as where spongy moths will be sprayed, and the county spray map describes areas that will get treated.
- EGLE Aquatic Nuisance Control vegetation survey sites: 674 survey visits, 1986-2023. Surveys, not treatments.

## Already staged, rechecked, no change

- Source 150, DNR Public Forest Inventory Completed Treatments: still 980 pesticide features (972 staged).
- Source 147, Oakland County ROW: layer counts unchanged, last edited 2026-01-20.
- Source 148, Oakland County Parks chemical control: 3,762 features, equal to 3,719 staged plus 33 exact duplicates, 7 girdle and 3 no-action.
- Source 23, EGLE sea lamprey treatments: still 29 + 94.

## Not public

- EGLE Aquatic Nuisance Control permit applications and treatment reports are filed in the MiEnviro portal. No public download of treatment reports was found.
