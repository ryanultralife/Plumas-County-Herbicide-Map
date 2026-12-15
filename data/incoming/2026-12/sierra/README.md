# Sierra County: operator-ID and restricted-material permit sites and commodities

One CalAgPermits workbook from the Plumas-Sierra Counties Department of Agriculture, received 2026-12-14: `PermitSearchResults-Redacted` (operator-ID and restricted-material permit sites and commodities in one workbook, told apart by the Permit Type column). The response letter and a one-page notice of intent (PDFs) came with it; they are reference only and are not read or committed. Source checksums (sha256) as received:

| Source | sha256 |
|---|---|
| PermitSearchResults-Redacted.xlsx | `2a652026f49808013013d640ea2648b6320f88014b9a773ff04ac8c8d17496c2` |
| Response letter (PDF) | `abb409ba2162d9e5c4339b2b9f5b103f4e3e8de55576f99c6b463a375d672d07` |
| Notice of intent (PDF) | `737962983b339ffecd60b465de09ff5ba9158e2612865429b18a12ca6f60d425` |

County context: the request covered 2020 to present, but the export holds permit years 2023-2026 only. The county says it could not locate records that link non-production monthly summary reports (rights-of-way, roadsides, landscape, structural, public agency) to a location.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By permit year |
|---|---|---|---|---|
| `sierra-permit-sites.csv` | 803 | 803 | 16 | 2023: 206, 2024: 229, 2025: 171, 2026: 197 |

Rows in = rows out: nothing is filtered, and no row duplicates another in the kept columns.

- **Permit sites.** 598 rows are restricted-material permits (7 permits) and 205 are operator-ID permits (14 permits); 5 permits appear under both types, so there are 16 distinct permit numbers. Effective dates run 2023-01-01 to 2026-08-31 and expiration dates up to 2026-12-31. One timber permit issued by another county (prefix 29) holds 460 of the 803 rows (57%), so row counts are not a measure of local activity. 31 rows are permit supplements (status Revised) and 5 rows are a 2026 violation version (version -1) on the county's own permit; all are kept as delivered. 46 rows list an inactive commodity.
- **Location.** All 803 rows carry a complete PLSS location (meridian, township, range, section; 157 distinct sections; sections numbered 1-36). No coordinates are added.

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/sierra-2023-2026.csv`, 16 permits (13 operator-ID, 3 restricted-material by the type on the latest permit year). By leading two digits of the permit number: 46: 15, 29: 1.

## What the file is

`sierra-permit-sites.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists. **Confidence: section-level permit locations.**

## Join caveats

- **Nonstandard permit numbers (kept as delivered).** 1 of 16 roster permits, `46-0281` (1 row, 2026), is hyphenated and will not match the last 7 characters of a use record's owner id unless a loader removes the hyphen; it is kept as written. One 7-digit permit (prefix 29) was issued by another county and is an operator working local ground; it is kept and tagged with this county.
- **Name variants.** 2 permits list more than one operator name: the prefix-29 timber permit (two forms of the same company name, one per permit type) and one ranch permit (a trade-name change in 2023). The roster keeps the name on the latest permit year, as the shared helper does for the other counties.

## Privacy

The file name says "Redacted", but only the Email column was partly blanked by the county (26 of 803 rows blank): Agent Name (802 rows filled), mailing and physical addresses, Phone, Alternate Phone, Cell and Fax are still filled in. All of these columns are dropped, together with Issuing Officer (staff usernames). Location Narrative and Site Name are free-text site descriptions; each matched a street-address pattern on 9 rows, so both are dropped entirely, as in the Calaveras, Tuolumne and Humboldt files. The trailing unnamed empty column is not written. The `Search Criteria` sheet names the county export user and is never read or committed.
Cells in kept columns that matched an email, phone or street-address pattern: none.
Permittee names withheld: 0. None is named after a street address, and none matches the county export user named on the `Search Criteria` sheet or the staff usernames in Issuing Officer. Operator (permittee) names are kept, as in the SLO, Yuba, Humboldt, Tuolumne and Calaveras archives; several are individual growers.

## Reproduce

`python data/incoming/2026-12/normalize_sierra.py <raw folder> [--dpr <CDPR PUR extract csv>]` (raw workbook is git-ignored and stays off-repo). Uses the shared helper unchanged.

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
