# San Luis Obispo County — Active Permit, Site and Commodity reports

Released 2026-12-04 by San Luis Obispo County Agriculture/Weights & Measures
as quarterly CalAgPermits "Permits, Sites and Commodities" exports (zip of
six workbooks, each with a `PermitSiteCommSearchResults` sheet).

| File | Source workbook | Site rows |
|---|---|---|
| `2021-q4-permit-site-commodity.csv` | 2021 Q4 | 6,337 |
| `2022-q4-permit-site-commodity.csv` | 2022 Q4 | 6,255 |
| `2023-q4-permit-site-commodity.csv` | 2023 Q4 | 6,393 |
| `2024-q4-permit-site-commodity.csv` | 2024 Q4 | 8,261 |
| `2025-q4-permit-site-commodity.csv` | 2025 Q4 | 8,463 |
| `2026-q3-permit-site-commodity.csv` | 2026 Q3 | 8,397 |

The office said the Q4 report of each year is the most complete. 2026 Q4
was not yet available. 2020 is unavailable under the county's 5-year
retention policy; older pesticide-use data is on DPR's CalPIP portal.

These are permitted sites and listed commodities, not pesticide-use
application records. They include site identifiers, MTRS (meridian,
township, range, section), site and planted acres, and commodity codes.
They do not include chemical or product names, pounds, or application
dates, and they are not loaded onto the map as applications.

Personal contact columns were removed before commit: Agent Name, Mailing
Address, City, State, Zip, Phone, Location Narrative (site street
addresses), Issuing Officer, and Site Name. Operator (permittee) names are
kept.

`Site Name` was dropped because some of its values are street addresses.
This matches the Yuba archive. Site identifiers are still in `Site-ID`,
and locations in M, T, R and S.

The one-row-per-permit operator roster used by
`build/enrich_operator_names.py` is
`data/incoming/2026-12/san-luis-obispo-2021-2026.csv` (1,664 permits after
dropping one test/placeholder record; 1,585 with the San Luis Obispo
home-county prefix 40). Reproduce both the cleaned CSVs and the roster
with `python data/incoming/2026-12/normalize_slo.py` from the raw
workbooks (git-ignored under this directory).
