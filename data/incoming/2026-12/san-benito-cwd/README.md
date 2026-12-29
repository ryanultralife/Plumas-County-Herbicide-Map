# San Benito County Water District records response (received 2026-12-07)

Prepared, **not loaded**. Database loads are paused, and a read-only check shows that the
permit use report lines in this response are already on the map as CDPR PUR 2024 rows.

The district sent nine files: two permit use report workbooks, one monthly non-production
summary workbook, one permit sites list (docx) and five scanned PDFs. The raw files stay
off-repo. The spreadsheets carry applicator names and business addresses, and the scans show
applicator, driver and PCA names and addresses. `build/normalize_san_benito_cwd.py`
reproduces the cleaned files here from the raw folder passed as an argument.

## Files here

| File | Rows | Content |
|---|---|---|
| `applications_san_benito_cwd_2024.csv` | 9 | Deduplicated permit use report lines, `public.applications` column order |
| `monthly_summary_san_benito_cwd.csv` | 50 | Monthly non-production-ag summary, permit 3518540, 2020-05 to 2023-07 |
| `permit_sites_san_benito_cwd.csv` | 5 | Permit sites with PLSS and section-centroid coordinates |
| `normalize_summary.json` | - | Counts, duplicate check, monthly totals, PDF text-layer check |

Dropped from every committed file: Applicator Name, Applicator License #,
Applicator License Type, Applicator Address, Entered By, Submitted By, and the
license/operator columns of the monthly summary. The permittee (the district) is kept.

## Permit use reports (2 workbooks, 9 lines each)

Both workbooks hold the same 9 product lines; every cell is equal. Permit 3518540,
San Benito County Water District, site 4AL "Stations & Paicines Ditch" (site name
"Rights-of-ways (countywide)"), M 13S 05E sec 09. Ground applications, commodity 40-0
Rights of way.

| Date | Document # | Product (EPA reg no) | Product quantity | Treated |
|---|---|---|---|---|
| 2024-03-11 | 14232851 | FORFEIT 280 (34704-1080-AA) | 7.5 gal | 20 ac |
| 2024-03-11 | 14232851 | REIGN (34704-50045-AA) | 1.88 gal | 20 ac |
| 2024-03-11 | 14232851 | GUNSMOKE (34704-50077-AA) | 2.5 gal | 20 ac |
| 2024-03-11 | 14232851 | RODEO AQUATIC HERBICIDE (524-343-AA) | 10 gal | 20 ac |
| 2024-03-12 | 14236909 | FORFEIT 280 (34704-1080-AA) | 2.63 gal | 7 ac |
| 2024-03-12 | 14236909 | REIGN (34704-50045-AA) | 0.88 gal | 7 ac |
| 2024-03-12 | 14236909 | GUNSMOKE (34704-50077-AA) | 0.88 gal | 7 ac |
| 2024-03-12 | 14236909 | RODEO AQUATIC HERBICIDE (524-343-AA) | 3.5 gal | 7 ac |
| 2024-05-08 | (none) | RODENT BAIT CHLOROPHACINONE TREATED GRAIN 0.01% (10965-50006-ZA) | 4 lb | 7 ac |

**Already on the map.** All 9 lines match CDPR PUR 2024 rows in `public.applications`
(source `pur`, owner `35243518540`) at the same section centroid (36.773, -121.43493),
with the same dates, products and treated acres. The prepared CSV reuses those CDPR
`app_id`s (`pur:2024:339698`-`pur:2024:339704`, `pur:2024:339732`, `pur:2024:1589238`), so an
insert with `ON CONFLICT (app_id) DO NOTHING` adds nothing. CDPR's rows already carry AI
pounds (97.0 lb across the 9 lines). **New rows to load: 0.**

**Pounds.** Left blank. The report gives product quantity (gallons, or pounds of bait), not
pounds of active ingredient, and this repo has no rule for converting product quantity to
AI pounds.

**Location and confidence.** PLSS section centroid of the permit site's section
(M 13S 05E sec 09), the same point CDPR used. Site 4AL is described as countywide
rights-of-way, so the point stands for the permit site's section, not a surveyed spot on the
ditch: approximate.

The committed CSVs were written with `lib.comtrs_centroid` and were not regenerated.
`build/normalize_san_benito_cwd.py` now calls `lib.plss_centroid` for San Benito (`35`).
This release is still not loaded.

## Monthly non-production summary (50 rows)

Report months 2020-05 to 2023-07 (2020: 10 rows, 2021: 14, 2022: 16, 2023: 10).
Commodity Rights of way (49) and Rights of way/park (1). No site, section or coordinates,
so it is **not** turned into point data.

| Product | Unit | Rows | Quantity | # Appl. |
|---|---|---|---|---|
| GARLON 4 | Gallon | 10 | 23.5 | 13 |
| GARLON 4 | Ounce | 1 | 6 | 1 |
| GLY STAR ORIGINAL | Gallon | 7 | 17.25 | 9 |
| GLY STAR ORIGINAL | Ounce | 1 | 3 | 1 |
| ROUNDUP POWERMAX HERBICIDE | Gallon | 4 | 9 | 4 |
| ROUNDUP PRO HERBICIDE | Gallon | 1 | 2 | 2 |
| DIMENSION 2EW | Gallon | 2 | 7.5 | 3 |
| NEW CENTURY OIL SPREADER | Gallon | 9 | 8 | 16 |
| NEW CENTURY OIL SPREADER | Quart | 3 | 5 | 2 |
| NEW CENTURY OIL SPREADER | Ounce | 1 | 2 | 1 |
| RODENT BAIT CHLOROPHACINONE TREATED GRAIN (0.01%) | Pounds | 9 | 79 | 34 |
| RAMIK OATS KILLS GROUND SQUIRRELS | Pounds | 1 | 10 | 4 |
| ROZOL RODENTICIDE 0.1% DRY CONCENTRATE | Pounds | 1 | 10 | 1 |

## Permit sites (sites.docx)

| Site | Name | Size | PLSS | Section centroid |
|---|---|---|---|---|
| 1PA | Paicines Reservoir | 5 ac | M14S06E11 | 36.68605, -121.2909 |
| 2HE | Hernandez Reservoir | 5 ac | M18S10E01 | 36.32373, -120.8441 |
| 3SJ | San Justo Reservoir | 5 ac | M13S05E09 | 36.773, -121.43493 |
| 4AL | Rights-of-ways (countywide) | 20 ac | M13S05E09 | 36.773, -121.43493 |
| 5MA | San Benito County Water District | 4 ac | M12S06E30 | 36.90344, -121.36162 |

## Scanned PDFs (5, image-only, no text layer)

Read visually; not parsed by the script and not prepared as rows.

| Scan | Document | Date | Treated | Notes |
|---|---|---|---|---|
| doc024033 | Completion notice / use report | 2025-06-07 | 5.25 ac | Contractor permit 3500015, site STR 1 29,12S,05E M; Cornerstone Plus, Total TNV, AMS, adjuvants |
| doc024032 p1 | Completion notice / use report | 2025-07-30 | 20 ac | Same site STR; same product mix |
| doc024032 p2 | Purchase order PO00014 | 2025-08-11 | 20 ac | "Paicines Canal Spraying", $2,664.20; not a use record |
| doc024031 | Completion notice / use report | 2025-11-11 | 55 ac | Location "County wide", comment "Paicines Canal"; Triclopyr 4E, Roundup PowerMAX, Drexel Diuron 4L, AMS, adjuvants |
| doc024027 | Completion notice / use report | 2026-03-20 | 8 ac | Commodity Landscape main; same product mix as 2025-06-07 |
| doc024034 | Product use recommendation | 2025-02-25 | 1 ac proposed | A recommendation, not an application |

The four completion notices are from 2025-2026, which CDPR has not published, so they are
the only potentially new application data in the response. They are held because:
- they are image-only scans, so any transcription is manual;
- quantities are gallons of product, so AI pounds would need a conversion decision;
- the site STR (M 12S 05E sec 29) differs from every permit site in sites.docx, and the
  location text says "County wide" on one notice, so placement is uncertain.

## Reproduce

    python build/normalize_san_benito_cwd.py <folder with the nine response files>

## Pound rule
Live totals are being restated. This release was loaded under the earlier largest-ingredient (or main-ingredient) pound rule. The committed rows and summaries were not regenerated. A later rerun of the loader uses the all-ingredient sum; the named ingredient stays the heaviest one.
