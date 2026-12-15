# CVWD 2026 monthly herbicide spray sheets: transcription pilot

The 2026 month-named scans from the Coachella Valley Water District release (request 26-692): files 097 to 107 and 109, 192 pages, one handwritten "Rules and equipment safety regulation for herbicide spraying" sheet per page. This is a pilot; the other years (2020-2024, 2025 scan-timestamp files, fiscal-year compilations, daily use reports) are **not** transcribed. Prepared, **not loaded**.

Method: each page image was read with vision assistance (not OCR; plain OCR cannot read this handwriting, see `../cvwd-triage.md`). A random sample of 50 pages (26%, stratified by file) was then re-read independently by a second reader who had not seen the first reading, and the two were compared field by field. The 15 sampled pages that disagreed were settled by a third look at the image.

| File | Rows | What |
|---|---|---|
| `cvwd-2026-sheets-transcription.csv` | 368 | one row per product line: 193 AquaMaster rows (one per application), 174 surfactant rows, 1 extra margin product line |
| `cvwd-2026-sheets-reads-firstpass.jsonl` | 192 pages | first reading, before any correction |
| `cvwd-2026-sheets-reread.jsonl` | 50 pages | independent re-read of the sample |
| `cvwd-2026-sheets-reads.jsonl` | 192 pages | final reads (first pass plus the 15 adjudicated pages) |
| `cvwd-2026-sheets-check.csv`, `-check-summary.json` | 50 | field-level comparison, first pass vs re-read |
| `cvwd-2026-sheets-adjudication.csv` | 18 | each disagreement, both readings and how it was settled |

Scripts: `../check_cvwd_2026_sheets.py` (comparison) and `../build_cvwd_2026_sheets.py` (CSV from the final reads).

## Columns

source_file, source_page; sheet_date_as_written and sheet_date_iso; location_text (as written: canal, drain, avenue or milepost range); length_ft and length_ft_as_written (the "LF" figure); product, amount, unit; tank_water_gal; amount_basis (circled chart row, or none marked / ambiguous); derived_glyphosate_lb_ai and derived_flag; confidence (high, medium, low, per application); independent_check (agree, disagree, not_sampled, from the first-pass comparison); illegible_fields; flags; reader_notes.

What an amount means: the sheet has a printed mixing chart (gallons of water, gallons of AquaMaster, gallons of surfactant). The applicator circles the row used for the tank. So the AquaMaster amount is the **tank-mix volume of product for that sheet**, taken from the circled row, in gallons. The surfactant amount is the chart's third column (gallons); the sheet does not name the surfactant product. Margin lines such as "R-11 = 7.18" are kept as written with no unit (none is written).

## Derived pounds

`derived_glyphosate_lb_ai` = AquaMaster gallons x 5.4 lb a.i. per gallon (the label states 5.4 lb of glyphosate, isopropylamine salt, per gallon of product; 4.0 lb acid equivalent). It is a calculation from the mix volume, **not a reported pounds figure**, and is flagged on every row that has it (174 rows; blank where the mix row is not marked or is ambiguous).

## Agreement check (50 sampled pages, before adjudication)

| Field | Agree | Rate |
|---|---|---|
| date | 45 of 49 | 91.8% |
| location text (word match, similarity 0.8 or more) | 46 of 49 | 93.9% |
| length in feet | 41 of 49 | 83.7% |
| mix (water, AquaMaster, surfactant) | 48 of 49 | 98.0% |
| margin products | 49 of 49 | 100% |
| whole page, every field | 35 of 50 | 70.0% |

(One page, 097-15, is counted only in the whole-page figure because the two readers split it into a different number of applications.) The disagreements were mostly single misread digits in handwritten footage (for example 3,741 or 8,741; 4,850 or 4,550) and in dates. The 15 sampled pages that disagreed were settled by a third look: on 2 pages the second reader's value was right and replaced the first, on 4 pages the field was blanked because the digit could not be settled, on 6 pages the first reading was confirmed, and 3 pages were structural differences only (how segments were recorded). **The 142 pages that were not sampled have a single reading.** Their expected error rate is the one above, concentrated in lengths and dates; read length_ft in particular as medium-to-low confidence even where the row says high.

## What is blank or doubtful (193 applications)

- Date: 15 blank (the line was left empty on the sheet, or the digits are blotted or crossed). 19 dated sheets carry a year as written other than 2026 (16 read 2024, 2 read 2025, 1 reads 2023), for example 7-9-24 on sheets filed under July 2026. They are kept as written and flagged `year_as_written_not_2026`; they may be misdated by the applicator or misfiled, and the readers could not always tell a written 4 from a 6 (the 2024 reads were re-checked by eye). 5 sheets have a date month that differs from the file month.
- Location: 1 blank; 5 partly read ("[?]" for the unreadable part). Several entries use "0.5" or "D.S", which may be the same abbreviation; copied as written.
- Length in feet: 39 blank. The causes: no LF written, several segment figures with no total, footage written as an area, a digit that could not be settled, or a decimal point where a comma belongs.
- Mix: 19 of 193 have no AquaMaster amount (15 ambiguous: two rows circled, or circles that do not agree across columns; 4 nothing marked).
- Confidence: 93 high, 87 medium, 13 low.
- 2 pages record two applications; some pages list several segments with a written total, kept as one application with the total as the length.

## Mappability

Locations are canal, drain, avenue or milepost text, with no coordinates and no section numbers. They cannot be placed on the map from this alone (see the triage doc).

## Not transcribed, on purpose

Applicator signatures and names, truck numbers, work-order numbers. The few handwritten line items that were not products or lengths are left out.
