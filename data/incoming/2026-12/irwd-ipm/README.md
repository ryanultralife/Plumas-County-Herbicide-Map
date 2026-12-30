# Irvine Ranch Water District IPM plan and annual reports, 2019-2024

Tracker id `ca-irvine-ranch-water-district-herbicide`. Released by the Irvine Ranch Water District and retrieved 2026-12-29.
Loaded on December 30, 2026 into `staging.pending_applications` (batch `irwd-ipm-2026-12-30`), held outside `public.applications` and all public totals.

**Caveat: the 2022 annual report is not in this release.** The 2023 report's comparison table gives only a
Jan-Nov 2022 total of 14.34 gal. That comparison figure is kept as reference, and no 2022 application rows are made from it.
More files may follow.

| File | Rows | What |
|---|---|---|
| `irwd-applications.csv` | 175 | confirmed applications: one row per site, product and period (or dated line in 2024) |
| `irwd-planned-policy-reference.csv` | 15 | IPM plan, memoranda, recommendations, comparison totals, zero-use rows, untranscribed handwritten forms |
| `irwd-file-inventory.csv` | 6 | one row per released PDF: pages, period, SHA256, content |
| `normalize_summary.json` | | counts by year, gallon sums by site group, checks |
| `irwd_ipm_pending_insert.sql` | 175 | insert into `staging.pending_applications`, applied 2026-12-30 |

Script: `normalize_irwd.py`. Run it on a folder of `pdftotext -layout` text files named as in the script.
The 2024 Appendix C-2 table (PDF pp. 199-200) is digital text; its 44 lines are written into the script and were checked against the digital text and visually.

## Rows by year

| Year | Rows | Gallons of product | Notes |
|---|---|---|---|
| Sept-Dec 2019 | 6 | 1.97 | 0.72 gal Roundup Pro Max at San Joaquin Reservoir; 6 oz Roundup Custom at San Joaquin Marsh; four organic products at Lower Eastfoot, 154 oz (1.20 gal) |
| 2020 | 58 | 15.70 | matches Table C total 15.70 gal |
| 2021 | 40 | 17.41 | 39 NTS basin rows, 14.41 gal Lifeline, matching Table 3; plus 3 gal Roundup Pro Max at San Joaquin Reservoir (irwd-104). All 17.41 gal are included in totals. |
| 2023 (Jan-Nov) | 27 | 12.25 | 26 NTS rows sum to 6.35938 gal, but Table 3 prints 6.484375 gal; San Joaquin Marsh 5.891 gal Roundup |
| 2024 | 44 | 36.875 | matches the Appendix C-2 and Table 2 total |

Amounts are gallons or fluid ounces of product, as reported. **No pounds are derived**: the reports give no
registration numbers or active-ingredient rates. Nothing is estimated. 31 of 175 rows are placed at approximate points for named facilities; 144 are unmapped (see Locations). Applicator and staff names are not included.

The rows are annual or period totals by basin, not individual applications, except the dated 2019 lines and the
2024 Appendix C-2 lines. The handwritten forms in the appendices give dates for 2020, 2021 and 2023 but are not
transcribed.

## Odd numbers

- 2023 Table 3: the nonzero basin rows sum to 6.35938 gal, 0.124995 gal less than the printed total 6.484375 gal.
  The printed total also equals the Table 2 NTS figure of 6.484 gal. Not resolved; the rows are kept as printed.
- 2023 Table 3 labels its total "Roundup (glyphosate)", but three rows are Lifeline (glufosinate).
- 2021: Table 2 gives 3 gal for Other IRWD facilities without naming a product or facility. For irwd-104, the site comes from pages 6 and 10 of the same 2021 report (San Joaquin Reservoir), and the product comes from page 10 (Roundup Pro Max Herbicide). Page 10 reports the same 3 gallons. The row is now included in totals and mapped to that reservoir; its active ingredient is left blank because the 2021 report does not state it.
- 2024: Table 3 in the body and Appendix C-2 both print one SJM Zone 3 date as 04/18/3034. For irwd-160, the written date is retained, the application date is left blank and the period is marked unclear; the record remains part of the 2024 report.
- 2024: Table 2 labels 2024 "Jan-Oct", but Appendix C-2 dates run to 12/28/2024, and the narrative says January to December.
- 2024 narrative gives SJM as about 11.3 gal Roundup Pro-Max and 1.3 gal Triclopyr-4; Appendix C-2 gives 11.328125 and 1.34375 gal.
- 2019: the San Joaquin Reservoir form covers 8/27/2019 to 12/31/2019, starting before the September 2019 IPM start.
- 2020: Table D says its numbers are rounded. Ridge Valley A sums to 0.68 against a printed 0.69, and Trabuco to 1.43 against 1.42.
- Manufacturing-use screen: all amounts are field applications of end-use products. None are manufacturing use.

## Locations

The reports themselves give no coordinates. San Joaquin Marsh and the named reservoirs are placed at an approximate
point for that place from OpenStreetMap. Sections 3.1-3.5 of the 2019 IPM plan identify these as IRWD facilities.

| Place | Rows | Latitude | Longitude | OpenStreetMap |
|---|---|---|---|---|
| San Joaquin Marsh | 13 | 33.665406 | -117.843245 | [relation 10840802](https://www.openstreetmap.org/relation/10840802) |
| San Joaquin Reservoir | 16 | 33.617247 | -117.842094 | [way 172604734](https://www.openstreetmap.org/way/172604734) |
| Rattlesnake Reservoir | 1 | 33.728317 | -117.739576 | [way 59430343](https://www.openstreetmap.org/way/59430343) |
| Syphon Reservoir | 1 | 33.710367 | -117.730616 | [way 60419494](https://www.openstreetmap.org/way/60419494) |

The marsh point is for the OpenStreetMap area named San Joaquin Marsh, which contains the wildlife sanctuary.
The nine 2024 rows for San Joaquin Marsh Zones 1-4 share this point, because the individual zones are not located.
These points do not show where within a facility the product was applied.
No extracted row is for Sand Canyon Reservoir.
The 144 Natural Treatment System basin rows stay unmapped, including the 2021 basin row named "Sand Canyon".
Totals included in the prepared rows are 17.41 gal for 2021 (previously 14.41 gal) and 84.20538 gal across all years (previously 81.20538 gal). No rows are held out of totals.

## Handwritten forms

The handwritten forms (2024, 2023, 2021 and 2020, newest first) are queued for transcription behind Albuquerque
and Lancaster. When a form duplicates a summary-table row, the form replaces that row rather than being added on top.

## Overlap with state pesticide-use records (checked 2026-12-29)

A read-only check compared these rows with CDPR PUR and other application records for Orange County, 2019-2024.
No confirmed duplicate was found, but overlap cannot be ruled out for state rows that have no operator.

- Operator and permit: no operator name or application owner matches Irvine Ranch Water District, IRWD or LandCare
  in Orange County. The IRWD reports give no permit number to compare. The database has no Orange County state
  pesticide-use records for 2019.
- Related operators: the state records include Irvine Ranch Conservancy, Orange County Water District and Serrano
  Water District. These are separate organizations, and their names alone do not make their records IRWD applications.
- Sites: no state row names the IRWD marsh, reservoirs or treatment system in its text fields. State pesticide-use
  rows near Rattlesnake and Syphon Reservoirs use different chemicals. Nearby rows with matching chemicals near
  Syphon Reservoir are Caltrans records.
- Products and periods: for 174 IRWD rows that name a product, the county has some state rows for the same product
  in the same month or period for 150 of them (2020: 55, 2021: 39, 2023: 27, 2024: 29; 2019: 0). That check predates the correction to irwd-104; all 175 rows now name a product, and irwd-104 was not rechecked against state records.
  Most Orange County state rows have no operator. Units differ (state pounds of active ingredient versus IRWD product
  volume), and state records are often monthly, so a shared product and period is only a possible overlap.

Handling: all 175 IRWD rows are kept. If a confirmed duplicate is found later, keep the state record in the public
totals and mark the IRWD row as linked detail, or replace the IRWD row through a single reviewed change, so the
same application is counted once. Until then the IRWD rows remain held in staging.

## Load

`irwd_ipm_pending_insert.sql` inserts the 175 rows into `staging.pending_applications` under batch
`irwd-ipm-2026-12-30`, held outside `public.applications` and all totals. It was applied on December 30, 2026.
