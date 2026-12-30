# South Carolina Forest Service chemical treatments before FY2020

Source: official Forest Service FACTS snapshot.
https://services1.arcgis.com/gGHDlz6USftL5Pau/arcgis/rest/services/StaticSnapshotForMobile_FACTSActivitiesUSFS/FeatureServer/0

No license stated. The live Forest Service service timed out with no response.

1,663 completed chemical treatments, fiscal years 2005 through 2019. 531 have source coordinates. 1,132 have no coordinates.

Acres included: 55,740.10. Five rows have blank acres: one is marked excluded from accomplishment, and four are reported in miles and were not converted.

These rows do not match the held South Carolina Forest Service rows for FY2020 and later.

## Files

- `sc_usfs_facts_chem_completed_pre2020.csv`: normalized records to load.
- `sc_usfs_facts_chem_completed_pre2020_pending_insert.sql`: pending load SQL. Not run.
- `sc_usfs_facts_chem_completed_pre2020_undo.sql`: removes this source and its page registration. Not run.
- `../thin-states-state-pages-2026-12-31/`: state page registration for all four sources. Run after the four loads. Undo the registration first if reversing the loads.

Prepared for the December 31, 2026 3 PM Pacific batch. Not loaded.
