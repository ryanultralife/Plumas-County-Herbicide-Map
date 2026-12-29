# Cass County (ND) Vector Control inspections and applications

Source file: InspectionsAndApplications.xlsx, SHA-256 `4a5d32e63ccdf4e1fc33d208819953aa9b0277e6afda2046519cebceff5e63ae`. The raw workbook is not committed.

The sheet has 295,989 rows and mixes inspections with applications. Daily exports repeat earlier list items. Rows were collapsed by list ID, keeping the latest version. Four application rows have no list ID and were kept. 43,612 rows, almost all from the 2020 exports, have no treatment fields, so 2020 applications cannot be separated and were not staged.

## Application decision

Source 175, `nd_cass_county_vector_inspections_applications`: 20,779 rows.

| Group | Count | Decision |
|---|---:|---|
| Product recorded, and amount or acres greater than zero | 20,569 after duplicate-submission removal | Staged. Quantity is evidence of treatment. |
| Product recorded, amount zero or blank, and acres zero or blank | 18,272 before duplicate-submission removal | Kept 10 whose notes state that treatment happened. Excluded 18,251 staged rows that had no such evidence. A product name alone was not treated as evidence. |
| No product, but amount or acres greater than zero | 205 | Kept 200. A recorded amount or acres is evidence of treatment. Excluded 5 whose material is `Test`. |

Inspection rows with no product and no amount or acres were not staged.

Near-duplicate submissions, same site, same treatment timestamp, same product and quantity, different list IDs, were collapsed to the lowest list ID. After the evidence filter, 8 such extras were dropped.

Years: 2022: 3,642; 2023: 4,630; 2024: 5,435; 2025: 4,725; 2026: 2,347.

Five site-and-timestamp pairs have two product lines, each its own list record with its own product and amount. They are kept as separate recorded applications. The counting rule treats one application that covers several places as one application; it does not collapse separate product records from one visit.

## Overlap

Source 78, `nd_cass_county_larvicide_index`, is 296 PLSS section summaries for 2023 and 2024, chemical "Mosquito larvicide". It is the same Cass Vector Control larviciding program as the 2023-2024 larvicide visits in this sheet. The index has no month field. Source 175 has 2023-2024 larvicide visits in May through September, plus barrier-spray visits. Unequal row counts do not make them distinct.

Decision: keep the visit-level applications in source 175 for 2023-2024, and remove the 296 source 78 section rows from staging. The removed rows are backed up in `nd_cass_larvicide_index_source78_backup.csv`. The source 78 metadata row remains, with row_count 0.

Other Cass sources are distinct:

- Source 77 is 85 undated Perm-X ULV adulticide spray sections. This sheet has no Perm-X rows.
- Sources 128 and 129 are Cass County Weed Control herbicide GPS cells and the J & J rights-of-way spray log. Their products are herbicides such as Tordon, Freelexx and Milestone, not mosquito larvicides or barrier sprays.

Rows removed from source 175 in this revision are backed up in `nd_cass_vector_source175_removed_backup.csv`.

## Location and privacy

The sheet has no latitude or longitude. Location is a numeric site code and PLSS township/range/section. No coordinates were derived, so every staged row is unmapped.

The committed CSV fields are state, source key, record id, year, county, operator, activity, chemical, helicopter, acres, blank coordinates, and raw properties limited to treatment date, numeric site code, township/range, section, material amount, application basis and a fixed location note. There are no addresses, residence site names, staff names, emails or free-text notes.

The 92-page handwritten Cass spray-report transcription remains open.
