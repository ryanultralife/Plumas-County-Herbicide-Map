# City of Ukiah PRA #26-261: contracts, invoices, policies and contractor lines

Loaded 2026-12-29. Tracker id: `city-of-ukiah-pca`. Raw releases stay outside git.

The 35 PDFs the City emailed on 2026-12-29 are byte-for-byte the release loaded in #367
(`../city-of-ukiah/`). This folder adds the records that load only catalogued. No application row was added or
changed, no aggregate was refreshed and `CELLS_KEY` is unchanged. Nothing here feeds application totals.

## Files

| File | Rows | Contents |
|---|---:|---|
| `ukiah-wwtp-mspur-2025-2026.csv` | 7 | Every wastewater treatment plant monthly report line |
| `pur-line-matches.csv` | 5 | Monthly lines matched to CDPR PUR |
| `earlier-load-matches.csv` | 2 | Monthly lines matched to the earlier `cpra-ukiah` load |
| `dpr-ai-rates.csv` | 6 | Pounds of all active ingredients per product unit |
| `hunters-invoice-product-lines.csv` | 9 | Product lines read from Hunters Services invoices |
| `normalize_ukiah_lines.py` | | Builds `hunters-invoice-line-pounds.csv` and `normalize_summary.json` |
| `hunters-invoice-line-pounds.csv` | 9 | Active-ingredient pounds for those lines, reference only |
| `hunters-mendocino-contractor-pur-summary.csv` | 6 | Hunters Services contractor PUR rows in Mendocino County |
| `service-slip-inventory.csv` | 6 | Pages in the six invoice packets with service slips |
| `ukiah-contract-scope.csv` | 21 | Contract service locations and tree spraying, planned use |
| `contract-costs.csv` | 48 | Reference cost figures |
| `ipm-policies.csv` | 3 | Policy summaries |
| `load_records.py` | | Writes the SQL that loads the staging rows |

## Monthly reports

The three reports for City of Ukiah WWTP, permit 2300528, have 7 lines. The 5 lines from March and April 2025
match CDPR PUR one to one on permit, month, registration and quantity. The 2 January 2026 lines from draft report
WEB264264808 are the `cpra-ukiah` rows loaded in #367. CDPR PUR has no other 2020-2025 rows for this permit or for
City of Ukiah permit 230533A, and no other 2026 Mendocino source is loaded.

The rates #367 used agree with the all-ingredient 2025 CDPR rates. Both products have one active ingredient.

## Hunters Services invoices

The 27 invoice files are 23 distinct invoices from February 2020 to May 2026. `IV 357107.pdf` is an exact copy,
and `IV 364423.pdf`, `IV 370328.pdf` and `IV 388109.pdf` have the same pages as the matching `Invoice` files.
`Invoice 32867 7-13-23.pdf` is invoice 328767, a one-time service at Grace Hudson Museum and Sun House.

Nine product lines were read from the invoice pages and the two February 2024 slips:

- Five lines for Up-Cyde Pro 2.0 EC, Alpine WSG and Bifen I/T fall within Hunters Services' own countywide
  structural pest control PUR rows for the same month and product. The August 2024 Alpine WSG line equals that
  month's whole PUR row. Together they are 0.096 lb of active ingredient, already counted in those PUR rows.
- The July 2023 line is printed as Essentria IC Pro with registration 96048-1. CDPR lists 96048-1-AA as
  Sanitized Pro, and Hunters Services reported 2 oz under that registration for July 2023. The line is linked
  on registration and quantity, with pounds left blank.
- Three Essentria lines have no registration number and no PUR row. Their reported quantities are kept and
  pounds are blank.

Hunters Services has 157 Mendocino County structural pest control PUR rows in 2020-2025, all in
`public.applications`. They have no customer or location. The summary uses all-ingredient pounds from the CDPR
archives. 15 multi-ingredient rows carry a lower amount in `public.applications` and were left unchanged.

The contractor name, its structural pest control registration and these nine lines are in
`staging.contractor_use`, defined in `../ca2-agency-mspur-2026/contractor_use.sql`. The registration number is
the one recorded for Hunters Services in earlier county releases. Individual technician licenses are not stored.

## Service slips

| Invoice | Date | Pages | Service slips | Other pages |
|---|---|---:|---:|---|
| 364423 | 2024-11-15 | 35 | 17 | 17 slip backs |
| 370328 | 2025-03-11 | 20 | 19 | |
| 374654 | 2025-06-10 | 21 | 20 | |
| 382214 | 2025-09-09 | 44 | 21 | 21 slip backs, 1 pricing exhibit |
| 388109 | 2025-11-11 | 20 | 18 | 1 email |
| 393570 | 2026-02-10 | 20 | 19 | |

The 114 slips are not transcribed. Each has a printed facility and a printed product list, with the product and
amount marked by hand. The slips sampled record 2 oz of an Essentria product.

Recommendation: transcribe the 19 slips from February 2026 first, since 2026 PUR is not yet available. Then
decide whether the 95 earlier slips are worth reading. Registered products on those should already be inside
the contractor's monthly PUR rows, so they would add location detail rather than new totals.

## Contracts and costs

- Agreement 2324-110, effective 2023-10-11, covers quarterly pest control at 17 facilities for $1,620.00 a
  quarter, with a $40,000 maximum. Amendment 1 of 2025-04-28 adds Hastings for $1,710.00. An undated exhibit in
  invoice 382214 adds New Corp Yard and Sun House for $1,940.00.
- Agreement 1920-234, accepted 2020-03-11, is for spraying 60 trees for aphids for $3,000.00. No location or
  product is given.
- The 20 locations and the tree spraying are contract scope, planned use, stored without street numbers.
- The 48 cost figures are the two agreement amounts, 20 quarterly fees, 3 additional service rates and 23
  invoice totals. They are also in `data/reference/contract_costs.json`.

## Policies

The 2003 IPM policy attached to agreement 2324-110, the pesticide item in Resolution 2022-44 and the pesticide
sections of the 2023 Tree Management Guidelines are in `staging.ipm_policies` and
`data/reference/ipm_alternatives.md`.

## Privacy

No private individuals, staff or applicator names, contacts, home addresses, free text, raw files or license
numbers are included.
