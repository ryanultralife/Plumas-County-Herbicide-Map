# December 29 evening out-of-state releases, third batch

## Cass County ND, section codes 87-98

The 830 unmapped Cass County Vector Control rows with section codes 87-98 are placed from the county layer AtvSectionsBeta. Each row matched exactly one polygon by township area and section code. Each is placed at a point inside that polygon and labeled approximate. Details are in `data/incoming/2026-12/cass-nd-vector-applications/README.md`. The placement is in the committed CSV. The staging update is prepared and not applied. The North Dakota page and map still show 10,131 mapped Cass County mosquito applications in North Dakota, and they stay that way until the staging update is applied.

## Cedar Rapids on the Iowa page

The five Cedar Rapids contractor work orders (source key `ia_cedar_rapids_contractor_work_orders_2026`) are listed on the Iowa page as unmapped records. The Iowa record count changes from 911 to 916. They have no coordinates, so the Iowa map is unchanged.

## Lancaster County PA park and facility spray records, 2026

Source file: `12-21-26 all 2026 spray records.pdf`, 50 scanned pages. Tracker id: `pa-lancaster-county-herbicide`.

The pages alternate between a Pesticide Application Record and a Prior Notification Information form. There are 25 application records and 25 notification forms. The notification forms are not applications and are not loaded.

A spread of application pages was read first. The handwriting is readable, so all 25 application records for 2026 were transcribed. All 25 are usable.

- 25 application forms, 28 product rows. Three forms list two products.
- One form has a crossed-out Killzall 365 line. That line is not loaded.
- 7 product rows, from 7 forms that name one park or trail, are placed at an approximate point for that place: Chickies Rock County Park (3), Lancaster County Central Park (2), Money Rocks County Park (1), Conestoga Greenway Trail (1). Points are OpenStreetMap points for the named place.
- 21 product rows are unmapped because the form names more than one place, names a training center whose location is not confirmed, or has an unclear place name.
- Rows are marked as handwritten transcriptions, with confidence high or medium. Illegible values are left blank.
- Applicator names and certification numbers are not stored. Street addresses written on the forms are not stored.
- Two forms give a date range and do not write the year. The year is taken from the 2026 records file.
- Amounts are recorded as written, in ounces or gallons of product. No acres are recorded, so acres are blank.

File: `pa_lancaster_county_park_facility_spray_records_2026.csv`, SHA-256 `19c5c32fc9dfbbfbc3af711d29130d53567afb655f8401f5a56078db79f35224`.

The staging load is prepared and not applied. The Pennsylvania page lists these rows as prepared. The Pennsylvania map is not regenerated, because the rows are not staged yet. Earlier years are not transcribed.
