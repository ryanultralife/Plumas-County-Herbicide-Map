# Madera County Agricultural Commissioner: two new workbooks (checked 2026-12-30)

Comparison only. Nothing was loaded, and no stored rows, repair files or #486 were changed. Database checks were read-only.

## What the files are

Both files are county pesticide use exports for **2021 only**. They are not notices, permits or site lists, and they contain no 2026 rows.

| File | Sheet | Rows | Dates | Report type in search criteria |
|---|---|---:|---|---|
| 2021 Madera County PURs.xlsx | PermitUseReport | 92,451 | application end dates 2021-01-01 to 2021-12-31 | PUR, applied 1/1/2021 to 12/31/2021 |
| 2021 Madera County MonthySummaryResults.xlsx | MonthySummaryResults | 7,828 | report months 2021-01 to 2021-12 | MONTHLY_NON_PROD_AG, 1/2021 to 12/2021 |

Both search-criteria sheets show the export date 12/30/2026.

### Status codes

Permit use reports (92,451):

| Status | Rows |
|---|---:|
| ACC/DPR | 92,287 |
| REJ/DPR | 135 |
| INC/DFT | 25 |
| VLT/DPR | 2 |
| VAL/DPR | 2 |

Monthly summaries (7,828):

| Status | Rows |
|---|---:|
| ACC/DPR | 7,110 |
| OK/SUB | 413 |
| REJ/DPR | 184 |
| INC/DFT | 86 |
| OK/DFT | 24 |
| ERR/DFT | 10 |
| INC/CTY | 1 |

## Effect on the approved Madera 2026 figures

**No change.**

| Approved figure | Rows | lb | Change from these files |
|---|---:|---:|---|
| Accepted individual uses, 2026-01-01 to 2026-12-10 | 89,599 | 6,181,058.77 | 0 rows, 0 lb |
| Accepted monthly summaries, kept separate | 8,084 | 217,644.48 | 0 rows, 0 lb |

Added, changed and removed rows against the approved 2026 figures: 0, 0 and 0.

## Comparisons

- Earlier Madera files: the 2022-2026 county workbooks from 2026-12-29 contain only their own years. The earlier load README says the county sent no 2020 or 2021 workbooks, so these two are the first 2021 county exports.
- Document numbers: no 2021 monthly-summary document appears in the 2022-2026 monthly summaries. Some 2021 permit-use document numbers also appear in the 2022 workbook (179 documents) and the 2023 workbook (22 documents), mostly numbers of the form 062-22-... and 067-23-.... Those later rows are dated 2022 and 2023. No 2021 document number appears in the 2026 workbooks, apart from blank document numbers.
- The 2,748 not-accepted 2026 rows (2,675 individual uses on mapped locations, 73 monthly summaries): none of their 484 document numbers appears in the 2021 files. **No held 2026 row now has an accepted status.**
- The 833 late-filed rows in staging (batch madera-ag-2026-12-29, years 2022-2025, all ACC/DPR, hold reason awaiting_statewide_repair): none of their document numbers appears in the 2021 files. The only shared value is a blank document number, which is not a match. Their status is unchanged.
- Database, read-only: public.applications holds 100,431 rows for source cpra-madera-ag, all 2026, 6,574,599.22 lb. CDPR PUR already holds 99,489 Madera rows for 2021 (source pur). staging.pending_applications holds the 833 late-filed rows for 2022-2025 and no 2021 rows.

## Not prepared for loading

2021 is already covered by CDPR PUR. Finding any 2021 county lines that CDPR does not have would need the same late-filed matching used for 2022-2025, and that was not done here. No CSV or load SQL was written for these files.

## Question for the source

None needed for the 2026 figures.
