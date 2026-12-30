# December 29 evening out-of-state releases, third batch

## Cass County ND, section codes 87-98

The 830 unmapped Cass County Vector Control rows with section codes 87-98 are placed from the county layer AtvSectionsBeta. Each row matched exactly one polygon by township area and section code. Each is placed at a point inside that polygon and labeled approximate. Details are in `data/incoming/2026-12/cass-nd-vector-applications/README.md`. 187 of the placed rows fall on the Minnesota side of the Red River and are assigned to Clay County, Minnesota, the same way the earlier 1,587 Minnesota-side rows were. North Dakota now has 19,005 Cass County rows, 10,774 mapped. Clay County, Minnesota has 1,774 rows, all mapped. The North Dakota and Minnesota pages and maps show these counts.

## Cedar Rapids on the Iowa page

The five Cedar Rapids contractor work orders (source key `ia_cedar_rapids_contractor_work_orders_2026`) are listed on the Iowa page as unmapped records. The Iowa record count changes from 911 to 916. They have no coordinates, so the Iowa map is unchanged.

## Lancaster County PA park and facility spray records, 2026

Source file: `12-21-26 all 2026 spray records.pdf`, 50 scanned pages. Tracker id: `pa-lancaster-county-herbicide`.

The pages alternate between a Pesticide Application Record and a Prior Notification Information form. There are 25 application records and 25 notification forms. The notification forms are not applications and are not loaded.

A spread of application pages was read first. The handwriting is readable, so all 25 application records for 2026 were transcribed. All 25 are usable.

- 25 application forms, 28 product rows. Three forms list two products.
- One form has a crossed-out Killzall 365 line. That line is not loaded.
- 10 product rows, from 9 forms that name one place, are placed at an approximate point for that place: Chickies Rock County Park (3), Lancaster County Central Park (2), Conewago Recreation Trail (2), Money Rocks County Park (1), Conestoga Greenway Trail (1), Lancaster County Public Safety Training Center (1). Only the facility name and point are published.
- 18 product rows are unmapped because the form names more than one place. Each stays one row listing the places; amounts are not split.
- Rows are marked as handwritten transcriptions, with confidence high or medium. Illegible values are left blank.
- Applicator names and certification numbers are not stored. Street addresses written on the forms are not stored.
- Two forms give a date range and do not write the year. The year is taken from the 2026 records file.
- Amounts are recorded as written, in ounces or gallons of product. No acres are recorded, so acres are blank.

File: `pa_lancaster_county_park_facility_spray_records_2026.csv`, SHA-256 `1c2d4fdf7b805e6887dc1e4864a78ee03505ec332835654cb68911b0725c0f4c`.

The Pennsylvania page and map show these rows, and the Pennsylvania record count is 9,224. Earlier years are not transcribed.

## City of Albuquerque park pesticide application forms, 2026

532 forms from the 2026 scans, out of 532 pages in the February to November monthly files, are transcribed in nm_albuquerque_park_management_pesticide_applications_2026_pilot.csv, one row per form. The first 25 are the pilot sample spread across the monthly files. In the CSV, 353 are clear and 179 are partly clear. 470 rows are placed at an approximate point for a named park or facility (OpenStreetMap). 62 are unmapped because the named place was not located or is a trail or channel segment. 13 forms do not say whether spraying was completed, and they show no applied amount and no completed time. They stay in the CSV with the note "The form does not say whether spraying was completed." They are left out of the load file, so they are not in the application count or the mapped count. The load has 519 forms: 349 clear, 170 partly clear, 458 mapped and 61 unmapped. Held out of the load: 3-2026.pdf page 44; 4-2026.pdf pages 1, 108 and 113; 6-2026.pdf pages 9, 11, 18 and 26; 7-2026.pdf pages 1 and 28; 8-2026.pdf page 22; 9-2026.pdf page 54; 11-2026.pdf page 15. No 2026 form was marked void or said it was not sprayed. Applicator names and license numbers are not stored. The New Mexico record count after this load is 3,442.

Transcribed pages (PDF page numbers): 2-2026.pdf: 1-2; 3-2026.pdf: 1-48; 4-2026.pdf: 1-114; 5-2026.pdf: 1-78; 6-2026.pdf: 1-26; 7-2026.pdf: 1-51; 8-2026.pdf: 1-39; 9-2026.pdf: 1-113; 11-2026.pdf: 1-61.

SKM_C551i26122810130.pdf (46 pages) is a separate scan of handwritten City of Albuquerque Park Management Division pesticide application forms, mostly or entirely from June 2020. All 46 pages were reviewed. Pages other than 39 and 40 are dated between June 2 and June 30, 2020. The date on page 39 is illegible, and the date area on page 40 is cut off by the scan. No separate June 2020 monthly file was included in this release. Nothing from this scan was added to the 2026 CSV.

File: `nm_albuquerque_park_management_pesticide_applications_2026_pilot.csv`, SHA-256 `a542b2c9f3758b9069e808f1f890d92e666ef5edd9609cc4947a20104bc13895`.
