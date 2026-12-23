# Caltrain public-records release, NextRequest #26-255: herbicide SDS sheets and weed sprayer access locations

- Source: Caltrain (Peninsula Corridor Joint Powers Board), NextRequest #26-255, released 2026-12-23. 7 files.
- Raw files are held outside git and are not committed. `caltrain-release-documents.csv` lists every file with its SHA-256 and role. The docx metadata names the person who last modified it, so the docx stays out of git.
- Status: **nothing loaded** to `public.applications` and nothing staged. The release has no application records. The tracker entry `caltrain-row-herbicide` stays `delivered`.

## What the release is

| File | Content |
|---|---|
| 6 SDS PDFs | Safety data sheets for Alligare Promenade SC (EPA 81927-78), Credit 5.4 Extra (71368-126, glyphosate), Esplanade 200SC (432-1516), Milestone (aminopyralid), Novita MSO XTRA (adjuvant) and Oust XP (432-1552, sulfometuron-methyl). These show which products are on hand. They do not show that any product was applied, where, or when. |
| Weed sprayer FY 27 FY 28 fixed.docx | One table, "OFF ROAD ACCESS LOCATIONS FOR WEED SPRAYER", held as an embedded picture (EMF). Columns: Milepost, Tracks, short description, Map Page, Aprox Acres. The note says "shaded areas can be sprayed from hyrail truck using long spray pattern". |

## Access locations

`caltrain-weed-sprayer-off-road-access-locations.csv`: 45 rows, transcribed by eye from a 300 dpi rendering of the picture and checked against it.

- 22 rows are shaded, meaning the location can be sprayed from a hyrail truck with a long spray pattern.
- The printed "Aprox Acres" add up to 72.83. These are approximate planned areas, not treated acreage.
- Mileposts run from 0.0 to 50.94. They are kept as printed. No coordinates are derived, because milepost-to-coordinate conversion would add positions the source does not give.
- There are no dates, products, rates or amounts. Every row is marked `planned/accessible spray location (not an application record)`.

## Database check

- `public.operator_names` has no Caltrain, Peninsula Corridor Joint Powers Board or Transit America Services (TASI) operator.
- `public.applications` has no Caltrain or rail right-of-way source. There is nothing to match these rows against, and nothing to load.

## Follow-up request: worth doing

Caltrain closed #26-255 and said additional application logs are held by its contract operator, Transit America Services, Inc. (TASI). A follow-up request is worthwhile, because this release gives only product safety sheets and a planned access list, with no applications.

Ask Caltrain (and through it TASI) for:

1. TASI's herbicide application logs or daily spray reports for the Caltrain right-of-way, track, yards and stations, January 1, 2020 to present.
2. The monthly pesticide use reports (DPR monthly summary reports / Pesticide Use Reporting) filed for those applications, by TASI or by Caltrain, for the same period.
3. For each application: date, milepost range or location, product name and EPA registration number, amount used and unit, area treated, and application method or equipment (for example hyrail weed sprayer or backpack).
4. The FY27-FY28 weed spray plan or schedule that the access-locations table belongs to, and the corresponding plans for earlier years.
5. Any maps or milepost references that tie the access locations to treated areas.

## Files

- `../normalize_caltrain.py`: writes the two CSVs and `normalize_summary.json`.
- `caltrain-release-documents.csv`, `caltrain-weed-sprayer-off-road-access-locations.csv`, `normalize_summary.json`.
