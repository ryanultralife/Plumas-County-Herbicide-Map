# South Carolina and South Dakota loads, December 31, 2026

Prepared for the December 31, 2026 3 PM Pacific batch. Not run.

1. `../sc-charleston-mosquito-2026-12-31/sc_charleston_mosquito_treatments_pending_insert.sql`: 5,625 rows, 5,625 mapped.
2. `../sc-usfs-facts-pre2020-2026-12-31/sc_usfs_facts_chem_completed_pre2020_pending_insert.sql`: 1,663 rows, 531 mapped.
3. `../sc-usfs-facts-fy2020-2025-additional-2026-12-31/sc_usfs_facts_chem_fy2020_2025_additional_pending_insert.sql`: 212 rows, 187 mapped.
4. `../sd-blm-nfpors-2019-2026-12-31/sd_blm_nfpors_chemical_additional_pending_insert.sql`: 1 row, 1 mapped.
5. `state_page_registration.sql`: checks the privacy fingerprints, registers the four sources, and rebuilds South Carolina and South Dakota.

Expected records on the interactive maps after rebuilding: South Carolina 8,087; South Dakota 1,849.

To reverse: run `state_page_registration_undo.sql` first, then the undo SQL in each source folder.
