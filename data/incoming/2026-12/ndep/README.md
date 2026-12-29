# Nevada Division of Environmental Protection pesticide general permit records

Tracker id: ndep.

The earlier permit index from PGP.xlsx is kept. This load catalogues the 43 scanned permit files (310 pages), transcribes the annual product totals, and transcribes every PGP-91 Washoe County mosquito treatment log. Values were checked against the page images. Units are as printed. No value was estimated.

## Staged records

Staging source 176, `nv_ndep_pgp_annual_use_summaries`, holds 1,115 rows:

- 1,098 dated PGP-91 treatment log applications, 1,093 of them mapped.
- 17 unmapped annual use summaries, one per permit and reporting year.

The Nevada page and `states/maps/nv.png` now show 2,690 state and local records: the earlier 1,592 plus these 1,098 applications. The annual summaries are not added to that count.

## Annual use

`ndep-annual-use.csv` has 187 product lines from the annual reports, including the PGP-75, PGP-81 and PGP-83 tables printed in the same Humboldt-Toiyabe forest summaries as PGP-82.

| Permit | Reporting year | Document | Page | Product lines |
|---|---|---|---:|---:|
| PGP-91, Northern Nevada Public Health | 2025 | Annual Report for 2025, December 31, 2025 | 4 | 9 |
| PGP-91, Northern Nevada Public Health | 2024 | Annual Report for 2024, December 31, 2024 | 4 | 19 |
| PGP-91, Washoe County Health District | 2022 | Annual Report for 2022, December 31, 2022 | 6 | 13 |
| PGP-91, Washoe County Health District | 2019 | Annual Report for 2019, December 31, 2019 | 4 | 13 |
| PGP-93, Douglas County Mosquito Abatement District | 2022 | Annual Report for 2022, January 20, 2023 | 4-5 | 13 |
| PGP-93, Douglas County Mosquito Abatement District | 2020 | Annual Report 2020, January 21, 2021, in the file named PGP-84 Discharge Monitoring Report 2021-02-17 | 5-6 | 15 |
| PGP-93, Douglas County Mosquito Abatement District | 2014 | NPDES Report for Season 2014, January 22, 2015 | 1 | 10 |
| PGP-93, Douglas County Mosquito Abatement District | 2013 | NPDES Report, second year of treating, received January 24, 2014 | 1 | 9 |
| PGP-93, Douglas County Mosquito Abatement District | 2012 | NPDES Report, first year of treating, received February 4, 2013 | 1 | 9 |
| PGP-82, Carson and Bridgeport Ranger Districts | 2014 | Humboldt-Toiyabe National Forest 2014 Annual National Pesticide Discharge Permit Summary | 2 | 9 |
| PGP-82, Carson and Bridgeport Ranger Districts | 2012 | Humboldt-Toiyabe National Forest 2012 Annual National Pesticide Discharge Permit Summary | 3 | 9 |
| PGP-81, Austin/Tonopah and Ely Ranger Districts | 2014 | same 2014 forest summary | 2 | 8 |
| PGP-83, Spring Mountain NRA | 2014 | same 2014 forest summary | 3 | 10 |
| PGP-75, Mt City, Jarbidge, Ruby and Santa Rosa Ranger Districts | 2014 | same 2014 forest summary | 3 | 12 |
| PGP-81, Austin/Tonopah and Ely Ranger Districts | 2012 | same 2012 forest summary | 3 | 8 |
| PGP-83, Spring Mountain NRA | 2012 | same 2012 forest summary | 3-4 | 9 |
| PGP-75, Mt City, Jarbidge, Ruby and Santa Rosa Ranger Districts | 2012 | same 2012 forest summary | 4 | 12 |

Forest Service amounts are the printed "Total AI Applied" or "Estimated Total AI Applied". The unit is not printed, so none is assigned. Acres are "total acres within 100 ft intercept of noxious weeds and streams". PGP-75, PGP-81 and PGP-83 are Nevada districts. They are stored as Nevada.

## PGP-91 treatment logs

`ndep-pgp91-treatment-logs.csv` has one row per log record.

| Year | File | Pages | Rows | Dates | Mapped |
|---|---|---|---:|---|---:|
| 2019 | PGP-91_06 | 9-28 | 70 | 2019-05-01 to 2019-09-13 | 65 |
| 2021 | PGP-91_04 | 2-45 | 261 | 2021-04-23 to 2021-09-17 | 261 |
| 2022 | PGP-91_03 | 9-29 | 159 | 2022-05-03 to 2022-09-21 | 159 |
| 2023 | PGP-91_02 | 14-28 | 89 | 2023-04-19 to 2023-10-17 | 89 |
| 2024 | PGP-91_02 | 9-12 | 40 | 2024-04-24 to 2024-09-26 | 40 |
| 2025 | PGP-91_01 | 10-57 | 479 | 2025-06-25 to 2025-10-29 | 479 |

Each log is split across two to five pages joined by record number. Record numbers run without gaps. In 2022, Record No. 6 is printed twice for two different dates and places, so 159 rows are numbered 1-158; both are kept.

The 2023 log is bound into the 2024 annual report. Its page headers read "2023 General National Pollution Dischard Elimination System NDEP Permit Number: PGP-91", and every date is in 2023. There is no 2023 annual table.

### Method

Pages were rotated and deskewed, grid lines were removed, and each table was read twice with tesseract: once as a whole page and once by column. Disagreements and cells whose digit count or decimal point did not match the image were read by eye. Rows from every year were spot-checked against the page images, with more checks in 2021 and 2023, which have no annual table. No value was illegible.

### Fields

- `product` uses one name per EPA registration number. The logs print "4-Start Briquet"; it is stored as 4-Star Briquet, the name on the annual tables. Three 2021 Agnique MMFG rows print EPA number 853263-30; they are stored as 53263-30 with a note.
- `application_method` follows the annual table wording: Gloves is Rubber Gloves, Helicopter Service is Rotary Aircraft, the truck foggers are ULV Fogger and the hand foggers are Hand Fogger.
- `amount_as_written` and `amount_column` give the printed value and its column. Where the log names no unit for a quantity, the unit is `count`. 2019 fogging rows use Total gal. Fourteen 2021 rows also print 1 in Qty Applied beside a pounds or fluid ounce amount; the measured amount is used.
- `water_type` is the printed water or area category.
- Coordinates are kept as printed, up to 6 decimal places, the precision of the other mosquito loads in staging. 2025 longitudes are printed to at most 3 decimals.
- `county` comes from the coordinates on Census 2023 county boundaries. All rows are in Washoe County. Two rows near latitude 40.44 are in northern Washoe County.
- Applicator names, location text, addresses and comments are not committed.

### Reconciliation with the annual tables

`ndep-log-reconciliation.csv` compares each PGP-91 annual line with the log sum for the same product and method.

- 2019: 11 of 13 lines match, three of them within rounding. Altosid XR Ingot is 80 in the log and 85 on the annual table; the other 5 stay in the summary. Pyronyl 525 is 5.4688 gallons in the log (700 oz) and 5.27 on the annual table; the log rows are used.
- 2022: only Altosid P35 by Rotary Aircraft, 2800 lbs, matches. See below.
- 2024: all 16 granular lines match. The three tablet lines are not in the log and stay in the summary.
- 2025: the five granular and packet lines match exactly. 4-Star Briquet is 85 of 128 tablets and Natular XRT is 386 of 4,018; the remainders stay in the summary. The report says additional storm drains are included in the annual table. The two VectoMax FG lines stay out of totals.
- 2021 and 2023 have no annual table.

A log row replaces the matching annual line. A line the log does not cover, or the part it does not cover, stays in that year's reduced unmapped summary. No amount is counted twice.

### 2022 amounts

The 2022 Lbs column does not line up with the other columns. Rotary aircraft rows of 46 to 308 acres show 1.25 lbs or less, and ground rows under 2 acres show 720 to 1,600 lbs. The ground values 800, 800 and 1,600 equal the VectoMax FG rotary total of 3,200, and 720 plus the four following rotary values equals the Vectolex FG rotary total of 6,720. The Duplex-G rotary total of 3,760 lbs is plausible for the five Duplex-G flights (790 acres), but the log has no matching large values for the four July 14 flights. The log's pounds add up to 13,592.35 against 16,555.22 on the annual table. Seventeen "Tablet or Fish" rows also name granular products.

The four Altosid P35 rotary rows that match the annual table keep their amounts. The other 155 rows are staged as dated, located applications with the printed amount kept in `raw_props` and left out of totals, and the remaining 2022 annual lines stay in the summary.

### Other log values left out of totals

- 2025: 330 tablet rows print AcresTreat of 0.15 to 25, nearly all storm drains. Those acres are left blank and kept as written.
- 2025 Record No. 51: Vectolex FG printed as Tablet with Quantity 1. The amount is left out of totals.
- 2021 Record No. 125, 128 and 134 and 2023 Record No. 61 print 0 in every amount column. The amount is blank.
- 2019 Record No. 2, 16, 35 and 54 repeat the latitude digits in the longitude, and Record No. 53 falls in Carson City while the log says Reno. These five rows are staged unmapped in Washoe County, with the printed coordinates in `raw_props`.
- 2021 Record No. 8-12 repeat the places, products and amounts of Record No. 3-7 later the same day. They are kept as separate numbered records.

## Suspect annual values kept out of totals

The as-written value is preserved. Nothing was estimated or swapped.

- Douglas County Mosquito Abatement, first treatment year, received February 4, 2013: season acres printed as 26,110. Stored once in `group_acres_as_written`, and not used in totals.
- PGP-82 2014, page 2: Plateau Estimated Total AI Applied 18.5 and acres 0.0821. Both kept as written and not used in totals. Telar XP on the next line prints acres 18.5.
- PGP-82 2014, page 2: Weedar-64 AI printed as 0 while acres are 39.0. The 0 is kept as written and not used in totals.
- Douglas County Mosquito Abatement Annual Report 2020: 150 XR briquets on 30.42795 acres in one application. The detail appendix repeats both figures. The acres are kept as written and not used in totals.
- Douglas County season 2014: Altosid XRG granuels 569 ea. Kept as written and not used in totals. The same product is in lbs in 2012 and 2013.
- The 2025 annual table lists VectoMax FG 336 lbs by Agras T40 UAS and 1840 lbs by Rotary Aircraft. Those amounts are kept as written and not used in totals.

Repeated season or aerial acres are stored once in `group_acres_as_written`, on the first line of the group, rather than on every product line. That applies to the Douglas season acres for 2012, 2013 and 2014, the 2022 season total 10797.07, the 2022 aerial adulticide acres 5450, and the 2020 aerial adulticide acres 5000.

## Build

- `build_ndep_staged_rows.py` reads `ndep-annual-use.csv` and `ndep-pgp91-treatment-logs.csv` and writes `ndep-staged-rows.csv` and `ndep-log-reconciliation.csv`.
- `build_ndep_catalogue.py` writes `ndep-file-catalogue.csv` from the scanned files.
- `render_nv_map.py` renders `states/maps/nv.png`. It needs `shp_poly.py`, `counties_cb/` (Census cb_2023_us_county_20m), `glyph_nv.json`, `pts_sr_NV.json` and `pts_usfs_NV.json`.

## Catalogue

`ndep-file-catalogue.csv` lists all 43 files: permit folder, filename type, content type, permittee, document date, reporting year, pages, contents and disposition.

Notices of intent, the pesticide discharge management plan, and correspondence are reference or planned use, outside totals.

## Water monitoring

`ndep-water-monitoring.csv` records one monitoring statement, outside totals. The 2014 forest summary, page 4, says Nevada Department of Agriculture groundwater analyses on three wells came back negative for any herbicide, and refers to an attachment. No numeric result is printed, and the attachment is not in these files. The file named PGP-93_12 Annual Sampling is a use report, not sampling results.

## Overlap

Existing Nevada records were not replaced.

- Washoe County roads work orders (source 168) and parks usage summaries (source 169) are vegetation and parks pesticide use, not the Vector-Borne Diseases Program mosquito reports in PGP-91.
- Douglas County weeds herbicide treatments (source 36) are 2026 noxious-weed treatments, a different program from mosquito abatement.
- USFS FACTS chemical treatments in Nevada are FY2020-FY2027. The forest summaries here are 2012 and 2014, so the years do not overlap that FACTS load.

## California

The 2012 treatment maps in the Humboldt-Toiyabe National Forest 2012 Annual Report, and the 2014 Carson Ranger District treatment maps, draw the California-Nevada state boundary. The red treatment marks on those maps are on the Nevada side. District boundaries extend toward California, but the mapped treatment marks do not cross the state line. No California rows were added.

## Not transcribed

- The 2020 Douglas County Mosquito Abatement chemical-use detail appendix lists site names, dates, products, amounts and acres, and no coordinates. It stays summarized in the 2020 annual summary.
- Treatment maps, beyond the state-line check above.
- Cover letters that have no product amounts in the file.
- The undated PGP-93 best-practices plan is not among the 43 files.

## Questions for the source

Tracker id: ndep. Page numbers are the page of the scanned file.

1. PGP-91 Annual Report for 2025, dated December 31, 2025 (file "Annual Report 2026-01-05"), page 4, Section C.2.3.3.4. The table lists Product Name VectoMax FG, EPA Reg. No. 73049-429, with Application Method Agras T40 UAS and Amount Applied 336 lbs, and Rotary Aircraft with 1840 lbs. Page 7 says no UAS treatments were conducted in 2025, and the 2025 Appendix B log on pages 10-57 has no VectoMax FG, UAS or rotary aircraft rows. The same two amounts are in the 2024 Appendix B log (file "Annual Report 2024-12-31", page 12, Record No. 38 and 39). Were these two lines carried over from the 2024 report by mistake?
2. Same 2025 report, page 4. Amount Applied for Natular XRT (8329-84) is 4018 Tablets and for 4-Star Briquet (83362-3) is 128 Tablets. The Quantity column of the 2025 Appendix B log, pages 10-57, adds up to 386 and 85. Page 3 says an additional 680 storm drains were treated in 2025 and are included in Section C.2.3.3.4. Is the difference of 3,632 Natular XRT tablets the amount used in those 680 drains, and is 4018 correct?
3. Same 2025 Appendix B log, pages 11-57, column AcresTreat. 330 tablet rows, nearly all with WaterType stormdrain, print 0.15, 0.25, 1, 2 or 25 for one to three tablets. On most 4-Star Briquet rows AcresTreat equals Quantity (for example Record No. 2-6 on page 11). Record No. 399 on page 49 prints 25. Does AcresTreat hold treated acres on these rows, or another measure such as a tablet count or a default value?
4. PGP-91 Annual Report for 2022, dated December 31, 2022 (file "Annual Report 2022-12-30"), Appendix B, pages 9-29. The Lbs column appears shifted against the Product and Equipment columns. On page 13, Record No. 28-31 are Rotary Aircraft treatments of 122 to 298 acres with Lbs of 0.25 to 1.25, while Record No. 37-40 are Rubber Gloves treatments under 2 acres with Lbs of 800, 800, 1600 and 800. On page 25, Record No. 144 (Backpack Blower) has 720 and Record No. 149 (Rotary Aircraft, 94 acres) has 0.05. The four Duplex-G Rotary Aircraft rows on page 22 (Record No. 100-103, July 14, 2022) have Lbs of 1 or less. The page 6 annual table gives Duplex-G Rotary Aircraft 3760 Pounds, VectoMax FG Rotary Aircraft 3200 Pounds and Vectolex FG Rotary Aircraft 6720 Pounds. Is the page 6 table the correct 2022 total, and is there a corrected Appendix B?
5. Same 2022 Appendix B, pages 10-28. 17 rows with Formulation "Tablet or Fish" and a Quantity list Product Altosid P35 or Vectolex FG, which are granules (for example both rows numbered Record No. 6 on page 10). Were these rows a tablet or briquet product? Record No. 6 is also printed twice on pages 9 and 10; are both rows separate treatments?
6. PGP-91 Annual Report for 2019, dated December 31, 2019 (file "Annual Report 2020-04-03"), appendix. Record No. 2, 16, 35 and 54 (pages 10, 15 and 20) print Latitude 39.660943 and Longitude -119.660943. The longitude appears to repeat the latitude digits. Record No. 53 (page 20) prints Latitude 39.119355, which falls in Carson City, while the Muni column on page 19 says Reno. Are corrected coordinates available for these rows?
7. PGP-93 Douglas County Mosquito Abatement NPDES Report received February 4, 2013 (file "Compliance Report 2013-02-04"), page 1, line "Larvaciding: Total acres treated were 26,110". The 2013 and 2014 reports give 482.87 and 481 acres. Is 26,110 the correct larvicide acreage for 2012, or does it include another area or unit?
8. Humboldt-Toiyabe National Forest 2014 Annual National Pesticide Discharge Permit Summary (PGP-82 file "Annual Sampling 2014-07-08"), page 2, PGP-82 table. Plateau (241-365) has Estimated Total AI Applied 18.5 and Total acres within 100ft intercept of noxious weeds and streams 0.0821. The next row, Telar XP, has 18.5 acres, and Plateau in the PGP-81 table on the same page has AI 0.04751. Were the Plateau values entered in the wrong columns? On the same table, Weedar-64 (71368-1) has Estimated Total AI Applied 0 with 39.0 acres. What was the Weedar-64 amount?
9. The following files contain only a cover letter or part of an annual report. Please send the missing report pages if they are on file. The likely explanation is that the report body was filed separately from the cover letter.
   - PGP-93, Douglas County Mosquito Abatement District: 2025 annual report (cover letter dated February 19, 2026), 2023 (February 18, 2024), 2019 (January 21, 2020), 2017 (January 22, 2018), 2016 (January 19, 2017) and 2015 (January 18, 2016).
   - PGP-91, Washoe County Health District: 2014 annual report (cover letter dated January 13, 2015) and the annual report with cover letter dated January 13, 2014.
   - PGP-91, 2021 annual report (cover letter dated December 31, 2021): the Section C.2.3.3.4 product-total table is missing between pages 2 and 3.
   - PGP-91, 2023: the 2023 treatment log is bound into the 2024 annual report (file "Annual Report 2024-12-31", pages 14-28), but there is no 2023 annual report.
   - PGP-82, Humboldt-Toiyabe National Forest: 2016 annual report with maps, enclosed with the transmittal received August 7, 2017 (file "Discharge Monitoring Report 2017-08-07"). The transmittal says treatment maps for PGP-75 and PGP-81 were included.

## California Scope Assessment
SprayMap California covers California's 58 counties; Nevada-only permits (including Washoe County, NV and Douglas County, NV) are out of scope for California map loads.

| Permit | Status | Submittal | Normalized Site / Agency | City | State | CA Scope |
|---|---|---|---|---|---|---|
| `PGP-82` | Approved | 2012-04-20 | Carson and Bridgeport Ranger Districts (Humboldt-Toiyabe National Forest) | — | NV/CA | `possible_ca_overlap` |
| `PGP-84` | Approved | 2012-04-25 | Douglas County Weed Control | Gardnerville | NV | `nv_only_out_of_scope` |
| `PGP-91` | Approved | 2012-06-01 | Washoe County Health District | Reno | NV | `nv_only_out_of_scope` |
| `PGP-93` | Approved | 2012-07-10 | Douglas County Mosquito Abatement | Gardnerville | NV | `nv_only_out_of_scope` |

- `PGP-82` (source typo `Carso and Bridgeport Ranger Districts`) is the only permit with potential California relevance because the Carson and Bridgeport Ranger Districts of the Humboldt-Toiyabe National Forest span both Nevada and California (Lake Tahoe Basin, Alpine, El Dorado, Mono, and Sierra counties). Even so, an NDEP permit covers Nevada jurisdiction; retrieving the `PGP-82` permit PDF from NDEP OnBase would confirm whether any permitted treatment areas cross the state line or overlap California watersheds.

## Privacy & Withheld Fields
- The `PERMIT WRITER` column (NDEP staff names) and workbook author metadata (`creator` / `lastModifiedBy`) are stripped by `../normalize_ndep_pgp.py` and omitted from all committed files.

## Files
- `ndep-file-manifest.csv` — source file SHA-256 manifest (preserved).
- `ndep-pgp-permits.csv` — normalized 4-row permit index (`loaded=false`).
- `normalize_summary.json` — machine-readable summary (`loaded=false`).
- `../normalize_ndep_pgp.py` — reproducible normalizer script.
