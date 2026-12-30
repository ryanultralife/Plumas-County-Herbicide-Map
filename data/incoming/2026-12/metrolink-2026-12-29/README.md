# Metrolink right-of-way spray reports, 2022-2026

Southern California Regional Rail Authority (Metrolink) public records release of 2026-12-29,
tracker id `metrolink-row-herbicide`. The release has 70 files: weed sprayer trackers, daily and
seasonal pre- and post-emergent spray logs, one 2026 product use record, 14 product labels and safety
data sheets, contract MS289-22 and one invoice. Metrolink is still reviewing task orders for herbicide
application, so this release is partial.

**No rows were added to `public.applications`.** Everything here is in staging.

## What is staged

| Table | Rows | Content |
|---|---|---|
| `staging.pending_applications` | 92 | March 2026 pre-emergent product lines, source `cpra-metrolink`, 6,182.53 lb active ingredient |
| `staging.spray_log_detail` | 517 | Spray log entries, 2022-2026, in gallons of spray mix (551,815 gal) |
| `staging.planned_use` | 1 | Vegetation control scope of contract MS289-22 |
| `staging.contract_costs` | 4 | Lines of Quality Sprayers invoice 15083, $17,400 |
| `staging.contractor_use` | 92 | Private contractor records for the 92 product lines (not committed) |

## 2026 pre-emergent product record

`2026 pre.xlsx` is a Quality Sprayers, Inc. pesticide use record: 23 segments from 2026-03-09 to
2026-03-30, each with Roundup Pro Concentrate, Esplanade 200 SC, Oust XP and LI 700. Every amount is a
spreadsheet formula, gallons of spray mix times a fixed rate: 1.2 oz Roundup, 0.1 oz Esplanade,
0.09 oz Oust and 0.4 oz LI 700 per gallon. At the tracker's 40 gallons per acre that is 48, 4, 3.6 and
16 oz per acre.

| Product | Rows | Product oz | lb AI |
|---|---|---|---|
| Roundup Pro Concentrate (524-529) | 23 | 141,360 | 5,534.82 |
| Esplanade 200 SC (101563-144) | 23 | 11,580 | 150.74 |
| Oust XP (101563-168) | 23 | 10,602 | 496.97 |
| LI 700 (34704-50035, adjuvant) | 23 | 45,600 | none |

- Pounds use 2025 CDPR rates in `dpr-ai-rates.csv` through `scraper/pur_pounds.py`. Oust XP is a dry
  product, so its ounces are weight ounces (the 2025 per-pound rate divided by 16). The record writes
  the Oust registration as 1015663-168; the supplied label shows 101563-168.
- Two formulas are broken and their amounts are withheld: row 49 (Esplanade, Olive, 2026-03-19,
  `=2000/0.1` = 20,000 oz) and row 63 (LI 700, Orange, 2026-03-21, `=0.8*0.4` = 0.32 oz).
- The product record is based on 117,800 gallons of mix and the tracker logs 116,200. The difference
  is the Ventura segment MP 451-426.39 on 2026-03-10: 8,000 gallons in the record against 6,400 in the
  tracker, which has a gap between MP 435.32 and 430.83. The recorded amounts are kept and flagged.
- The Valley segment of 2026-03-26 includes two loads the tracker lists under River. Both are in
  Los Angeles County.

These rows are held in `staging.pending_applications` for loading after the statewide repair. The set
is large (about 6,200 lb), the amounts are formula-derived, and two segments cross a county line.
Those eight rows have a blank county and the hold reason
`awaiting_statewide_repair_and_county_split`; the candidate counties are in `details`. Acres are kept
in `details` only, so the four products of one segment do not repeat the same acreage.

When 2026 CDPR PUR arrives, check these rows against the contractor's countywide rows and replace them
where PUR covers the same use.

## Spray logs

| Campaign | Dates | Entries | Mix gallons | Acres |
|---|---|---|---|---|
| 2022 post-emergent | 2022-10-17 to 2022-12-02 | 22 | 32,800 | 820 |
| 2023 pre-emergent | 2023-03-27 to 2023-04-29 | 70 | 100,600 | 2,515 |
| 2023 post-emergent | 2023-10-02 to 2023-10-20 | 40 | 52,800 | 1,320 |
| 2024 pre-emergent | 2024-03-19 to 2024-04-26 | 60 | 86,400 | 2,160 |
| 2025 pre-emergent | 2025-03-18 to 2025-05-02 | 86 | 104,200 | 2,605 |
| Fall 2025 tracker | 2025-09-29 to 2025-10-07 | 23 | 27,600 | 690 |
| 2026 pre-emergent | 2026-03-09 to 2026-03-30 | 96 | 116,200 | 2,935 |
| 2026 off-track (WD214) | 2026-04-06 to 2026-04-17 | 102 | 5,115 | 60.27 |
| 2026 post-emergent | 2026-10-13 to 2026-10-20 | 18 | 26,100 | 652.5 |

Apart from the 2026 pre-emergent record, no log gives a usable product quantity, so no product amounts
are estimated from gallons. The 2022 and 2023 post-emergent forms list a tank recipe in their headers
(Rodeo 1.25%, Esplanade 0.1%, Portfolio 0.2%, Cross Hair 0.08%, Denali 0.25%, Hi-Light Blue 0.06%), but
the only values under "Total QTY Utilized (gal.)" are 18 entries in the Esplanade column of 49, 59, 60
or 79, once per shift. They are far above what the recipe allows and several equal the temperature, so
they are not used.

Corrections and flags are in the `note` column: one date written 3/26/206, two 2024 entries dated
2021, one undated continuation load in 2025, and three entries that do not follow 40 gallons per acre.
One undated off-track line with no quantity is left out. Empty template sheets are ignored.

## Overlap

- The two master trackers do not repeat any yearly report. `Copy of Metrolink Weed Sprayer Tracker
  MASTER.XLSX` covers fall 2025 only. `Metrolink ON TRACK weed Spraying pre 2026 MASTER.XLSX` is the
  load-level log behind `2026 pre.xlsx`; each of its 96 entries is linked to the pending rows of its
  segment and is not counted again.
- `2023 Pre Snapshot.xlsx` summarizes the 2023 daily logs (2,475 acres against 2,515 in the logs; the
  40-acre difference is on 2023-04-16). Only the daily logs are used.
- Invoice 15083 bills 60 units of off-track spraying, close to the 60.27 acres in the off-track
  tracker. It is kept as cost reference only.
- `qsi-cdpr-pur-monthly-summary.csv` summarizes Quality Sprayers' 2022-2025 CDPR PUR rows in the
  Metrolink counties (315 rows, all already in `public.applications`). They do not show use on the
  scale of these campaigns, and no other operator's rows could be tied to them. Because the 2022-2025
  logs carry no product quantities, nothing is added for those years.
- The existing 2026 rows in these counties belong to Caltrans District 12, Moreno Valley Parks,
  Mariposa Landscapes, Riverside County flood control and USFS FACTS. None overlaps.

## Counties

Counties are inferred from the subdivision and mileposts. On the Ventura Subdivision the boundary is
taken at MP 445.2, where a 2023 log changes from "Ventura Co" to "LA Co". On the San Gabriel
Subdivision it is taken near MP 37 between Claremont and Montclair. Segments that cross a boundary are
marked with both counties. No coordinates are derived from mileposts.

## Reference material

- Contract MS289-22 with Herzog Contracting Corp. (awarded 2021-02-26, base term to 2026-06-30, option
  to 2029-06-30) names Quality Sprayers, Inc. as the vegetation control subcontractor. Its vegetation
  control terms are stored as contract scope in `staging.planned_use`.
- `metrolink-product-sheets.csv` lists the seven products with labels and safety data sheets. A sheet
  on file does not show that a product was applied.
- `metrolink-release-documents.csv` lists every file with its SHA-256.

## Confidence

- 2026 product amounts: medium. They come from the contractor's own formulas rather than measured
  quantities.
- Spray log gallons and acres: high. Native spreadsheets.
- County assignment: medium near the two county boundaries, high elsewhere.

## Privacy

Crew and supervisor names, the applicator number, contacts, addresses, free-text notes and raw files
are not committed. The contractor's license number is only in `staging.contractor_use`.

## Load

```
python3 normalize_metrolink.py
python3 load_records.py > load.sql
```

`load_records.py` replaces only this batch's staging rows.
