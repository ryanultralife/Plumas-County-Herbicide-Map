# Forest Preserve District of Will County, IL invasive species control GIS (2026-12-29)

Tracker id: il-will-county-forest-preserve-herbicide.

The District released four shapefiles of invasive species control work, a herbicide list and a FOIA response letter. The shapefiles hold 20,231 features: 10,305 polygons for 2020-2025, 1,545 polygons for 2026, 5,767 points for 2020-2025 and 2,614 points for 2026.

## Staged records

Staging source 178, `il_fpdwc_invasive_species_control_foia_2020_2026`, holds 11,857 herbicide treatment features that are not already in source 26: 4,889 polygons and 6,968 points. 11,856 are mapped.

| Year | Polygons | Points |
|---|---:|---:|
| 2020 | 1,399 | 750 |
| 2021 | 1,474 | 421 |
| 2022 | 1,997 | 720 |
| 2023 | 0 | 1,029 |
| 2024 | 4 | 592 |
| 2025 | 5 | 1,327 |
| 2026 | 10 | 2,129 |

The Illinois page and `states/maps/il.png` now show 19,244 state and local records: the earlier 7,387 plus these 11,857.

Each row is one GIS feature. A single spray day can have many features, so the row count is not a count of separate spray events.

## Overlap with source 26

Source 26 (`il_fpdwc_invasive_plant_herbicide`) holds 6,361 polygons from the District's public ArcGIS views, mostly 2023-2026. 6,346 of them match 6,317 polygons in this release, and those polygons are not staged again:

- 6,297 match on centroid, year and herbicide.
- 13 match on centroid, year, method and species, but the herbicide was since changed or cleared.
- 35 sit inside 7 merged 2023 polygons with the same herbicide, method and species.
- 1 repeats a source 26 row that is already matched.

The other 15 source 26 rows have no counterpart here. 14 are 2025 rows with no preserve name, well west of the District's features, and 1 is undated. Source 26 is unchanged.

`will-il-source26-overlap.csv` keeps the dates, amounts and polygon acres that this release adds for those matched polygons. It is reference only.

## Excluded features

| Reason | Features |
|---|---:|
| Point inside a same-day polygon with the same herbicide | 1,096 |
| Mechanical work or no herbicide | 736 |
| Spray method or amount, but no herbicide named | 108 |
| Duplicate feature (same geometry, date, herbicide, method, species, rate and amount) | 82 |
| Zero-amount point on a day when a polygon note says it includes the points | 19 |
| Point note refers to a polygon's totals | 14 |
| Note says no herbicide applied yet | 1 |
| In progress with no amount | 1 |

## Amounts and acres

`Gal_Herbic` (polygons) and `Ounces_Her` (points) are kept as recorded and are not used in totals. Field notes describe them as spray mix rather than concentrate, and one amount is often shared across several features or repeated on each of them. 5,215 staged rows share an identical amount with another feature of the same day, preserve and herbicide.

The three 2025-07-23 Thorn Creek Headwaters Preserve polygons that each list 6,850 in `Gal_Herbic` are among the polygons already in source 26. They appear only in the overlap file, flagged and out of totals.

Staging `acres` is left empty, as in source 26. The polygon area is kept as `polygon_acres` because spot spraying and wicking usually cover only part of the drawn area.

Active ingredients and EPA registration numbers come from the District's herbicide list. Generic names such as "Glyphosate - Aquatic" and "Roundup" get no registration number.

## Flags

- 42 rows have a mechanical method (weed whip, mow, hand pull or base clip) with a herbicide listed. They are kept, as source 26 keeps such rows.
- 5 points have no date. Their year comes from the Year field.
- 1 polygon dated 2020-10-14 is labeled Goodenow Grove Nature Preserve but drawn in Kane County. It is staged without coordinates.
- 1 polygon has a source note asking whether it is a duplicate entry.
- 25 overlap-file polygons note a drone application. None of the newly staged rows does.

## Reference material

- `will-il-herbicide-list.csv`: the District's herbicide list, with one repeated AquaNeat line removed.
- The FOIA response letter is not committed. It has no application records.

## Questions for the source

1. Are `Gal_Herbic` and `Ounces_Her` the volume of spray mix? When several features on one day list the same amount, is that one shared total?
2. At Thorn Creek Headwaters Preserve in 2025, other contractor polygons repeat large `Gal_Herbic` values: 1,055 on four June 25 polygons and one June 11 polygon, 1,700 on three June 26 polygons, 637 on four July 22 polygons, and 400 on several August polygons, some under an acre. What amounts were applied?
3. 108 features have a spray method or an amount but no herbicide named, including 47 spot-spray points in 2026. Were these herbicide applications, and with what product?
4. The herbicide list gives Tahoe 3A the same EPA number as Tribune (100-1390). What is the correct number?

## Privacy

The free-text Notes field is not committed or staged. It was used only to set flags. The FOIA officer's contact details are not committed.

## Build

`python3 normalize_will_county_forest_preserve_il.py INTAKE_DIR SOURCE26_JSON HERBICIDE_LIST_CSV`

`render_il_map.py` renders `states/maps/il.png`.
