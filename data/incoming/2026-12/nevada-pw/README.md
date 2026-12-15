# Nevada County Public Works: weekly roadside herbicide work log (2025-2026)

Released by Nevada County, received 2026-12-14. One workbook, sheet "Weekly Data", 124 work days from 2025-05-15 to 2026-12-02 (2025: 55, 2026: 69).

Prepared, **not loaded**. Database loads are paused until the IO budget recovers.

| File | Rows | What |
|---|---|---|
| `nevada-pw-weekly-2025-2026.csv` | 124 | one row per work day: roads, products, weather, crew size, hours, public-interaction note |
| `nevada-pw-weekly-roads.csv` | 707 | one row per work day x road name (111 distinct names) |

## What it is

Brand names applied per day (days): LIFELINE-HV 89, MAGNIFY HV 87, ESPLANADE 200SC 23, CAPSTONE 11, DIMENSION ULTRA 40 WP 5. No operator, permit, registration number, quantity, acres, pounds or coordinates are in the sheet, so **no pounds can be derived** and the rows cannot be loaded as application records. Roads are named only; they can be matched to road centerlines later. **Confidence: high for dates and brand names as delivered; medium for road matching; low for any quantity (none given).**

## Cleaning, never inventing

- The export cuts road names at 20 characters. 21 road mentions cut at " ROA" are completed to " ROAD" (noted in `name_note`). 27 other names are probably cut (for example one ending "-GRA" and one ending "HIGH") and are kept as delivered with `name_truncated=1`; they are not guessed.
- `hours_worked_decimal` reads the clock-time cell as hours:minutes of work (assumption; medium confidence).
- One work day has a public-interaction note naming a road; no personal details.

## Privacy

The workbook holds no names, addresses or phone numbers. The delivery's scanned PDFs (they show a contractor address and phone and a preparer name) and an image of an individual's applicator license card are **not** committed; see `../pw-reports-triage.md`.

## Reproduce

`python data/incoming/2026-12/normalize_nevada_pw.py <raw folder>`

## Load (pending IO recovery)

None defined: reference file for road matching. No `map_agg` rebuild or `CELLS_KEY` bump.
