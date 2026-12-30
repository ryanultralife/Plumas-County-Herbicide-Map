# Charleston County mosquito control treatments

Source: Charleston County GIS, Treatment View Layer, layer 18.
https://services.arcgis.com/jR9eNCjAkxwH2nLe/arcgis/rest/services/Treatment_View_Layer/FeatureServer/18

The service belongs to the Charleston County GIS organization. It returned 5,645 rows. No license stated.

## What is included

5,625 recorded mosquito treatments from March 11, 2024 through December 2, 2026. All 5,625 have a map point after the privacy adjustment below.

- 2024: 1,546
- 2025: 1,626
- 2026: 2,453

Left out: 6 path-cutting rows and 14 exact duplicate copies.

Activity labels:

- adulticide: 3,703
- larvicide: 1,851
- insecticide, type not specified: 71

Acres included in totals: 2,197,458.49 across 5,582 rows. These are cumulative treated acres, and repeated spraying of the same ground counts again. 43 rows stay in the file with blank acres and are out of acre totals. Product quantities are kept as recorded and are not totaled. No pounds are calculated.

## Privacy

Technician names, usernames, reviewer names, comments, inspection ids and location names were not downloaded into the normalized file and are not in the load SQL.

143 of the 5,625 points are approximate mosquito zone centers, not exact locations. These are backpack treatments, container or tire treatments, or records whose location name is a street address. Each uses the median latitude and median longitude of the county records in the same mosquito zone. All 143 have a zone and are marked `location_status: approximate` in the data. That median is not necessarily the geographic center of the zone. The other 5,482 points are the recorded source points.

Of the 143:

- 93 larvicide
- 46 adulticide
- 4 insecticide, type not specified

No barrier-route id was set on these rows.

144 other manual or spreader rows are at named program sites, source-reduction sites, or have no location name, and are not street addresses. Those keep the source point.

## Files

- `sc_charleston_mosquito_treatments_privacy.csv`: normalized records to load, with the privacy adjustment.
- `sc_charleston_mosquito_treatments_pending_insert.sql`: pending load SQL. Not run.
- `sc_charleston_mosquito_treatments_undo.sql`: removes this source and its page registration. Not run.
- `../thin-states-state-pages-2026-12-31/`: state page registration for all four sources. Run after the four loads. Undo the registration first if reversing the loads.

Prepared for the December 31, 2026 3 PM Pacific batch. Not loaded.
