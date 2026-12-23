# Oklahoma: USFS FACTS Additional Completed Chemical Treatments, before FY2020 (Staged)

## Source
- **Publisher:** USDA Forest Service, Enterprise Data Warehouse, FACTS Common Attributes.
- **Layer:** https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0
- **Filter:** `state_abbr = OK`, completed (`fiscal_year_completed` not null and < 2020), method in (Chemical, Manual Chemical, Mechanical Chemical).
- **Type:** herbicide/chemical **application** records on national forest and grassland land.

## Contents
- `ok-usfs-facts-chemical-completed-pre2020-additional.csv`: 38 rows. SHA256 `93a95e90150fe7c8065d56b411a935e2d984f4067bee68c14f092a54ef8e60e6`.
- 110 completed chemical rows before FY2020 exist for OK. The 72 with method Chemical and FY2010-2019 are already staged as `ok_usfs_facts_chem_fy2010_2019`; they were matched by FACTS objectid and are excluded here. No objectid overlap remains.
- Added: 7 method Chemical (FY2007-2009) and 31 Manual Chemical (16) / Mechanical Chemical (15) (FY2008-2009). All are "Invasives - Pesticide Application". Manual Chemical and Mechanical Chemical are included because they are chemical application methods; the FACTS method is kept in `raw_props.method`.
- 712.5 acres. None of the 38 rows have coordinates.
- Planned rows with no completion year are not staged. Free-text remarks are stripped.

## Other Oklahoma sources checked
- Oklahoma Forestry Services Treatments layer (295 records): no chemical treatments.
- DOI NIFC Integrated Interagency Fuels Treatments: OK chemical/herbicide rows = 4, already staged as `ok_doi_fuels_chemical`.

## Staging
- `staging.sources`: `ok_usfs_facts_chem_completed_pre2020_addl` (38 rows).
- `staging.state_records`: 38 rows. Oklahoma `staging.state_records` goes from 112 to 150.
