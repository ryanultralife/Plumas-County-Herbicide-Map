# Public works and utility spray records delivered 2026-12-14: triage

Nothing here is loaded (database loads are paused until the IO budget recovers). Structured workbooks are normalized in this folder; scans and handwritten items were sampled only, not transcribed. Raw deliveries stay off-repo. Page counts and effort estimates are from sampling a few pages of each file.

## Normalized (this PR)

| Source | Folder | Rows | Mappable | Confidence |
|---|---|---|---|---|
| San Diego County AWM monthly summary workbook, 2021-03 to 2026-10 | `san-diego-pw/` | 364 | no (county-level) | reported use, high; pounds not derivable (units "Ounce" only) |
| Placer County DPW monthly summary workbook, 2020-2026 | `placer-pw/` | 61 | no (county-level) | reported use, high; 27 lines already in the Placer agricultural file |
| Nevada County Public Works weekly work log, 2025-05 to 2026-12 | `nevada-pw/` | 124 days, 707 road rows | road names only, no coordinates | dates and brands high; road matching medium; no quantities |
| Mariposa County January 2026 non-ag monthly report | `mariposa-pw/` | 16 | no | medium (customer not stated) |

## Not transcribed (sampled)

| Source | Pages | Contains | Mappable | Effort and confidence if transcribed |
|---|---|---|---|---|
| Nevada County monthly reports PDF | 64 | scanned: about 16 handwritten state monthly summary forms (product, registration number, units, applications, "roadside" with miles) and about 35 handwritten "Daily Herbicide Report" sheets (date, road names and section numbers, gallons, shoulder miles; products Roundup Custom, Liberate, Capstone); some sheets show a county year in the 2020s | roads by name; shoulder miles per day | about 3-4 hours; low to medium (handwriting) |
| Nevada County 2025 and 2026 PDFs | 12 + 11 | scanned printed structural-pest monthly reports (one per month) from a pest-control business, commodity 30 landscape; about 6-10 product lines per month with registration numbers, quantities, applications | no site | about 1 hour with visual checking; high when checked |
| Nevada County blanket purchase order | 20 | county roadside vegetation program bid package: terms, pricing items, and road-segment tables (road, from, to, postmile, length) for Area 1; a contractor proposal cover; a no-spray exhibit page | road + postmile segments | segment tables about 1-2 hours; medium |
| Nevada County QAL.docx | 1 image | an individual's applicator license card (personal data) | none | not transcribed, not committed |
| Placer County daily chemical reports | 162 across 18 PDFs (2020-2022, 2025, Spring 2026) | handwritten daily forms: date, chemicals (Roundup Custom, Milestone, Grounded, Esplanade, Smoke, Dyne-Amic), amount (oz) and rate, miles, roads treated, weather; 1-2 forms per page, applicator first names on the forms (box-only if ever transcribed) | roads by name; no points | about 200-300 forms; 6-8 hours; medium for dates and amounts, low to medium for road names |
| Placer County spraying maps | 19 | raster road maps by area (Lincoln, Auburn, Colfax and others) with "Spray" roads marked against non-county roads | road names only; marking needs vision review | about 2-3 hours to list sprayed road names; medium |
| Placer County spraying contracts | 6 files, 1-38 pages each | purchasing contracts and bids for herbicides, fertilizer and seed (e.g. 2021-22 $53,000; 2023-24 $100,000; 2025-26 $90,000; 2026-27 $100,000); product lists with price per container | no | purchases, not use; not a load candidate |
| Placer County "No Spray Agreements by Address" | 31 | residents' names, addresses and contact details | not for the repo | never transcribed, never committed |
| San Diego "No Spray List" | 12 | resident names/addresses by division (redacted version still shows addresses) | not for the repo | not transcribed, not committed |
| San Diego route priority list (Division II, north county) | 16 | typed list of roads with from/to cross streets by priority tier (high, dead-end fire breaks, medium, low); pre-emergence and contact columns blank | roads by name | about 1 hour to key; high; a program list, not use |
| San Diego county pesticide use reduction policy F-45 | 2 | policy text | no | no data |
| SFPUC operator ID permits (Tuolumne County, 2024 and 2025) | 5 + 6 | operator ID, non-restricted use only; two sites (landscaped area 16.6 acres, rights of way under power lines 10 acres) at one PLSS section; no products or quantities | section | already in the Tuolumne roster and permit sites (2020-2026), nothing new |

## Letters only, no data

Madera Irrigation District (extension), Fresno Irrigation District (first volume due 2026-12-21), Fresno Metropolitan Flood Control District (production from 2026-12-23, asks to narrow the request), Arvin-Edison Water Storage District (production by 2027-01-21), Modesto Irrigation District (by 2027-01-14, rolling) and North County Transit District (says responsive records exist and gives a download link that expires 30 days after the letter).
