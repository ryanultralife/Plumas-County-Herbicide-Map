# Nevada Division of Environmental Protection pesticide general permit records

Tracker id: ndep.

The earlier permit index from PGP.xlsx is kept. This pass catalogues the 43 scanned permit files (310 pages) and transcribes annual product totals and the 2024 PGP-91 treatment log. Values were checked against the page images. Units are as printed. Nothing illegible was filled in, and no value was estimated.

## What was transcribed

`ndep-annual-use.csv` has 187 product lines. 128 were already transcribed from the annual reports. 59 more are the PGP-75, PGP-81 and PGP-83 tables printed in the same Humboldt-Toiyabe forest summaries as PGP-82.

These annual lines are stored as 17 unmapped summaries, one per permit and reporting year, in staging source 176, `nv_ndep_pgp_annual_use_summaries`.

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

### 2024 PGP-91 treatment log

`ndep-pgp91-2024-treatment-log.csv` has the 40 Appendix B records in the Annual Report for 2024, pages 9-12. Record numbers run from 1 to 40 with no gap. Dates run from April 24, 2024 to September 26, 2024. Coordinates are as printed, to 6 decimal places, and fall in the Reno-Sparks area of Washoe County (latitude 39.196191 to 39.901273, longitude -119.985176 to -119.685494).

Summed by product and method, the log matches the 2024 annual table for every granular product line:

| Product | Method | Log lbs | Annual table |
|---|---|---:|---:|
| Altosid P35 | Agras T40 UAS | 493 | 493 lbs |
| Altosid P35 | Backpack Blower | 20 | 20 lbs |
| Altosid P35 | Rotary Aircraft | 3760 | 3760 lbs |
| Altosid P35 | Rubber Gloves | 5 | 5 lbs |
| Altosid Pellet | Rubber Gloves | 1 | 1 lbs |
| Duplex-G | Agras T40 UAS | 942.9 | 942.9 lbs |
| Duplex-G | Backpack Blower | 6.5 | 6.5 lbs |
| Duplex-G | Rotary Aircraft | 2800 | 2800 lbs |
| Duplex-G | Rubber Gloves | 6.25 | 6.25 lbs |
| Metalarv | Backpack Blower | 60 | 60 lbs |
| Vectolex FG | Agras T40 UAS | 73 | 73 lbs |
| Vectolex FG | Backpack Blower | 12 | 12 lbs |
| Vectolex FG | Rotary Aircraft | 1200 | 1200 lbs |
| Vectolex FG | Rubber Gloves | 21 | 21 lbs |
| VectoMax FG | Agras T40 UAS | 336 | 336 lbs |
| VectoMax FG | Rotary Aircraft | 1840 | 1840 lbs |

The log does not list the tablet lines on the annual table: 4-Star Briquet 25 Tablets, Altosid XR Briquet 649 Tablets, and Natular XRT 8 Tablets. Record 7 is Altosid XR, formulation Granule, 0.25 lbs, not those briquets. The narrative on page 3 says the treated waters are listed in Appendix B, and that an additional 680 storm drains were treated and are represented in the annual table. Because the log is not complete against the annual table, it does not replace the 2024 annual summary. The 40 dated rows are stored as detail, with `counts_toward_totals` set to no, so the log and the summary are not both counted.

The same 2024 file also binds a 2023 Appendix B log, pages 14-28. That year was not requested and is not transcribed.

Applicator names and location text, including street addresses, are not committed. Coordinates are kept at the printed 6 decimal places, the same precision used by earlier mosquito loads.

### Other logs

- The 2025 Appendix B log, records 1-479, pages 10-57, is readable, but it was not transcribed as dated rows in this pass. It was read for the discrepancy questions. Coordinates on the first page are printed to 3 decimal places. Many location cells are street addresses, which would be dropped.
- The 2022 Appendix B log is readable. It was read for the rotary comparison and was not transcribed as dated rows.
- The 2021 log (PGP-91_04) has dates and coordinates. It was not transcribed. The 2021 annual report does not include the product-total table, so there is no annual summary to reconcile it against.
- The 2019 appendix was not transcribed.
- The 2020 Douglas County Mosquito Abatement chemical-use detail appendix lists site names, dates, products, amounts and acres, and no coordinates. It stays on the annual summary. It does confirm the one Altosid Briquette XR 150 application: 150.0000 briquet and 30.42795 acres on April 24, 2020.

## Suspect values kept out of totals

The as-written value is preserved. Nothing was estimated or swapped.

- Douglas County Mosquito Abatement, first treatment year, received February 4, 2013: season acres printed as 26,110. Stored once in `group_acres_as_written`, and not used in totals.
- PGP-82 2014, page 2: Plateau Estimated Total AI Applied 18.5 and acres 0.0821. Both kept as written and not used in totals. Telar XP on the next line prints acres 18.5.
- PGP-82 2014, page 2: Weedar-64 AI printed as 0 while acres are 39.0. The 0 is kept as written and not used in totals.
- Douglas County Mosquito Abatement Annual Report 2020: 150 XR briquets on 30.42795 acres in one application. The detail appendix repeats both figures. The acres are kept as written and not used in totals.
- Douglas County season 2014: Altosid XRG granuels 569 ea. Kept as written and not used in totals. The same product is in lbs in 2012 and 2013.
- The 2025 annual table lists VectoMax FG 336 lbs by Agras T40 UAS and 1840 lbs by Rotary Aircraft. Those amounts are kept as written and not used in totals. See the questions below.

Repeated season or aerial acres are stored once in `group_acres_as_written`, on the first line of the group, rather than on every product line. That applies to the Douglas season acres for 2012, 2013 and 2014, the 2022 season total 10797.07, the 2022 aerial adulticide acres 5450, and the 2020 aerial adulticide acres 5000.

## Build

`build_ndep_staged_rows.py` reads the two committed CSVs and writes `ndep-staged-rows.csv`. That file is the set of staging records: 17 annual summaries and 40 dated 2024 log rows.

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

- Dated rows from the 2025, 2022, 2021 and 2019 PGP-91 logs, and the 2023 log bound into the 2024 report.
- The 2020 Douglas detail appendix, which has no coordinates.
- Treatment maps, beyond the state-line check above.
- Cover letters for later Douglas mosquito annual reports (2025, 2023, 2019, 2017, 2016, 2015) and the 2014 Washoe cover letters, which have no product amounts in the file.
- The undated PGP-93 best-practices plan is not among the 43 files.

## Questions for the source

Tracker id: ndep.

1. The PGP-91 Annual Report for 2025, dated December 31, 2025, page 2 and page 3, prints "Permit Number: PGP-19" and "Site Permit Number PGP-19". The appendix pages print PGP-91. The same PGP-19 label is on the Annual Report for 2024, December 31, 2024, page 2; the Annual Report for 2022, December 31, 2022, page 2; and the Annual Report for 2019, December 31, 2019, page 2. Is PGP-19 a separate site number, or is it meant to be PGP-91?
2. The PGP-91 Annual Report for 2025, dated December 31, 2025, page 4, lists VectoMax FG, EPA Reg. No. 73049-429, Agras T40 UAS, 336 lbs, and Rotary Aircraft, 1840 lbs. Page 7 says "No UAS treatments were conducted in 2025." The 2025 Appendix B log, pages 10-57, shows Rubber Gloves and Backpack Blower, and no UAS, rotary aircraft, or VectoMax FG. The 2024 Appendix B log, pages 11-12, records VectoMax FG 1840 lbs by Rotary Aircraft on August 28, 2024, and 336 lbs by Agras T40 UAS on September 5, 2024. Were the 2025 VectoMax FG lines copied from 2024?
3. The PGP-91 Annual Report for 2025, dated December 31, 2025, page 3, and the Annual Report for 2024, dated December 31, 2024, page 3, both say an additional 680 storm drains were treated in that year. The 2025 Appendix B log labels most of its rows stormdrain, on the order of 440 rows, not 680. Is 680 a count of drains, and is it correct for both years?
4. The file named "PGP-84 Discharge Monitoring Report 2021-02-17" contains the Douglas County Mosquito Abatement District Annual Report 2020, dated January 21, 2021. The evaluation form on page 1 of that file is marked PGP-84 in the corner, and the permit number field is NVG870001. The permit index lists PGP-84 as Douglas County Weed Control and PGP-93 as Douglas County Mosquito Abatement. Was this 2020 mosquito report filed under PGP-84, or is it the PGP-93 report?
5. The Douglas County Mosquito Abatement NPDES Report received February 4, 2013, for the first year of treating, says "Larvaciding: Total acres treated were 26,110". The next two season reports say 482.87 acres and 481 acres. Is 26,110 acres correct for the first year?
6. The Humboldt-Toiyabe National Forest 2014 Annual National Pesticide Discharge Permit Summary, PGP-82 Carson and Bridgeport table, page 2, prints Plateau as Estimated Total AI Applied 18.5 and acres 0.0821. Telar XP on the next line prints acres 18.5. Were the Plateau values entered in the opposite columns?
7. Please send the PGP-91 treatment logs for 2025, 2022, 2021 and 2019, and the 2020 Douglas County Mosquito Abatement chemical-use detail, in spreadsheet form. The scanned logs are hard to transcribe reliably from the page images, and a spreadsheet would keep the dates, products, amounts and coordinates.
8. Please send the report bodies that are missing where the file is only a cover letter or form: Douglas County Mosquito Abatement annual reports for 2025, 2023, 2019, 2017, 2016 and 2015; Washoe County Health District 2014 cover letters; and the Humboldt-Toiyabe 2016 annual report, whose transmittal is dated August 7, 2017. The likely explanation is that the report itself was filed separately from the cover letter.

The 2024 log supports the 2024 annual VectoMax FG amounts, so that earlier question is settled. The 2025 log records Altosid WSP as Tablet, quantities 1 and 15, which sum to the annual 16, so the missing unit is a tablet count. The 2022 log records Altosid P35 by Rotary Aircraft as 560, 640, 400 and 1200 lbs, which sum to 2800, matching the 2022 annual table. The 2024 log records Altosid P35 by Rotary Aircraft as 3760 lbs and Duplex-G by Rotary Aircraft as 2800 lbs, matching the 2024 annual table. The cross-year swap is not supported for those confirmed figures. The 2022 Duplex-G rotary rows print small Lbs values and do not sum to the annual 3760, so that one annual figure is not confirmed by the log.

"Metulfuron" is printed that way on the forest tables, including the 2014 PGP-83 Telar XP line. It is the source spelling, not a transcription change.

## Earlier permit index

# Nevada Division of Environmental Protection (NDEP) — Tahoe-Area Pesticide General Permits (2026-12-17)

**Status: Not loaded.** Permit index only; no chemical names, application records, poundages, acreages, or coordinates are present in this release.

## Source
- `PGP.xlsx` (10,554 bytes, SHA-256 `5b2166853d1e1a51296f649a8ce25f32190c178f5a224da4e5b90b8211aef7f4`), delivered 2026-12-17 as NDEP's response listing 4 approved Pesticide General Permits that may be in the Tahoe Basin (`GerPermitsRpt`, print date 2026-12-16; `Sheet1` empty). Raw workbook is not committed.
- Full permit documents are hosted in NDEP's interactive OnBase Public Access web application (`https://ndep-onbase.nv.gov/`, document type `NDEP - BWPC - Pesticide General Permit`, searched by permit number) and were **not retrieved** in this pass.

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
