# Cass County (ND) Vector Control inspections and applications

Source file: InspectionsAndApplications.xlsx, SHA-256 `4a5d32e63ccdf4e1fc33d208819953aa9b0277e6afda2046519cebceff5e63ae`. The raw workbook is not committed.

The sheet `OpenRecordRequest` has 295,989 rows and mixes inspections with applications. Daily exports repeat earlier list items. Rows were collapsed by list ID, keeping the latest version. Four application rows have no list ID and were kept. 43,612 rows, almost all from the 2020 exports, have no treatment fields, so 2020 applications cannot be separated and were not staged. There is no 2021 year in the sheet.

## What was staged

Source 175, `nd_cass_county_vector_inspections_applications`: 39,035 rows.

A row is treated as an application when it records a product other than blank, `(None)` or `Test`, including rows whose amount and acres are zero or blank. Some of those notes say the site was treated with no quantity entered. 205 further rows have a positive amount or acres but no product; those are staged with the product left blank.

Not staged:

- inspection rows with no product and no amount or acres
- 6 rows whose material is `Test`
- 19 duplicate submissions: same site, same treatment timestamp, same product and quantity, different list IDs; the lowest list ID was kept

Years of staged rows, from the treatment date: 2022: 5,699; 2023: 7,647; 2024: 9,113; 2025: 10,214; 2026: 6,362. Four rows have year field 1900; their treatment dates are in 2025 and that year is used.

Products: Vectoprime FG 27,282; Aquabac 200 G 3,608; Metalarv S-PT 3,579; Wisdom TC 1,997; Altosid P35 1,649; Altosid XR Briquet 439; Zenivex E4 271; Vectobac 12AS 3; Vectobac G 1; material code `09` 1; product not recorded 205. Wisdom TC and Zenivex E4 are labeled barrier spray applications. The others with a product are labeled mosquito larvicide applications.

Recorded acres greater than zero sum to 26,577. Zero acres are stored blank.

## Location and privacy

The sheet has no latitude or longitude. Location is a site code and PLSS township/range/section. No coordinates were derived, so every staged row is unmapped. That also avoids publishing points at private residences.

Staff names, emails, certification numbers, resident names, street addresses and free-text notes are not in the committed CSV or in staging.

## Overlap with the larviciding index

Source 78, `nd_cass_county_larvicide_index`, is 296 PLSS section summaries for 2023-2024, with treated-site counts. It is the same Vector Control larviciding program. Section treated-site counts and acres do not match these visit rows, so source 78 was kept and not replaced. The North Dakota page row count includes both the section summaries and these application visits.

Source 77 is undated ULV Perm-X adulticide spray sections. This sheet has no Perm-X rows.

The 92-page handwritten Cass spray-report transcription remains open.
