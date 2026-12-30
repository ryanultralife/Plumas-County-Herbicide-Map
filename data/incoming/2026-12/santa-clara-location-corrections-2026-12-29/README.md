# Santa Clara location corrections (queued 2026-12-29)

Santa Clara County answered location questions for request #26-2393 (tracker id `scc-ag-sites`). 4,609 corrections
to existing CDPR PUR rows are queued in `staging.pending_applications` with action `correct_location` and
`batch = 'santa-clara-location-corrections-2026-12-29'`. No application row, aggregate or `CELLS_KEY` changed.

| Permit | Site | Reported | Corrected | Rows | Confidence |
|---|---|---|---|---:|---|
| 430632U | 02 | M07S03E24 | M10S03E24 | 4,402 (2022: 425, 2023: 1,413, 2024: 2,172, 2025: 392) | high |
| 431023R | 29, 30, 31, 32 | M11S04E11 | M11S04E16 | 207 (2022) | medium |

- **430632U site 02.** The county confirmed the site is in township 10S, not 07S. The county outline lies mostly in M10S03E24. 2022, 2024 and 2025 rows carry site 02. The 2023 rows are assigned by the reported section, because the local 2023 extract has no site ids and this permit reports only two sections.
- **431023R.** The county said the 2022 reports submitted to it do not include M11S04E11. The 543 lines it sent all use M11S04E16, M11S04E21 or M11S04E22, but they cover only 2022-09-10 to 2022-12-23, while the 207 M11S04E11 rows fall in January through August 2022. The correction rests on the county's statement and on the outlines, which sit in M11S04E16.

## Not queued

- 430632U also reports M07S03E24 in 2020 (2,170 rows) and 2021 (517 rows). The county outlines start in 2022, so these are left for confirmation.
- 431023R also reports M11S04E11 in 2020 (211 rows) and 2021 (203 rows). The answer covered 2022 only.
- The county said site outlines are in the intended locations. Other mismatched sites are not corrected here.

## Applying after the repair

Each queued row is keyed by the existing `app_id`. `lat`, `lon` and `plss` are the corrected CDPR section centroid,
and `details` keeps the reported section. Apply these after the statewide repair, which would otherwise move the rows
back to the reported section's centroid. Then refresh the aggregates and add the 2022 and 2024 field links that were
skipped for these sites.
