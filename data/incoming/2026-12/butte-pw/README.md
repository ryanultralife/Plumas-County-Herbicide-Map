# Butte County Public Works: roadside spray lists by road name and district, 2020-2025

Released by Butte County Public Works in response to records request R007350-120426. The full release
holds 39 files. Only six workbooks are used here: the yearly "Spray List Road Names All Dist's"
workbooks named for 2020, 2021, 2022, 2023 and 2025, and the CAL FIRE grant emergency escape routes
workbook. The other 33 files are address-level and are not used, named or derived from (see Privacy).

Prepared, **not loaded**. Database loads are paused until the IO budget recovers.

| File | Rows | What |
|---|---|---|
| `butte-pw-road-segments-2020-2025.csv` | 2,111 | one row per listed segment (road segment, or District 7 CSA ditch, levee or pond) per list |
| `butte-pw-road-dates-2020-2025.csv` | 2,040 | one row per date cell on those segments |
| `normalize_summary.json` | | input hashes, duplicate check, counts per list |

The lists give road names, county road numbers, from/to cross streets, miles and dates. They carry
**no product, quantity, acres, pounds, operator or coordinates**, so nothing here can become a pounds
record. Segments can be matched to road centerlines later by road name and road number.

## Rows per list

| List | Segments | Spray sheets: road segments | Spray sheets: CSA features | Brushing sheets | Date entries | Parsed dates |
|---|---|---|---|---|---|---|
| 2020 | 406 | 326 | 22 | 58 | 239 | 216 |
| 2021 | 439 | 359 | 22 | 58 | 209 | 199 |
| 2022 (file) | duplicate of 2021, not repeated | | | | | |
| 2023 | 654 | 508 | 25 | 121 | 783 | 629 |
| 2025 | 546 | 521 | 25 | 0 | 706 | 697 |
| CAL FIRE escape routes | 66 | 66 | 0 | 0 | 103 | 103 |

"Parsed dates" counts date cells read as a date or a date range. The rest are text notes in date
cells ("Tree Crew", "n/a", "Complete", a year only) or malformed dates, kept as delivered in `note`.

## Gaps and duplicates

- **2024:** no 2024 workbook was released. The 2025 workbook does carry 2024 dates (146 parsed date
  entries dated 2024), mostly in its "Date" columns, so 2024 is partly visible through the 2025 list
  only. It is not a 2024 list.
- **2022:** the workbook named for 2022 is byte-identical to the one named for 2021 (same SHA-256,
  `cmp` finds no difference), so the content is identical too. Every dated cell in it is dated 2021,
  and the workbook was last saved in January 2022. It is read once, as the 2021 list. **There is no
  separate 2022 spray list in the release.** The 2023 and 2025 workbooks carry some 2022 dates
  (66 and 40 parsed entries), mostly in "Last Sprayed".
- **2022 dates elsewhere:** the 2023 workbook also has an "AFWD Road Mileage 2022" sheet, a brushing
  list, not a spray list.
- **D7 Road Spray sheet in the 2025 workbook:** all 111 segments match the 2023 workbook's
  "D7 Road Spray" sheet in the same order, and each row's "Last Sprayed" equals the 2023 row's date
  (or its "Last Sprayed" where the 2023 row has no date). Its own date columns are empty. It looks
  carried forward from 2023 and adds no 2025 dates. The rows are kept as delivered.
- **Repeated segments:** in the 2023 and 2025 workbooks the "D7 Road Spray" sheet repeats segments
  that are also on the district sheets (mostly sections marked "Sprayed by District 7"). Rows are kept
  per sheet, so segment counts are not counts of distinct roads. `sheet` and `section` tell them apart.

## Sheets

- 2020 and 2021: District 1, 2, 4 and 6 spray lists, a District 7 spray list (CSA open ditches, levees
  and detention ponds), an Emergency Escape Routes Spray list and an Emergency Escape Routes
  Brushing list.
- 2023: D1, D2, D4 and D6 spray sheets (blocks titled "Sprayed by District 7", "Cal Fire Roads" and
  "Sprayed By District"), a D7 Road Spray sheet split into blocks by road district, a D7 CSA spray
  sheet, an Emergency Escape Routes Brushing list and an AFWD brushing list.
- 2025: the same spray sheets as 2023, with no brushing sheets. In the D1 sheet, later blocks repeat
  the header without a title, so their `section` is left blank rather than guessed.
- `activity` is `spray` or `brushing`. Brushing sheets record mechanical brushing (start and
  completion entries), not herbicide, and are kept because they are part of the delivered workbooks.
- `district` is the road district from the sheet or block title; escape-route and AFWD sheets are
  labelled `escape_routes` and `AFWD`. `district_tags` keeps district tags written next to dates,
  such as "(D7)" or "(D5)".
- `date_role`: `date` (unlabelled "Date" columns), `last_sprayed`, `start` / `completed` (brushing),
  `period1_*` / `period2_*` (the two start/finish pairs in the CAL FIRE workbook).

## CAL FIRE escape routes workbook

Titled "Cal Fire Grant Emergency Escape Routes Spraying List", with a project number. One sheet,
66 road segments with priority, road name, from/to cross streets, miles and two start/finish date
pairs, dated 2023 to 2025 (2023: 34, 2024: 12, 2025: 57 parsed dates). It is purely road-level and
holds no addresses, so it is normalized with `source=calfire_escape_routes` and no list year. The
sheet tab is named "Brush", but the title says spraying; `activity` follows the title.

## Flags on road names

- `no_spray_flag`: "(NO SPRAY)" written after the road name (2020 and 2021 lists). Road-level only.
- `dns_flag`: "(DNS)" or "(DNS agreement)" on the road name, read as a do-not-spray agreement.
- `cal_fire_flag`: "(Cal Fire)" on the road name, or a "Cal Fire" block or the CAL FIRE workbook.
- `miles_star`: miles given as "*", which the 2020 escape-route spray sheet explains as "* on spray list".
- `address_annotation_removed`: the road name carried a do-not-spray annotation naming street numbers
  or a property. The annotation is removed (see Privacy).

## Cleaning, never inventing

- Whitespace in names is collapsed; spelling is kept as delivered.
- Malformed dates ("7/720", "1/1521", "1/26//23", "1/298/24", "12/31//24", "1/14-1/1521") are **not**
  guessed. They are kept as delivered with `entry_kind=unparsed`.
- Date ranges ("3/25-4/1/2021") are kept as `date` to `date_end`. "1/27 & 1/28/25" becomes two dates.
- Left-bank levee rows in the 2023 and 2025 CSA sheets sit under a vertically merged name cell; the
  merged name and CSA number are carried down to them (6 rows).

## Privacy

- The 2023 and 2025 lists annotate some road names with do-not-spray street numbers or a property
  name. Everything from "(DNS)" / "Address:" on is removed from 29 road-name cells (2023: 15,
  2025: 14); only `dns_flag` is kept.
- Date cells with crew initials are reduced to the date (6 cells).
- Workbook author metadata names staff and is not read or copied.
- The other 33 files of the release are address-level: 28 Public Works permit PDFs, redacted no-spray
  agreement PDFs, a no-spray agreement form, the no-spray list, an image and a scanned report. One
  file name contains a staff name. None of them, and none of their file names, is committed or
  derived from. This follows the earlier decision to keep Butte Public Works records at county level
  only for address-level material.
- The outputs were checked for addresses, personal names, contact details and local paths.

## Confidence

- **High** for road names, road numbers, cross streets, miles and parsed dates as delivered.
- **Medium** for reading every dated "Date" cell as a spray date: the columns are unlabelled, and some
  hold notes instead of dates.
- **Low** for treating a listed segment with no date as sprayed in that list year. A listing shows the
  segment was on the spray list, not that it was sprayed.
- Brushing rows are not herbicide records.

## Reproduce

`python data/incoming/2026-12/normalize_butte_pw.py <raw folder>`

## Load (pending IO recovery)

None defined. These are road-segment reference lists with no pounds, so no `map_agg` rebuild or
`CELLS_KEY` bump follows.
