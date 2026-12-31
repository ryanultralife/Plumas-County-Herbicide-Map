# LaSalle County, Illinois: guard rail herbicide spraying, 2020

Prepared for the December 31, 2026 data batch. Nothing has been loaded. The SQL files are not test-run.

## What it is

One scanned PDF, 2020 Guardrail herbicide.pdf, 14 pages, from the LaSalle County Highway Department.

- Page 1: product reference list. Round-Up (EPA 524-529, Glyphosate, 44 oz/acre), Hyvar (81927-77, Bromacil, 768 oz/acre), Esplanade (452-1516 as printed, Indaziflam, 7 oz/acre), Method (432-1565, Aminocyclopyrachlor, 10 oz/acre). Target vegetation: "Perennial Grass / Broadleaf Weeds". Application method: "Truck Mounted Spray Boom". These are target rates, not recorded application amounts, and were not copied into individual daily records. Page 1 prints Esplanade EPA # as 452-1516; this may be a misprint for 432-1516. The printed number is retained as written.
- Pages 2-3: typed summary table "2020 Guard Rail Spraying", columns C.H., SECTION, FEET, DATE and g/foot. 80 rows with lengths; the meaning of g/foot is not explained in the document. An asterisk means "No Breakaway, end pan only".
- Pages 4-14: 11 handwritten daily work sheets listing completed work and materials used.

The six other attachments for 2021-2026 were empty. The county has already been asked about them.

## Rows

14 rows, all 2020, representing 13 daily applications from June 3 to June 24, 2020.

- 11 rows are daily sheets, pages 4-14: June 3, 4, 5, 9, 10, 11, 15, 16, 22, 23 and 24. Together they contain 105 location lines, saved in il_lasalle_county_guardrail_daily_locations_2020.csv.
- 3 rows hold 19 summary-table entries that do not appear on any daily sheet: June 16 (1 entry), June 17 (9) and June 18 (9).
- Count 13 daily applications, one per distinct application_id. The June 16 summary-only entry shares its application_id with the June 16 daily sheet. Do not count location lines as applications.

## Amounts and units as recorded

| Page | Date | Daily amount as recorded | Length as recorded (feet) | Acres as recorded | Additional amount |
|---|---|---|---|---|---|
| 4 | 2020-06-03 | Hy-var / RU mix: 50 gal | 2787.5 | .26 |  |
| 5 | 2020-06-04 | GALLONS: 225; Ru / Hyvar named separately at 7.16 / Acre | 9362.5 | .86 |  |
| 6 | 2020-06-05 | Hyvar / RU mix: 275 gal | 12862.5 | 1.18 |  |
| 7 | 2020-06-09 | R/U Hyvar mix: 150 gal | 5340.5 | .50 |  |
| 8 | 2020-06-10 | Hyvar / Ru mix: 125 gal | 7262.5 | .67 | NEW chemical: 50 gal |
| 9 | 2020-06-11 | Esplande/Method/Attach: 225 | 7437.5 | .68 |  |
| 10 | 2020-06-15 | spray mix: 250 gal | 11,800 | 1.08 |  |
| 11 | 2020-06-16 | spray mix: [unclear] gal | 4277.5 | .4 |  |
| 12 | 2020-06-22 | Gallons mix: 275 Gallons | 11,112.5 | 1.02 |  |
| 13 | 2020-06-23 | Gallon: 175 | 6550 | .60 | LEONORE YARD: 50 gallon |
| 14 | 2020-06-24 | Gallons: 50 | 1225 | .11 |  |

Daily amounts are volumes of mix or volumes labeled only as gallons. They are not divided among locations. Rates are in application_rate_as_recorded. Individual product amounts are otherwise blank. No pounds were calculated.

Safe subtotal for the main daily entries with a clear amount and a written gallon unit: **1,575 gallons**, from pages 4, 5, 6, 7, 8, 10, 12, 13 and 14. Of this, 1,125 gallons are explicitly labeled as mix (pages 4, 6, 7, 8, 10 and 12), and 450 gallons are labeled only as gallons (pages 5, 13 and 14). This is a subtotal only. Excluded from it:

- Page 9: "225", with no unit.
- Page 11: spray mix amount overwritten; unclear.
- Page 8 additional entry: "NEW chemical", "50 gal".
- Page 13 additional entry: "LEONORE YARD", "50 gallon".

Page 14 also records "Esplande" "1/2 oz" and "Attach / method" "1 oz", with no per-area unit. These remain separate.

## Mapped

0 mapped. The records give county highway numbers and section codes, with no coordinates or exact spray points.

## Unclear values

5 of 14 rows are partly unclear:

- Page 4: the rate reads "4 gal/ acres"; the last digit of a circled ".01" value is indistinct.
- Page 5: circled value beginning ".02" is overwritten.
- Page 7: CH 21, E21, the length is overwritten.
- Page 10: CH 9, the last digit of section "N3" is overwritten, and the first digit of the length ending in "62.5" is indistinct. The following length, "437.5", has no section written on its line.
- Page 11: spray mix amount is overwritten; the R/U entry could be 1% or 10%.

## Odd values

- Page 2 and page 11: CH 5, E29, 250 feet. Page 2 DATE is "6/18"; page 11 is dated "6-16-20".
- Page 2 and page 7, both June 9: page 2 has C.H. 21, "Fox R", 450 feet; page 7 has CH 21, "E21", with an overwritten length, followed by a crossed-out line.
- Page 2, June 4: C.H. 32, E2351 appears three times with different lengths (2225, 1275, 175). Page 5 records the same three, so all are retained as separate listed lengths.
- Page 2: C.H. 31, N43, 125 feet, DATE "n/a", g/foot "0". Page 3: C.H. 66, E19, 125 feet, DATE "n/a", g/foot "0".
- Page 2 and page 10: C.H. 2, N35, June 15 is listed on page 2 with g/foot "0.025". Page 10 has a circled ".02" and "231 GPA".
- Page 3: "Total feet" "98068". The 80 summary rows with lengths on pages 2-3 add to 57,553 feet, including the two undated rows. Neither figure was changed.
- Page 3 also lists undated places without lengths: 54 "I-39 Islands", "Leonore fence", "Roundup" "YARD", "yard", and the line "veterar on bridges", kept as written. These are not added as separate applications.
- Page 7 (June 9): the circled CH 21 subtotal is 1865.5. E21 length is unclear; the readable E2175 lengths, 475 and 715.5, sum to 1190.5, a difference of 675. The following line is fully crossed out. The three circled road subtotals (987.5, 1865.5 and 2487.5) add to the written 5340.5 feet. The values are kept as written.
- Page 7: "GAL AT ACRE" "6.0", while the sheet records 150 gal and .50 acres.
- Page 13: the materials table records "Feet" "6550". The individual lengths on that sheet add to 7125, a difference of 575. The line "CH 8 ... E13 575" is present in the daily sheet only.
- Summary pages 2-3 omit many locations that are listed on the daily sheets, for example those for CH 12, CH 13, CH 14 and CH 44. Only 57 of the 80 summary rows match a daily-sheet location on the same date.

## Held

4 summary rows are in il_lasalle_county_guardrail_held_2020.csv and are not in the load SQL: the two n/a rows and the two conflicting rows for CH 5 E29 and CH 21 Fox R. The crossed-out line on page 7 was not made into a record.

## Overlap

A read-only database check on December 30, 2026 found no LaSalle County, Illinois records in staging.state_records or staging.sources, and no matching records in public.applications or staging.pending_applications. The Illinois Tollway roadside records are a separate operator and do not mention LaSalle County.

Within this PDF, 57 summary entries repeat locations and dates on the daily sheets. They are kept only in il_lasalle_county_guardrail_summary_table_2020.csv, which is a reference copy and is not loaded.

## Second reading

All 14 pages were read from scans, and pages 4-14 are handwritten. An independent second reading of pages 1-14 was completed on December 30, 2026 and accepted; its corrections have been applied. Remaining unclear values and missing units are still blank. Record ids are based on page numbers or summary dates and are unchanged.

## Files

- il_lasalle_county_guardrail_herbicide_2020.csv: 14 prepared rows.
- il_lasalle_county_guardrail_herbicide_2020_pending_insert.sql and il_lasalle_county_guardrail_herbicide_2020_undo.sql: load and undo drafts, not run or test-run.
- il_lasalle_county_guardrail_daily_locations_2020.csv: 105 daily location lines, reference only.
- il_lasalle_county_guardrail_summary_table_2020.csv: 80 summary rows and their comparison results, reference only.
- il_lasalle_county_guardrail_held_2020.csv: 4 held summary rows.
- Registration, new-data log, question and tracker notes are drafts.

Employee names and contact details were left out.

## Question for the source

In the 2020 Guardrail herbicide records, CH 5, E29, 250 feet is dated June 16 on daily sheet page 11 and 6/18 in the DATE column of the summary on page 2. Which date is correct?
