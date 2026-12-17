# El Dorado County Department of Transportation: daily spraying reports, 2025-2026 (P010477-120326)

Partial production of 2026-12-16 (two emails) for tracker row `eldorado-dot-roadside`: four scanned
PDFs of the Department's paper **Daily Spraying Report** forms for west slope county roads. The
Department says the files are paper, that state rules require only two years of retention for this
reporting, and that more scans may follow. No records for the Lake Tahoe Basin (the Department says it
does not spray there).

Prepared, **not loaded, not transcribed**. The PDFs are image-only (no text layer; 236 pages, 17.7 MB)
and are **not in git**; they are held off-repo and identified by SHA256 in `el-dorado-dot-file-manifest.csv`.

| File | Pages | Period (file name) |
|---|---|---|
| 1-1-25 to 4-21-25.pdf | 65 | 2025-01-01 to 2025-04-21 |
| 4-22-25 to year end.pdf | 62 | 2025-04-22 to 2025-12-31 |
| 1-1-26 to 4-19-26.pdf | 53 | 2026-01-01 to 2026-04-19 |
| 4-20-26 to present.pdf | 56 | 2026-04-20 to "present" (received 2026-12-16; `period_end` records that date) |

Script: `../normalize_el_dorado_dot.py RAW_DIR` (needs poppler) rebuilds the manifest and summary.

## What each page holds

One form per spray day, mostly handwritten: date; up to six road names ("site name") with acres,
lane miles, labor hours, water quantity (gallons) and a work order number; starting wind speed at the
yard; comments/location with time and maximum wind; and the herbicide quantities in gallons from a
printed product list (Roundup Pro Concentrate, Arrow 2EC, Roundup Custom, Dimension 2EW, Esplanade
200SC, Capstone, Cleantraxx, Transline, Liberate, MSO, spray indicator), plus gloves used.

The forms also carry applicator and driver names and signatures. **Those are not to be transcribed.**

## Pending

- Manual or vision-assisted transcription of the 236 pages (road, date, acres, lane miles, product
  gallons, work order), with an independent re-read check as in the CVWD pilot (`../cvwd/`).
- Road names then need placement on county road centerlines before any map load.
- Not loaded: there is no loader for these forms yet, and no row has been transcribed.
