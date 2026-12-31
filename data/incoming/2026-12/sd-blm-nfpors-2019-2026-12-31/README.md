# South Dakota Bureau of Land Management chemical treatment

Source: BLM fuels treatment polygons.
https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/BLM_Fuels_Treatment_Polys_2000_to_2024/FeatureServer/0

No license stated.

One additional completed chemical treatment: activity treatment 6320536, Harding County, August 9, 2019, 190 acres. Mapped at a representative point inside the polygon. Ten other South Dakota BLM polygons matched existing Interior rows.

## Snapshot check

The Forest Service snapshot has 4,955 South Dakota chemical-method rows.

- FY2020-FY2025: 382 rows, all match held rows by FACTS id, completion date and acres.
- Before FY2020: 4,176 rows. 4,112 match held rows. The other 64 are rows already left out of the earlier South Dakota screening: zero acres, treatment monitoring, duplicate-acre project totals, duplicate copies, or acreage that conflicts with site units.
- No completion year: 397 rows, left out.

No new South Dakota Forest Service rows are prepared.

## Files

- `sd_blm_nfpors_chemical_additional.csv`: normalized records to load.
- `sd_blm_nfpors_chemical_additional_pending_insert.sql`: pending load SQL. Not run.
- `sd_blm_nfpors_chemical_additional_undo.sql`: removes this source and its page registration. Not run.
- `../thin-states-state-pages-2026-12-31/`: state page registration for all four sources. Run after the four loads. Undo the registration first if reversing the loads.

Prepared for the December 31, 2026 3 PM Pacific batch. Not loaded.
