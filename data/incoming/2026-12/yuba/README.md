# Yuba County: Permit, Site and Commodity export, 2020-2026

Released 2026-12-07 by the Yuba County Agricultural Commissioner as the final
response to public records request #26-894 (NextRequest portal). One workbook
with a `PermitSiteCommSearchResults` sheet (25,686 rows, permit years
2020-2026) and a `Search Criteria` sheet.

| File | Site rows |
|---|---|
| `yuba-2020-2026-permit-site-commodity.csv` | 25,686 |

| Permit year | Rows | Permits | Permit + site | Rows with MTRS |
|---|---|---|---|---|
| 2020 | 3,689 | 303 | 1,873 | 3,689 |
| 2021 | 3,312 | 300 | 1,909 | 3,312 |
| 2022 | 3,788 | 292 | 1,950 | 3,786 |
| 2023 | 3,050 | 281 | 1,933 | 3,050 |
| 2024 | 3,789 | 293 | 2,028 | 3,789 |
| 2025 | 3,768 | 294 | 2,118 | 3,767 |
| 2026 | 4,290 | 291 | 2,118 | 4,290 |

Across all years: 421 permits and 2,848 permit + site pairs. 25,683 rows have a
full MTRS (meridian, township, range, section), covering 418 distinct sections;
3 rows have no MTRS. There are no exact duplicate rows. The export lists every
permit version, not only the latest: 307 of the 2,054 permit + year
combinations have more than one version, and the latest version of each
permit + year accounts for 16,655 rows. All versions are kept, as in the SLO
archive.

These are permitted sites and listed commodities, not pesticide-use
application records. They include site identifiers, MTRS, site and planted
acres, and commodity codes. The most common commodities are rice, walnut,
rights-of-way, peach, forest/timberland and prune. They do not include chemical
or product names, pounds, or application dates (`From Date` and `To Date` are
empty), and they are not loaded onto the map as applications. Nothing from this
release has been loaded; loads are paused until the database IO budget
recovers.

Personal contact columns and the `Search Criteria` sheet (which names the
county staff user who ran the export) were removed before commit: Agent Name,
Mailing Address, City, State, Zip, Physical Add. 1, Physical Add. 2, Phys.
City, Phys. State, Phys. Zip, Phone, Alternate Phone, Cell, Fax, Email,
Location Narrative, Issuing Officer, and Site Name. Operator (permittee)
names are kept, as in the SLO archive.

`Site Name` was dropped because some of its values are street addresses. In
this export it often repeats the site's Location Narrative text (mostly cross
streets and map references), and about 30 distinct Site Name values include a
street address. This is stricter than the SLO archive, which kept `Site Name`.
Site identifiers are still in `Site-ID`, and locations in M, T, R and S.

The one-row-per-permit operator roster in the format
`build/enrich_operator_names.py` reads is
`data/incoming/2026-12/yuba-2020-2026.csv` (421 permits; 368 with the Yuba
home-county prefix 58, the rest issued by Sutter, Butte and other counties).
Reproduce both files with `python build/normalize_yuba.py <raw workbook>`
(the raw workbook is git-ignored and kept out of the repo).
