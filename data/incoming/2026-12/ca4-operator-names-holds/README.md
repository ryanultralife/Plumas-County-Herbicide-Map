# CA-4 operator names and small holds (loaded 2026-12-28)

This batch adds operator names and 258 unmapped San Mateo rows. No mapped points were created or moved, so `map_agg` and `CELLS_KEY` are unchanged.

## Operator names

9,676 operator IDs were added to `public.operator_names` (93,068 to 102,744). Existing names were not changed.

| Basis | IDs |
|---|---:|
| Reporting county's committed roster | 5,074 |
| Name already on file for the same county and permit | 3,939 |
| San Benito County permit list (request #26-661) | 663 |

Statewide named share of mapped applications: 79.2% (15,864,845 of 20,030,934) to 91.7% (18,385,528 of 20,046,607).

- San Benito: 9.3% to 97.5% (323,769 of 332,130).
- Ventura: 57.4% to 66.7% (452,628 of 678,501). 140 Ventura IDs (36,874 mapped applications) are not in the county roster.
- Sonoma: 67.5% to 85.5%. Santa Clara: 80.7% to 97.2%. Their six-character permits are matched on the full permit number after the county and year.

Not named: 5,735 IDs withheld (private individuals, family trusts or unclear names), 3,443 with no name on file, 54 where sources disagree, 4 blocked by earlier exclusions and 4 IDs that could not be parsed.

Some of these operator IDs also appear in other PUR years (for example 6,244 mapped 2024 Sonoma rows), so `normalize_summary.json` undercounts coverage. `data/operator_coverage.json` was recounted from the database for the 49 affected counties, which also picks up mapped rows loaded in #366 and #367.

Matching, privacy and the conflict rule are described in `normalize_ca4_operator_names.py` and `operator_privacy.py`. Only business, agency, farm and ranch names are published.

Privacy fix (2026-12-28): `operator_privacy.py` now drops a person-like prefix before ` - ` and a business name, and a trailing agent clause `BY` followed by a person-like name, without relying on the given-name list. Two names in `ca4-operator-names.csv` were corrected (operators 58255800060 and 06250600070), and the same two strings were corrected in the committed Yuba and Colusa roster, permit-site and notice-of-intent files. No other row in this batch changed. Named counts are unchanged, because both operators stay named.

`san-benito-roster-2020-2026.csv`: 313 public permits of 521. Each operator ID uses the name from the same permit year. The roster file holds each permit's latest name and shouldn't be used to name earlier years. In this batch, all 663 San Benito-based IDs were named from the permit list for the same permit year; none used a later year's name. Confidence: high for permit and operator as delivered, except the 10 permit-years that differ between the permit list and the commodity workbooks (the permit list is used).

San Benito source files (sha256):

| File | sha256 |
|---|---|
| 2020 Commodity Search Results.xlsx | 56ae338ece5bb247b9a49e11b4beb308cbbd0583f864375a9206e70cb69137d5 |
| 2021 Commodity Search Results.xlsx | f10603c031f12780d442563b3a0c8ce1fae4267f26200384ec58fa4eeadddb42 |
| 2022 Commodity Search Results.xlsx | 4d54d4adcad21ed9c9f9351702ac3f128471a27238d3d74884953e8158f2e856 |
| 2023 Commodity Search Results.xlsx | 5383304c6e0426b7d043d9bcc16f1db480da11a8b8d81b6fa634ac00cb85336c |
| 2024 Commodity Search Results.xlsx | 7d150308f40f4f800491df0f971753146c402853070bda219d5ea414586b0769 |
| 2025 Commodity Search Results.xlsx | 53d0256614f2998e492c568763864d2ac8eccb8bc6cd638503062b18e400e734 |
| 2026 Commodity Search Results.xlsx | d74757465d7363fd2d92c4e0aacd99252aba57df24508f9358b3e591ba90e915 |
| PermitResultsSprayMap.xlsx | 1de086dca49e6e85b05d07994ffa6e3a3341ce699816c36f892046bdfc090820 |

## Small holds

- **San Mateo ag 2026** (`san-mateo-2026-unmapped.csv`, from `normalize_san_mateo_unmapped.py`): 258 lines on permits 41VC50 (207), 4100124 (37), 4100036 (10) and 4100206 (4) loaded as `cpra-san-mateo-ag`, `unmapped-countywide`, with amount and acres blank. 8 exact repeats were left out, as in the 2026-12-24 load.
- **SCWA**: still held. The four monitored treatments already have sample-point coordinates, but overlap with Solano Irrigation District PUR rows could not be ruled out.
- **Sierra Valley GMD**: stored privately, pending the District Board's decision on mapping.
- **Central Valley Water Board**: tracker row set to ingested; the planned-use layer is live.

## County summary

`data/county_summary.json` now includes the 21,567 rows loaded in #366, #367 and #372, the 343 existing PUR rows those loads placed, and the 258 San Mateo rows. The NCTD held entry was removed because its 2026 use is loaded and 2022-2025 is covered by CDPR PUR. Operator naming was refreshed from `data/operator_coverage.json`. `db_rows_total` is 24,387,293.

## Questions for the source

1. **scwa-herbicide** (Solano County Water Agency). The Agency's NPDES annual reports describe one monitored glyphosate treatment each year: Horse Creek (2022-09-29 to 2022-10-07), Ulatis Creek (2023-09-27 to 2023-10-30), A-1 Channel (2024-09-05 to 2024-09-27) and A-1 Channel (monitored 2025-11-11 to 2025-11-18). The Agency's own permit 4801140 has no CDPR pesticide use rows in those months, but Solano Irrigation District's permit 4800262 does (CDPR USE_NO 3150172 and 3441075 in 2022, 3243441 and 3341442 in 2023, 3459138 in 2024, 3934364 in 2025). Did Solano Irrigation District apply these treatments, and were they reported to the county agricultural commissioner under Solano Irrigation District's permit?

2. **scwa-herbicide** (Solano County Water Agency). CDPR pesticide use reports for the Agency's permit 4801140 in December 2025 (USE_NO 4357718-4357721 and 4357759-4357762) list the same eight products and quantities as January 2022 (USE_NO 65618, 65619 and 65637-65642): Roundup Custom 8.25 QT, Dimension 2EW 54 OZ, Gallery SC 28 OZ, Milestone 12 OZ, Alligare Triclopyr 3 5 OZ, Turfgro Booster 64.4 OZ, Quest 23.6 OZ and Silicone Super Wetter 14 OZ. Do the Agency's records confirm that the same quantities were used in December 2025, or was the earlier report resubmitted?

3. **san-benito** (San Benito County Agricultural Commissioner, request #26-661). Some permits show a different Operator for the same Permit Number and Permit Year in PermitResultsSprayMap.xlsx than in the yearly Commodity Search Results workbook: 27K029A and 27K033X in 2022 (Taylor Farming LLC vs Mission Ranches), 3517265 in 2025 (Rinconcito Berry Farms LLC vs Rancho Aromas), 3518100 in 2026 (Gutierrez Farms, LLC vs Shingai Farms), and 3517220 in 2024 (People's Choice, Inc vs an individual operator). Which workbook shows the operator for that permit year?

4. **eldorado-ag-pur-2024** (El Dorado County Agricultural Commissioner, request P010503-120826). Permit 2900012 is reported by El Dorado County for Sierra Pacific Industries - Martell on forestry sites, and by Nevada County (request C008183-092226) for Alta Sierra Golf and Country Club on landscape sites. Can the county confirm the permit number it uses for Sierra Pacific Industries - Martell?

5. **san-mateo-ag-sites** (San Mateo County Agriculture/Weights & Measures). The file "Non-Production Ag MSPURs with site 2020-2026.xlsx" has no site, quantity or unit columns, and some lines repeat with the same Permit #, Month/Year and Product, for example permit 4100206 in October 2026 (TERAD3 AG BLOX, three lines) and permit 4100036 in May 2026 (RANGER PRO HERBICIDE, two lines). Are these repeats separate uses, and can the county export the same reports with the site, quantity used and unit columns?
