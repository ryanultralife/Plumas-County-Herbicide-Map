# Yolo County Department of Agriculture: permits, sites and commodities (request item 1) and notices of intent (request item 3), 2020-2026

Items 1 and 3 of tracker row `yolo-ag-sites`. The office first sent both on 2026-12-14, but they did not
arrive; it resent them by email on 2026-12-21. Items 2 (permit conditions) and 4 (non-ag monthly summaries)
are described in the other README files in this folder.

Source checksums (sha256) as received:

| File | Bytes | Sheets | sha256 |
|---|---|---|---|
| Request_Item_1.xlsx | 34,703,329 | Search Criteria: 8 rows; PermitSiteCommSearchResults: 165,736 rows | 3bc7f5f5423d74410059cab8cfdb131af267a2578517472b58cadee40d088a9b |
| Request_Item_3.xlsx | 5,834,662 | Search Criteria: 11 rows; NoticeOfIntent: 28,942 rows | ecd1fd42b9ef73f3c39f0ab4c418e971a57fd6d84fff4f79cca58b91a2f8823e |

The raw workbooks are git-ignored and held off-repo. Their `Search Criteria` sheets (which name the county
user who ran the export) are never read into any output. The item 1 Search Criteria sheet gives
"Total Rows: 166726"; the data sheet holds 165,736 rows. The item 3 sheet gives "Total Rows: 29067"; the
data sheet holds 28,942 rows. Neither difference is explained in the release.

Script: `../normalize_yolo_ag_items_1_3.py RAW_DIR` (shared helper `../calagpermits_common.py`, unchanged).

| File | Rows | What |
|---|---|---|
| `yolo-permit-site-commodity-2020-2026.csv` | 165,736 | item 1: one row per permit version, site and commodity, with the site's PLSS meridian, township, range and section |
| `yolo-notices-of-intent-2020-2026.csv` | 28,942 | item 3: one row per product line on a notice of intent, with site, PLSS section, proposed date, product and planned quantity |
| `../yolo-permit-sites-noi-roster-2020-2026.csv` | 635 permits | operator roster, one row per permit number (operator-name loader format) |
| `normalize_summary_items_1_3.json` | | counts, dropped columns, withheld counts, NOI/site cross-check, roster counts |

## Item 1: permits, sites and commodities

The CalAgPermits "Permits, Sites, and Commodities" export. 954 permit numbers (RMP 155,282 rows, Op-Id
10,454 rows), 9,754 permit/site pairs, permit years 2020-2026 (2020 23,492; 2021 21,719; 2022 21,745;
2023 23,339; 2024 24,582; 2025 25,755; 2026 25,104). Every row carries a PLSS section (M; townships 05N-12N).
It lists **permitted sites, not applications**: there is no product, date of use or quantity used.
**Classification: permit_site_roster. Confidence: high for permit, site, commodity and section as delivered.**

Dropped columns: Agent Name, mailing address, city, state, zip, physical address lines, physical
city/state/zip, phone, alternate phone, cell, fax, email, and the free-text Location Narrative and Site Name
(some are street addresses). The trailing unnamed empty column is not written.

## Item 3: notices of intent

The CalAgPermits notice-of-intent export, 2020-01-01 to 2026-12-14. 257 permit numbers, 17,380 document
numbers. By application year: 2020 2,561; 2021 1,848; 2022 3,513; 2023 5,552; 2024 4,945; 2025 5,162;
2026 5,361. Every row carries a PLSS section. The office noted that item 3 "includes the full NOI", so
column T (`Restricted`) is kept: None 14,018; Cal 5,244; Both 9,386; Fed 294. Method: Ground 16,872;
Fumigation 8,700; Aircraft 2,505; Other 862; blank 3.
Notices of intent are **planned** applications, not use records; quantities are the planned amounts.
**Classification: planned_noi. Confidence: high for the lines as delivered.**
6,307 permit numbers are written in lower case in the source (for example `570831a`); they are kept as
delivered.

Dropped columns: Block ID (5 non-empty free-text cells), Site Location and Site Name (free text, some street
addresses), Environmental Changes (free text), Applicator Name, Applicator License #, Applicator License
Type, Applicator Address, Submitted By and Entered By (applicator, filer and staff names, usernames and
emails).

Cross-check: 28,922 of the 28,942 NOI rows match a permit/site pair in item 1, and all 28,922 carry the same
township, range and section as that site in item 1. The other 20 rows have a permit/site pair not in item 1.

## Privacy

- Operator names: 320 permits whose operator is an individual are written as `Private individual (withheld)`
  (item 1: 25,051 rows; item 3: 4,711 rows). This includes the individual permits already identified for
  item 2 and further personal-name permits in these two files. 2 family-trust permits are written as
  `Private landowner (withheld)` (517 and 63 rows).
- 6 permits carry a personal name in some rows and a business or agency name in others; their personal-name
  rows are written as `Private individual (withheld)` (item 1: 246 rows; item 3: 62 rows) and the business or
  agency name is kept.
- One business name that is a street address is blanked (1 row). One business name carried a former
  operator's personal name in parentheses; that parenthetical is removed (6 rows). One permit is written as a
  personal name followed by "/" and the farm name; only the farm name is kept (item 1: 5 rows, and 25 rows of
  another permit; item 3: 8 rows).
- One Target Pest cell in item 3 holds a filer's personal name instead of a pest; that cell is blanked.
- The roster leaves out withheld permits and the placeholder account `000000A`.
- Raw delivery files are never committed.

## Load

- `public.applications`: **not loaded**. Item 1 lists permitted sites, not use, and item 3 lists planned
  applications. Neither is a pesticide use record, and CDPR PUR already reports Yolo use on the map.
- Operator names: **loaded 2026-12-21** into `public.operator_names` with the matching rules of
  `build/enrich_operator_names_scoped.py` (run through the database console): `upper(right(owner,7))` =
  7-character permit within Yolo's own rows, and six-character permits matched to 10-character owner IDs.
  The roster has 635 business and agency permits (8 six-character); 168 of them are not in the earlier Yolo
  rosters. 2,358 Yolo owner IDs matched; **94 operator IDs that had no name were named** (59 permits, 4 of
  the 94 on 10-character owner IDs). Existing names were left unchanged, including spelling variants and
  permits whose name differs between sources. Mapped Yolo applications with a named operator went from
  258,491 to 262,537 of 269,353 (96.0% to 97.5%). `operator_names` went from 91,268 to 91,362 rows.
- No `map_agg` rebuild or `CELLS_KEY` bump follows: operator-name changes do not change map cells.
