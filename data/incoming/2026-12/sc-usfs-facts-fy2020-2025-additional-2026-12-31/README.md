# Additional South Carolina Forest Service chemical treatments, FY2020-FY2025

Source: official Forest Service FACTS snapshot.
https://services1.arcgis.com/gGHDlz6USftL5Pau/arcgis/rest/services/StaticSnapshotForMobile_FACTSActivitiesUSFS/FeatureServer/0

No license stated.

The snapshot has 995 South Carolina chemical-method rows for FY2020-FY2025. 781 match held rows by FACTS id, completion date and acres.

The other 214:

- 1 is an updated version of a held row. Snapshot object 34684098 has the same FACTS id, the same coordinates, the same 10 acres and the same GIS acres as held record 8303555. The snapshot completion date is 2024-09-09. The held completion date is 2026-09-09. It is not loaded.
- 1 is site preparation by burning, snapshot object 29037735, method Mechanical Chemical. It is left out to match the earlier South Carolina Forest Service screening.
- 212 are separate treatments that are not already held. They are prepared.

The 212 include two 2022 tree-release treatments on stands that also have a 2020 site-preparation treatment in the held data. Those are different activities in different years, so they are kept as separate treatments.

Prepared: 212 rows, 187 mapped, 6,936.90 acres. 16 hemlock woolly adelgid treatments are labeled insecticide. No acreage flags.

## Files

- `sc_usfs_facts_chem_fy2020_2025_additional.csv`: normalized records to load.
- `sc_usfs_facts_chem_fy2020_2025_additional_pending_insert.sql`: pending load SQL. Not run.
- `sc_usfs_facts_chem_fy2020_2025_additional_undo.sql`: removes this source and its page registration. Not run.
- `../thin-states-state-pages-2026-12-31/`: state page registration for all four sources. Run after the four loads. Undo the registration first if reversing the loads.

Prepared for the December 31, 2026 3 PM Pacific batch. Not loaded.
