# New Hampshire, Maryland, Arizona and Kentucky open-data harvest (2026-12-29)

Public, downloadable data only. Writes are limited to `staging.sources`, `staging.state_records`, and the four state pages and maps. Nothing was loaded into `public.*`. The root `index.html`, `states/index.html` and `CELLS_KEY` were not changed.

South Dakota is not in this batch. Its earlier Forest Service chemical rows before FY2020 need a separate check because some treatment names say the acres are duplicates, and one large aerial row is labeled flea dust control.

The Maryland pesticide survey already published separately is survey data, not application records, and is not included here.

## Staging summary

| State | staging.state_records before | added | after | mapped after |
|---|---:|---:|---:|---:|
| NH | 234 | 373 | 607 | 491 |
| MD | 255 | 5 | 260 | 260 |
| AZ | 277 | 2,611 | 2,888 | 2,224 |
| KY | 371 | 1,135 | 1,506 | 1,257 |
| SD | 442 | 0 | 442 | 411 |

| source id | source_key | rows | mapped | years | acres |
|---|---|---:|---:|---|---:|
| 190 | az_doi_fuels_chemical | 292 | 292 | FY2008-2027 | 75,112.0 |
| 191 | md_doi_fuels_chemical | 5 | 5 | FY2022-2027 | 1,634.0 |
| 192 | nh_usfs_facts_chem_completed_pre2020 | 373 | 257 | FY2007-2019 | 915.3 |
| 193 | az_usfs_facts_chem_completed_pre2020 | 2,319 | 1,655 | FY2006-2019 | 74,457.8 |
| 194 | ky_usfs_facts_chem_completed_pre2020 | 1,135 | 886 | FY1966-2019 | 13,723.3 |

Inserts are insert-only on `source_key` and `record_id`.

## DOI fuels treatments

Layer: https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/Integrated_Interagency_Fuels_Treatments_View/FeatureServer/0

Completed chemical or herbicide treatments, excluding Forest Service rows because Forest Service chemical treatments are stored separately.

- Arizona, source 190: Bureau of Land Management 116, National Park Service 174, U.S. Fish and Wildlife Service 2. All 292 have a polygon point. Counties: Pima 187, Maricopa 29, Mohave 24, Yuma 18, Cochise 14, Yavapai 9, Pinal 5, La Paz 3, Coconino 2, Graham 1.
- Maryland, source 191: five U.S. Fish and Wildlife Service treatments at Patuxent Research Refuge, Eastern Neck National Wildlife Refuge and Blackwater National Wildlife Refuge. FY2022 1, FY2025 2, FY2026 1, FY2027 1. The FY2027 row was completed on 2026-10-01, after federal fiscal year 2027 began.

Kentucky already has its one National Park Service fuels row. South Dakota already has its 12 DOI fuels rows. New Hampshire has no matching DOI chemical rows. Forest Service rows in this layer were not added.

`az_doi_fuels_chemical.csv` sha256 8b68b18fdf0eb1e671cbe52973598df4e1fc36b3ff99ddb2f75eaee41c6db349.
`md_doi_fuels_chemical.csv` sha256 506f92f6d28c81403c1fab365e475c990880c37748a1c6f1648b0b8a53f2c99a.

## USFS FACTS completed chemical treatments before FY2020

Layer: https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0

Completed rows whose method contains Chemical, with a fiscal year completed before 2020. The FY2020 and later Chemical rows for these states are already in `staging.usfs_facts_chem`, and every one of those staged object ids is still in the live layer. None of the added object ids are in that table.

Rows with no completion year were not loaded: New Hampshire 20, Arizona 69, Kentucky 277. They are planned or otherwise not completed.

Rows with a completion year but zero acres accomplished were not loaded, because the accomplished amount does not support treating them as a completed application. See `facts-zero-acres-not-staged.csv`:

- New Hampshire objectid 5031472, FY2012, Campton Pond, 0 acres accomplished, 10 planned.
- Arizona objectid 222598, FY2014, 0 acres accomplished, 0.1 planned.
- Kentucky objectid 1976469, FY2013, Caney Road, 0 acres accomplished, 147.4 planned.

Product is not recorded, so chemical is "Herbicide / Chemical (USFS FACTS)", the same label as earlier FACTS additions. `acres` is the reported acres accomplished.

- New Hampshire, source 192: 373 rows, FY2007-2019, 915.3 acres. 257 mapped, 117 have no coordinates. Methods: Chemical 357, Manual Chemical 16. All ground equipment.
- Arizona, source 193: 2,319 rows, FY2006-2019, 74,457.8 acres. 1,655 mapped. Seventeen source coordinates outside Arizona were replaced with a point from the treatment polygon inside Arizona. Three placeholder coordinates with no usable polygon were left unmapped.
- Kentucky, source 194: 1,135 rows, FY1966-2019, 13,723.3 acres. 886 mapped. Seventeen coordinates outside Kentucky were replaced with a point from the treatment polygon inside Kentucky. The earliest rows have completion dates in 1965, which matches fiscal year 1966. One row used a helicopter.

Maryland has no Forest Service FACTS chemical rows in this layer.

Seven Kentucky rows completed in FY2020-2024 use method Manual Chemical. The existing FY2020-2027 Forest Service table holds method Chemical only, so those seven are not in it. They are not in this batch.

`nh_usfs_facts_chem_completed_pre2020.csv` sha256 adc0219444c533cbe078aab9e9184edbb0221b27c19be7f79af6b7b1be22ff32.
`az_usfs_facts_chem_completed_pre2020.csv` sha256 b6bb21c800efaa635990d02b135679e2821a519a2e6b5b5afd8428e9fda9f1af.
`ky_usfs_facts_chem_completed_pre2020.csv` sha256 197a85cc5ed6295751c2bc90a98f9ace1ea5edc7ec549366f030aa79ed255763.

## Pages and maps

- Arizona: 569 state, local and federal records, and 3,658 Forest Service chemical treatments for FY2006-2027.
- Maryland: 260 state, local and federal records.
- New Hampshire: 234 local records, and 699 Forest Service chemical treatments for FY2007-2026.
- Kentucky: 371 state, local and NPS records, and 1,523 Forest Service chemical treatments for FY1966-2027.

`states/maps/az.png`, `md.png`, `nh.png` and `ky.png` were regenerated at 1540x946.

## Checked, not staged

- Durham, New Hampshire spray areas: the existing rule still yields the 234 rows already staged.
- Upper Verde invasive treatment polygons: the publisher is not clearly an official government source, and the layer includes applicator names. Not staged.
- New Hampshire DOT pesticide layers are restrictions and road intersections, not applications.
- Maryland NASS survey figures are survey data and are already published separately.

## Screening on 2026-12-29

Counts above are from the first load. After screening, the staged files are:

| Source | Rows | Mapped | Acres |
|---|---:|---:|---:|
| 190 az_doi_fuels_chemical | 291 | 291 | 74,912.0 |
| 191 md_doi_fuels_chemical | 5 | 5 | 1,634.0 |
| 192 nh_usfs_facts_chem_completed_pre2020 | 372 | 256 | 915.1 |
| 193 az_usfs_facts_chem_completed_pre2020 | 2,286 | 1,645 | 73,833.2 |
| 194 ky_usfs_facts_chem_completed_pre2020 | 1,129 | 879 | 13,736.2 |

Source 194 now includes seven completed FY2020-2024 Manual Chemical rows. Removed duplicate copies are listed in `screening-duplicates-removed.csv`. The screening decisions are described in `../south-dakota-facts-2026-12-29/README.md`.
