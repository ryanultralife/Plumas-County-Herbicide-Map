# Out-of-state backlog staged in the 50-state staging layer (2026-12-28)

Data-only load into `staging.sources` and `staging.state_records`. Raw files are not committed. Rows with only a county or maintenance section are stored unmapped (`lat`/`lon` null), the same way other staged rows without coordinates are stored. No coordinates or amounts were invented.

## Staged

| Source id | source_key | State | Rows | Dates | Mapped |
|---|---|---|---|---|---|
| 165 | ri_barrington_town_herbicide_fertilizer_2023_2024 | RI | 14 | 2023-03-22 to 2024-05 | no |
| 166 | ri_charlestown_ninigret_park_mosquito_tick_2026 | RI | 3 | 2026-07-08 | no |
| 167 | ne_lower_elkhorn_nrd_herbicide_applications_2024_2026 | NE | 11 | 2024-05-29 to 2026-10-19 | no |
| 168 | nv_washoe_county_roads_vegetation_work_orders_2020_2026 | NV | 43 | 2020-2026 | no |
| 169 | nv_washoe_county_parks_pesticide_annual_fy2024_2026 | NV | 9 | FY2024-FY2026 | no |
| 170 | id_meridian_city_herbicide_work_orders | ID | 17 | 2020-2026 | no |
| 171 | il_tollway_roadside_spraying_tasks_2020_2026 | IL | 1,174 | 2020-07-01 to 2026-09-27 | no |
| 172 | nc_nps_grsm_ash_eab_treatments | NC | 1,256 | 2020-2025 | yes |
| 173 | nc_nps_grsm_hwa_historic | NC | 6,834 | 2013-2018 | yes |
| 174 | nc_nps_grsm_hwa_current | NC | 287 | 2025 | yes |

Barrington acres sum to 69.57. Meridian wastewater acres sum to 34.88. Washoe parks acres of 298 are only the rows where the annual report states one total (Central FY2024 34 acres, and North FY2024-FY2026 about 88 acres each). Tollway `Total Work Accomplished` is recorded in unit GL and is not treated as acres.

Meridian water-division site work orders are counted once per group project (9 applications from 127 site rows), following the counting rule that a record covering several places is one application. The eight wastewater work orders are separate dated applications. A statement page citing work order 95108 matches work order 95106 and was not staged separately.

## Washoe exclusions

See `nv_washoe_excluded.csv`. Roads annual stormwater and streets forms overlap the work orders and are catalogued only.

## Illinois Tollway exclusions

See `il_tollway_excluded.csv`. 1,207 task rows; 1,174 staged.

## NPS Great Smoky Mountains, North Carolina side

The earlier Tennessee load (`data/incoming/2026-12/aoi-audit-tn-la-ilr/README.md`, source 146 and source 52) left the North Carolina side out because that load was the Tennessee side, and said a later NC update could add the 1,256 NC ash points. That is not a duplication finding.

Live layers, assigned by point-in-polygon on Census 2023 20m state boundaries:

- Ash/EAB: 2,419 points; 1,163 Tennessee (all staged as source 146) and 1,256 North Carolina (staged here as source 172).
- Historic HWA: 94,787 points; 87,652 Tennessee and 7,135 North Carolina.
- Current HWA: 288 points, all North Carolina.

NC treatment points are 1,256 + 7,135 + 288 = 8,679, which matches the triage figure of about 8,700.

The earlier note of about 500 is the Tennessee-side difference, not the North Carolina count. Source 52 has 87,119 historic HWA rows. Of those, 301 are on the North Carolina side of the Census boundary (Haywood County, 2017) and were already staged under the Tennessee source. 834 Tennessee-side points are not in source 52 (Cocke 829, Greene 5). Net Tennessee-side difference: 87,652 - 87,119 = 533, described earlier as roughly 500. Those 834 Tennessee-side points were documented only and are not added here.

Historic HWA staged for North Carolina: 7,135 - 301 already in source 52 = 6,834 (source 173). Current HWA staged: 287 (source 174). One current point, OBJECTID 169, has treatment type "No Treatment" and is excluded as non-treatment. Planning polygons (`ASH_SITES`, 39) and HWA treatment-area polygons (626 management designations) are not staged.

Same-year duplicate coordinates exist on the NC ash points (94 extra points) and historic HWA points (about 121 extra). The Tennessee ash load kept its duplicate groups, so these are kept here as well.

NCDA&CS HWA source 28 is around longitude -82.6. The GRSM North Carolina points are west of about -83.05, so the two sets do not overlap spatially.

North Carolina state records: 536 before, 8,913 after. The North Carolina state page and map image are updated to 8,913 records.

## NJ Monmouth

The two inconsistent aggregate layers stay out of totals. Catch-basin treatment by municipality, 2024: municipality sum 2,009 does not match the narrative total 2,498, and one Middletown polygon is duplicated. 2025 aerial treatment acres by municipality sum to 5,270, while staged 2025 adult events total 2,030 acres, and the relationship is unclear. Both are listed in `non_application_catalogue.csv`. Staged source 140 (21 adult events) is unchanged.

## Catalogued, not staged

`non_application_catalogue.csv` holds contracts, amendments, purchase invoices, inventory and labor reports, plans, proposals and the excluded Monmouth layers. Planned use is not counted as spraying.

## Not loaded in this pass

- NDEP pesticide general permit files were still arriving (PGP-93 started after PGP-91). They are scanned annual reports, discharge monitoring reports, notices of intent and correspondence. Left open until the folder stops changing.
- Rhode Island Department of Administration facilities records: the backlog folder is empty.
- Water monitoring, handwritten transcription sets, and NC investigations were left for later.
