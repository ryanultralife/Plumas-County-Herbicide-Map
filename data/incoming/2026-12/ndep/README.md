# Nevada Division of Environmental Protection pesticide general permit records

Tracker id: ndep.

The earlier permit index from PGP.xlsx is kept. This pass catalogues the 43 scanned permit files (310 pages) and transcribes annual product totals that were checked against the page images.

## What was transcribed

`ndep-annual-use.csv` has 128 product lines from annual reports. Each value was checked against the page image. Units are as printed. Illegible values were not filled in; none of the annual-total cells used here were illegible. One amount, Altosid Pellet WSP 16 on the 2025 PGP-91 report, page 4, has no unit printed, and the unit is left blank.

These are annual summaries, not dated applications. They are stored as 11 unmapped Nevada summaries, one per permittee and reporting year, in staging source 176, `nv_ndep_pgp_annual_use_summaries`. They have no coordinates, so the Nevada page and map are unchanged.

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

Forest Service amounts are the printed "Total AI Applied" or "Estimated Total AI Applied". The unit is not printed, so none is assigned. Acres are "total acres within 100 ft intercept of noxious weeds and streams". Only the PGP-82 Carson and Bridgeport rows are transcribed. The same forest summaries also print PGP-75, PGP-81 and PGP-83, which are other districts.

## Catalogue

`ndep-file-catalogue.csv` lists all 43 files: permit folder, filename type, content type, permittee, document date, reporting year, pages, contents and disposition.

Notices of intent, the pesticide discharge management plan, and correspondence are reference or planned use, outside totals.

## Water monitoring

`ndep-water-monitoring.csv` records one monitoring statement, outside totals. The 2014 forest summary, page 4, says Nevada Department of Agriculture groundwater analyses on three wells came back negative for any herbicide, and refers to an attachment. No numeric result is printed, and the attachment is not in these files. The file named PGP-93_12 Annual Sampling is a use report, not sampling results.

## Overlap

Existing Nevada records were not replaced.

- Washoe County roads work orders (source 168) and parks usage summaries (source 169) are vegetation and parks pesticide use, not the Vector-Borne Diseases Program mosquito reports in PGP-91. They are different programs. The PGP-91 summaries are annual totals, so they are not stacked as mapped applications.
- Douglas County weeds herbicide treatments (source 36) are 2026 noxious-weed treatments. The mosquito abatement reports are a different program. Douglas County told us the county itself does not use herbicide; the weeds layer is a separate release and was left as is.
- USFS FACTS chemical treatments in Nevada are FY2020-FY2027. The PGP-82 summaries transcribed here are 2012 and 2014, so the years do not overlap that FACTS load. Later forest annual reports are not in this set.

## Not transcribed

- Appendix B treatment logs in the PGP-91 annual reports for 2025 (records 1-479, pages 10-57), 2024 and 2022, and the 2019 appendix.
- The 2021 PGP-91 treatment log (PGP-91_04, 45 pages). The 2021 annual report (PGP-91_05) does not include the product-total table.
- The 2020 Douglas County Mosquito Abatement chemical-use detail appendix.
- Treatment maps.
- Cover letters for later Douglas mosquito annual reports (2025, 2023, 2019, 2017, 2016, 2015) and the 2014 Washoe cover letters, which have no product amounts in the file.
- The undated PGP-93 best-practices plan is not among the 43 files.

Appendix logs include applicator names and street locations. Those fields are not committed.

## Questions for the source

Tracker id: ndep.

1. The PGP-91 Annual Report for 2025, dated December 31, 2025, page 2 and page 3, prints "Permit Number: PGP-19" and "Site Permit Number PGP-19". The appendix pages print PGP-91. The same PGP-19 label is on the Annual Report for 2024, dated December 31, 2024, page 2; the Annual Report for 2022, dated December 31, 2022, page 2; and the Annual Report for 2019, dated December 31, 2019, page 2. Is PGP-19 a separate site number, or is it meant to be PGP-91?
2. The PGP-91 Annual Report for 2025, dated December 31, 2025, page 4, Section C.2.3.3.4, lists VectoMax FG, EPA Reg. No. 73049-429, Agras T40 UAS, 336 lbs, and Rotary Aircraft, 1840 lbs. Page 7, Appendix A, Figures 1 and 2, says "No UAS treatments were conducted in 2025." Were any UAS applications made in 2025?
3. The PGP-91 Annual Report for 2024, dated December 31, 2024, page 4, lists the same VectoMax FG amounts: 336 lbs by Agras T40 UAS and 1840 lbs by Rotary Aircraft. Are those the 2024 amounts?
4. The PGP-91 Annual Report for 2025, dated December 31, 2025, page 3, and the Annual Report for 2024, dated December 31, 2024, page 3, both say an additional 680 storm drains were treated in that year. Is 680 correct for both years?
5. The PGP-91 Annual Report for 2025, dated December 31, 2025, page 4, lists Altosid Pellet WSP, EPA Reg. No. 2724-448, Rubber Gloves, amount 16, with no unit. What unit applies to that 16?
6. The file named "PGP-84 Discharge Monitoring Report 2021-02-17" contains the Douglas County Mosquito Abatement District Annual Report 2020, dated January 21, 2021. The permit index lists PGP-84 as Douglas County Weed Control, and PGP-93 as Douglas County Mosquito Abatement. Was this 2020 report filed under PGP-84, or is it the PGP-93 report?
7. The Douglas County Mosquito Abatement District Annual Report 2020, page 6, Air Applications: Larvicide, lists Altosid XRG Ultra with EPA Reg. No. 73049-20. Which EPA registration number belongs on that line?
8. The Douglas County Mosquito Abatement NPDES Report received February 4, 2013, for the first year of treating, says "Larvaciding: Total acres treated were 26,110". The second-year report received January 24, 2014, says 482.87 acres, and the NPDES Report for Season 2014, dated January 22, 2015, says 481 acres. Is 26,110 acres correct for the first year?
9. The Humboldt-Toiyabe National Forest 2014 Annual National Pesticide Discharge Permit Summary, PGP-82 Carson and Bridgeport table, page 2, prints Plateau as Estimated Total AI Applied 18.5 and acres 0.0821. Were those two Plateau values entered in the opposite columns?
10. The Humboldt-Toiyabe National Forest 2012 Annual National Pesticide Discharge Permit Summary, PGP-82 table, page 3, prints Milestone VM acres as ".5749". Is a digit missing before the decimal point?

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
