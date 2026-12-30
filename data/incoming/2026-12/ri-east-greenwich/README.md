# Town of East Greenwich, Rhode Island: first partial set

Tracker id `ri-east-greenwich-town-herbicide`. Released by the Town of East Greenwich under the Rhode Island Access to Public Records Act and retrieved 2026-12-30.
Prepared for the December 30 daily batch. **This is the first, partial set. The town said more files will follow.**

## What was released

| File | What it is |
|---|---|
| `052825 Approved Invoice-SeaScape.pdf` | SeaScape invoice 1110695 for Lawn Application 1 - Early Spring, dated 2025-04-17, $6,526.40 |
| `Seascape.pdf` | Two SeaScape statements, dated 8/20/2026 and 9/4/2026, listing Lawn Application 2 - Late Spring (2026-06-19, $7,210.00), Lawn Application 3 - Early Summer (2026-07-31, $5,916.00) and a payment |
| `Approved seascape.pdf` | SeaScape invoice 1286707 for Lawn Application 5 - Fall, dated 11/11/2026, $5,916.00. The reverse side, "Products applied today", is blank |
| `2020 Bid/` | 2020 "Fertilization and Weed Control" bid: advertisement, award letter, bid tabulation, specifications, vendor list and the SeaScape bid |
| `EG_Parcels_Rev.gdb.zip` | Town parcel geodatabase (parcels, rights-of-way, zoning lines and sewer inspection tasks). It has no pesticide or application data and may contain property information, so it is not used or committed |

## Confirmed applications

**None.** No released document names a product, an amount of product or a treated field for a completed application.
The invoices bill numbered lawn applications. The 2020 bid specification describes that program as fertilizer with a
pre-emergent crabgrass control and spot-applied liquid weed control, and the award letter says products are not applied
unless needed. The invoices alone therefore do not confirm that a herbicide was applied, and no application rows are made.

## Contract costs

`contract-costs.csv` has the four invoiced lawn applications, as invoice totals:

| Invoice | Date | Item | Amount |
|---|---|---|---|
| 1110695 | 2025-04-17 | Lawn Application 1 - Early Spring | $6,526.40 |
| 1233646 | 2026-06-19 | Lawn Application 2 - Late Spring | $7,210.00 |
| 1248523 | 2026-07-31 | Lawn Application 3 - Early Summer | $5,916.00 |
| 1286707 | 2026-11-11 | Lawn Application 5 - Fall | $5,916.00 |

They are added to `data/reference/contract_costs.json` by `build_contract_costs.py`. The payment on the 9/4/2026 statement is not a cost figure and is not included.
The 2020 bid tabulation gives bid prices by field and application. Those are bid prices, not completed work, and are not added.

No database writes. No ingest log entry, because no applications are loaded from this set. The Rhode Island page and map are unchanged.
