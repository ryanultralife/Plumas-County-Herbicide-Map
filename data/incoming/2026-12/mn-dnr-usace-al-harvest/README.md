# Minnesota DNR aquatic plant management and USACE Mobile District aquatic plant control: open-data check (2026-12-24)

Public, downloadable data only (no sign-in, no records request). **Nothing was staged or loaded.** No source id was used: the registry `staging.sources` still ends at id 155, so 156 is still the next free id. Nothing was written to `public.*`; the root `index.html`, `states/index.html`, `CELLS_KEY`, `data/records_requests.json`, the MN and AL state pages and `states/maps/mn.png` / `states/maps/al.png` are unchanged.

## Staging summary

| State | staging.state_records before | added | after |
|---|---:|---:|---:|
| MN | 1,978 | 0 | 1,978 |
| AL | 4,314 | 0 | 4,314 |

## Minnesota DNR Aquatic Plant Management (APM)

Nothing staged. No public download of APM permits or of completed APM treatments was found, so there was no permit list to stage under the permit convention used for PA DEP permitted treatment areas.

Checked:
- Minnesota Geospatial Commons (all DNR and MDA services on `enterprise.gisdata.mn.gov`, plus ArcGIS Online items published by the Commons):
  - "Aquatic Plant Management Work Areas" (`us_mn_state_dnr/bdry_dnr_apm_areas/FeatureServer/0`, https://gisdata.mn.gov/dataset/bdry-dnr-apm-areas): 6 polygons of APM administrative work areas with office names, office addresses and staff contact details. Office boundaries, not permits or treatments. Not staged; contact fields not copied.
  - "DNR Hydrography - Fisheries Reclamation Events" (`water_fisheries_reclamations`): lake-level reclamation flags with no dates, products or amounts; already catalogued in `../ri-ct-ok-ia-mn-open-data-harvest/`. Not staged.
  - "Minnesota Biological Survey Lakes and Aquatic Plant Data", invasive aquatic species observation layers: surveys and observations, not applications.
  - MDA "Agricultural Chemical Incidents": spill and incident reports, not applications.
- MN DNR APM Program 2022 Annual Report (https://files.dnr.state.mn.us/fisheries/apm/annual_report.pdf): statewide and regional **permit** counts (for example 5,935 APM permits issued in 2022, 3,933 permitted pesticide control activities), permitted offshore acres, and statewide reported aquatic herbicide totals by product and year (Table 6.B, 1981-2022). Aggregates only, no lake-level or permit-level rows. Permits, not completed treatments. Catalogued only.
- MN DNR Invasive Species of Minnesota 2025 Annual Report: 482 Invasive Aquatic Plant Management (IAPM) permits issued in 2025, by species and region (Table 5). Aggregate permit counts only. Catalogued only.
- MN DNR Permits and Reporting System (MPARS) is a sign-in application system with no public permit download.
- "Wright AIS Treatment Grant 2026" (ArcGIS Online, Wright SWCD): a grant application form with contact names, phones, emails and mailing addresses. Applications for funding, not treatment records. Not staged; nothing copied.

Confidence: high that no public lake-level APM permit or treatment dataset is published; the public material is regional and statewide summaries.

## Alabama: USACE Mobile District aquatic plant control

No public ACT (Alabama-Coosa-Tallapoosa) treatment dataset with usable rows was found. One public USACE Mobile District treatment layer was found on the Black Warrior-Tombigbee (BWT) system, outside the ACT basin; it is catalogued below and not staged.

### ACT basin and other Mobile District reservoirs: checked, not staged
- Walter F. George Lake (AL/GA, Chattahoochee River, ACF basin) Annual Aquatic Pesticide Application Plans, 2025 and 2026 (https://www.sam.usace.army.mil/Portals/46/docs/recreation/OP-AC-WG%20(Walter%20F.%20George)/doc/). The plans list "Table 1: Treatment Areas" (about 47 named areas with planned acreage and target plants) and the herbicides that may be used. These are areas that may be treated in the plan year, not completed treatments, and the plan itself says treatment locations may change. Plans, not applications or permits. Not staged.
- Lake Seminole (FL/GA) Annual Aquatic Pesticide Application Plans, 2024 and 2026: same plan format; not in Alabama.
- 2016 Aquatic Plant Management Plan, ACF Rivers Project (Walter F. George, Woodruff/Seminole, George W. Andrews): narrative plan with anticipated acreage. Not staged.
- The APAPs state that application records (treatment summary, waters, weeds treated, types and amounts of herbicides per application event) are reported to ADEM and Georgia EPD; those reports are not published as data.
- Mobile District news releases announce scheduled treatments, for example "Hydrilla Treatments Scheduled for West Point Lake" (Aug. 3, 2026: a scheduled 43-acre subsurface fluridone application in Potato Creek) and "Aquatic Vegetation Management on Black Warrior & Tombigbee Lakes" (June 18, 2025). Announcements of planned work, no completed-treatment rows. Not staged.
- USACE Mobile District ArcGIS Online organisation (`services2.arcgis.com/sdTb0lsRURdKFejG`): no ACT aquatic treatment layer. `AIS_Site_Locations` is antenna locations; other layers are recreation, shoreline, navigation and surveys.
- Alabama Power aquatic plant management pages describe the utility's program; skipped as instructed (investor-owned utility), and no treatment data found.

### Catalogued, not staged: USACE "2025 Spray Paths", Bankhead Lake (Black Warrior-Tombigbee, Alabama)
- Item: https://www.arcgis.com/sharing/rest/content/items/7724c7649ea148b4b937f73c856ed53a (public). Service: https://services2.arcgis.com/sdTb0lsRURdKFejG/arcgis/rest/services/2025_Spray_Paths/FeatureServer
- Description as given: "This data is the paths/specific areas sprayed by the Jacksonville District aquatic spray crew." Item summary: "2025 Aquatic Spray Paths on Bankhead Lake". The Mobile District StoryMap "Bankhead Lake Aquatic Invasive Plant Management" (https://storymaps.arcgis.com/stories/c2163457b6914a19b225208026e58b83) describes spraying of giant salvinia and water hyacinth on the Mulberry Fork of Bankhead Lake in late June 2025, with a chart "Total Acres Treated" of 270 acres over five days (giant salvinia 117.5, water hyacinth 152.5).
- Layer 0: 17 track lines (June 12, August 5); 2 are exact duplicate geometries, leaving 15; 163.65 km of track.
- Layer 1: 3,031 small swath polygons (June 1,825, August 1,206). Union of swaths: June 47.01 acres, August 38.19 acres, all 77.02 acres (derived from geometry, EPSG:26916). The derived 77 acres does not match the 270 acres in the StoryMap chart, so acres are not assigned.
- Attributes: only a source file label and a month label ("June", "August"); no day, product, amount or acres. The two layer names in the service are staff first names and are not copied here.
- Location: Bankhead Lake, Walker and Jefferson counties, Alabama. Not in the ACT basin.
- Why not staged: outside the ACT basin named for this harvest; month-only dates; no product; partial overlap between the line and polygon layers (41-66% of track length lies within 50 m of a swath) so the two layers cannot simply be added; derived acres disagree with the published 270 acres. It is real treatment-track data and could be staged as a later Alabama addition if wanted.
- `usace_bankhead_lake_2025_spray_paths_catalogued.csv`: one row per layer, source file label and month, with feature counts, derived swath acres or track length, a representative point and county.
- Raw pulls (not committed): layer 0 GeoJSON sha256 `63748a4bccb76e64cb17ea786429e546e998e37e41f4d24f1c98f49e4fdcada9`; layer 1 GeoJSON sha256 `c656c20fea0eb136c2643d71f13fe344957f68a1211baf007fb9be4e461c8bac`.
- Related, not treatments: "Aquatic Spray Sites" (https://services2.arcgis.com/sdTb0lsRURdKFejG/arcgis/rest/services/Map/FeatureServer/0), 107 points described as "historical sites that are known aquatic invasive problem areas as well as areas of verified aquatic invasives". `Last_Spray` is empty on all 107. Survey/problem-area inventory, not applications. Not staged.

## Records-request candidates
- USACE Mobile District: completed aquatic plant control treatment records (date, reservoir, treatment area, acres, herbicide product, amount, method) for its Alabama reservoirs, including the ACT basin (Alabama River lakes) and Bankhead Lake day-level spray logs with products.
- ADEM: NPDES pesticide general permit annual reports filed by USACE Mobile District (treatment summaries and herbicide amounts per application event).
- MN DNR: lake-level APM and IAPM permit or treatment records (lake, date, acres, control type, herbicide, amount). The existing tracker entry mn-dnr-herbicide-records covers DNR-managed lands, not APM permits.

## Files
- `usace_bankhead_lake_2025_spray_paths_catalogued.csv`: catalogue of the Bankhead Lake spray path groups (not staged).
- `summarize_bankhead_spray_paths.py`: builds that CSV from the raw GeoJSON pulls; uses `shp_poly.py` (copied from `../ri-ct-ok-ia-mn-open-data-harvest/`) and Census cb_2023_us_county_20m for county.
