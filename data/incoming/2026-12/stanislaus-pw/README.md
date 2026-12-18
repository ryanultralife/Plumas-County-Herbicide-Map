# Stanislaus County Public Works: PRA 2026-0059 responsive records

Released by Stanislaus County Public Works, received 2026-12-17. One scanned, image-only PDF (84 pages).
The PDF and rendered page images are not committed; the file is listed with its sha256 in
`stanislaus-pw-file-manifest.csv`.

Prepared, **not loaded**. Nothing here has been loaded into the database.

## Page layout (verified)

| Pages | Content |
|---|---|
| 1 | 2025 pre-emergent spray road list: 15 roads, 181 acres |
| 2-3 | County pond and drainage easement location lists, grouped by community |
| 4-54 | Printed non-agricultural monthly summary pesticide use reports, permit 5005528, Jan 2020 - Mar 2024 |
| 55-84 | CalAgPermits monthly summary screens, permit 5005528, Apr 2024 - Nov 2026 |

The intake note listed the printed reports as pp.4-55; p.55 is the first CalAgPermits screen (Apr 2024).

## Files

| File | Rows | What |
|---|---|---|
| `stanislaus-pw-2025-preemergent-roads.csv` | 15 | one row per road on p.1, name as written, acres (sum 181) |
| `stanislaus-pw-pond-drainage-locations.csv` | 72 | one row per pond / drainage easement entry on pp.2-3, addresses withheld |
| `stanislaus-pw-monthly-summary-printed-2020-2024.csv` | 148 | product lines of the printed reports, pp.4-54, including the p.23 duplicate and two empty reports |
| `stanislaus-pw-monthly-summary-calagpermits-2024-2026.csv` | 140 | product lines of the CalAgPermits screens, pp.55-84 |
| `stanislaus-pw-monthly-summary-combined-2020-2026.csv` | 283 | printed + screens, p.23 duplicate and empty reports left out, one row per month x product |
| `stanislaus-pw-page-inventory.csv` | 84 | one row per PDF page: type, content, data rows |
| `normalize_summary.json` | | counts, checks, flags, overlap findings, load recommendation |

Every row carries `source_page` and `load_status = not loaded`.

## Transcription

The PDF has no text layer. Pages were rendered to images; pages 1-3 were read visually, and the
monthly summary pages were read by cropping table cells and running tesseract, then checking every
number against the cropped cell images. No value was illegible, so no cell is blank because of
legibility. Quantities stay in the units as delivered (GA, OZ on the printed forms; Gallon, Pounds on
the screens); `quantity_units_normalized` only spells the unit out. Nothing is converted.

Checks:
- Road list acres sum to 181, as the list title states.
- On every monthly report except p.33, the product-line application counts sum to the header
  "Total Applications". On p.33 (May 2022) the lines sum to 6 but the header says 3; both are kept as printed.
- All 229 product lines for Jan 2020 - Dec 2025 match CDPR PUR rows for permit 5005528 on month,
  product, quantity and application count. The 2026 lines (Jan-Nov 2026) have no PUR reference.

**Confidence:** high for the transcribed numbers, product names and registration numbers (cell images
checked, and 2020-2025 confirmed by PUR). Road and pond locations are names only.

## Flags

- p.23 is a second scan of p.22 (July 2021, same document number and report timestamp). It is kept in the
  printed file with `duplicate_of_page = 22` and left out of the combined file.
- pp.14 (Nov 2020) and 49 (Oct 2023) are reports whose table has no product lines and whose total is blank.
  They appear as rows without product data in the printed file only.
- January 2023 has no printed report; June 2024 and September 2024 have no CalAgPermits screen.

## Overlap and load recommendation

These are **monthly summary** use reports: one line per product per month, with no application date,
site, road or location. They are **not loadable as applications**.

- Printed reports (2020 - Mar 2024) and screens (Apr 2024 - Dec 2025) duplicate CDPR PUR monthly
  summary records for permit 5005528, which are already in the statewide PUR 2020-2024 held for the map
  (PUR 2025 is normalized but not loaded).
- The screens do not duplicate the printed reports: they start the month after the printed reports end.
- No rows for permit 5005528 were found in the Stanislaus County open-data PUR files for 2025-2026.
- Jan-Nov 2026 screens are new relative to the PUR data held, but still monthly summaries.

Recommendation: keep as a monthly-summary reference for Stanislaus County Public Works rights-of-way
use. Do not add to `applications`. No `map_agg` rebuild or `CELLS_KEY` bump.

The p.1 road list gives road names and acres for 2025 pre-emergent spraying, with no product or date.
The pp.2-3 lists are pond and easement locations with no pesticide data.

## Privacy

- pp.2-3 list ponds by street address. All house numbers and location descriptions that cite addresses
  or residences are withheld. Kept: community, pond id, road name, cross street, assessor parcel
  number, CSA number, pump and zone columns.
- CalAgPermits screens print a report preparer name; it is not transcribed. The agency street address
  and phone printed on report headers are not transcribed.
- No personal names, emails or phone numbers are in the outputs.

## Reproduce

```
python data/incoming/2026-12/normalize_stanislaus_pw.py <folder or path>/<source PDF>
```

The script checks the PDF's sha256 against the manifest and writes the reviewed transcription
deterministically; reruns are byte-identical.
