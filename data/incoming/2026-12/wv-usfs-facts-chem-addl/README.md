# West Virginia: USFS FACTS Additional Completed Chemical Treatments (Staged)

## Source
- **Publisher:** USDA Forest Service, Enterprise Data Warehouse, FACTS Common Attributes.
- **Layer:** https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0
- **Filter:** `state_abbr = WV`, completed (`fiscal_year_completed` not null), method in (Chemical, Manual Chemical, Mechanical Chemical).
- **Type:** herbicide/chemical **application** records on national forest land (Monongahela NF, `admin_forest` 21; George Washington and Jefferson NFs, `admin_forest` 08).

## Contents
- `wv-usfs-facts-chemical-additional.csv`: 965 rows. SHA256 `e10e83cc7dc4039e3c0bd1d5653da00530b352a90d049ceb02aff3f9211f01be`.
- 847 completed FY2006-2019: Chemical 572, Manual Chemical 236, Mechanical Chemical 39.
- 118 completed FY2020-2026 with method Manual Chemical. The national FY2020-2027 load `staging.usfs_facts_chem` (`usfs_facts_chem_fy2020_2027`) includes method Chemical only, so these were not staged before.
- Manual Chemical and Mechanical Chemical are included because they are chemical application methods; the FACTS method is kept in `raw_props.method`.
- Activities: Invasives - Pesticide Application 539; Site Preparation for Natural Regeneration - Chemical 279; Tree Release and Weed 65; Site Preparation for Natural Regeneration - Other 36; Precommercial Thin 33; Range Cover Manipulation 8; Control of Understory Vegetation 1; Wildlife Habitat Release and weeding 1; Wildlife Habitat Chemical treatment 1; Wildlife habitat non-structural maintenance 1; Watershed Resource Activities 1.
- 618 of 965 geolocated. 33,388.4 acres.
- Excludes 1 Stocking Survey row (a survey, not an application). Planned rows with no completion year are not staged. No objectid overlap with `staging.usfs_facts_chem` (checked). Free-text remarks are stripped.

## Staging
- `staging.sources`: `wv_usfs_facts_chem_addl` (965 rows).
- `staging.state_records`: 965 rows. West Virginia `staging.state_records` goes from 50 to 1,015. The national `staging.usfs_facts_chem` WV rows (378) are unchanged.
