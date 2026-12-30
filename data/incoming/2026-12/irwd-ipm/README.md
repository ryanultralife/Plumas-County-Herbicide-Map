# Irvine Ranch Water District IPM plan and annual reports, 2019-2024

Tracker id `ca-irvine-ranch-water-district-herbicide`. Released by the Irvine Ranch Water District and retrieved 2026-12-29.
Prepared for the December 30 daily batch. **Not loaded. No database writes have been made.**

**Caveat: the 2022 annual report is not in this release.** The 2023 report's comparison table gives only a
Jan-Nov 2022 total of 14.34 gal. That comparison figure is kept as reference, and no 2022 application rows are made from it.
More files may follow.

| File | Rows | What |
|---|---|---|
| `irwd-applications.csv` | 175 | confirmed applications: one row per site, product and period (or dated line in 2024) |
| `irwd-planned-policy-reference.csv` | 15 | IPM plan, memoranda, recommendations, comparison totals, zero-use rows, untranscribed handwritten forms |
| `irwd-file-inventory.csv` | 6 | one row per released PDF: pages, period, SHA256, content |
| `normalize_summary.json` | | counts by year, gallon sums by site group, checks |
| `irwd_ipm_pending_insert.sql` | 175 | pending insert into `staging.pending_applications`, not run |

Script: `normalize_irwd.py`. Run it on a folder of `pdftotext -layout` text files named as in the script.
The 2024 Appendix C-2 table is a scanned image; its 44 lines were read by eye and are written into the script.

## Rows by year

| Year | Rows | Gallons of product | Notes |
|---|---|---|---|
| Sept-Dec 2019 | 6 | 1.97 | 0.72 gal Roundup Pro Max at San Joaquin Reservoir; 6 oz Roundup Custom at San Joaquin Marsh; four organic products at Lower Eastfoot, 154 oz (1.20 gal) |
| 2020 | 58 | 15.70 | matches Table C total 15.70 gal |
| 2021 | 40 | 17.41 | 39 NTS basin rows, 14.41 gal Lifeline, matching Table 3; plus 3 gal for Other IRWD facilities with no product or site named, **held out of totals** |
| 2023 (Jan-Nov) | 27 | 12.25 | 26 NTS rows sum to 6.35938 gal, but Table 3 prints 6.484375 gal; San Joaquin Marsh 5.891 gal Roundup |
| 2024 | 44 | 36.875 | matches the Appendix C-2 and Table 2 total |

Amounts are gallons or fluid ounces of product, as reported. **No pounds are derived**: the reports give no
registration numbers or active-ingredient rates. Nothing is estimated. All rows are unmapped, because the reports
name basins and facilities but give no coordinates. Applicator and staff names are not included.

The rows are annual or period totals by basin, not individual applications, except the dated 2019 lines and the
2024 Appendix C-2 lines. The handwritten forms in the appendices give dates for 2020, 2021 and 2023 but are not
transcribed.

## Odd numbers

- 2023 Table 3: the nonzero basin rows sum to 6.35938 gal, 0.124995 gal less than the printed total 6.484375 gal.
  The printed total also equals the Table 2 NTS figure of 6.484 gal. Not resolved; the rows are kept as printed.
- 2023 Table 3 labels its total "Roundup (glyphosate)", but three rows are Lifeline (glufosinate).
- 2021: Table 2 gives 3 gal for Other IRWD facilities without naming a product or facility. Held out of totals.
- 2024: Table 3 in the body prints one SJM Zone 3 date as 04/18/3034. Appendix C-2 prints 04/18/2024, which is used.
- 2024: Table 2 labels 2024 "Jan-Oct", but Appendix C-2 dates run to 12/28/2024, and the narrative says January to December.
- 2024 narrative gives SJM as about 11.3 gal Roundup Pro-Max and 1.3 gal Triclopyr-4; Appendix C-2 gives 11.328125 and 1.34375 gal.
- 2019: the San Joaquin Reservoir form covers 8/27/2019 to 12/31/2019, starting before the September 2019 IPM start.
- 2020: Table D says its numbers are rounded. Ridge Valley A sums to 0.68 against a printed 0.69, and Trabuco to 1.43 against 1.42.
- Manufacturing-use screen: all amounts are field applications of end-use products. None are manufacturing use.

## Overlap

Not yet checked against CDPR PUR rows for Irvine Ranch Water District. Check before any move into `public.applications`.

## Load

`irwd_ipm_pending_insert.sql` inserts the 175 rows into `staging.pending_applications` under batch
`irwd-ipm-2026-12-30`, held outside `public.applications` and all totals. It has not been run.
