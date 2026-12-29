# Oregon Department of Agriculture — Noxious Weed Program (2020–2026)

Staged into Supabase `staging.*` (`source_id = 163`, `source_key = 'or_oda_noxious_weed_pars_2020_2026'`).

## Source release
- Agency: Oregon Department of Agriculture (ODA) — Noxious Weed Control Program
- Delivery: File geodatabase (`ODA_NW_Program20_26.gdb`, EPSG:2994) and `Herbicide Details.xlsx` (42 herbicide products with EPA registration numbers, active ingredients, and concentrations). Raw ZIP (SHA-256 `ca718b1c1448119ddf489cd795d4381ed6aa806e1d50d849210647ac2eb5d5c1`), geodatabase, and workbook are held off-repo.

## Geodatabase layers
| Layer | Geometry | Features | Disposition |
|---|---:|---:|---|
| `ODA_PARs_2020_2026` | MultiPolygon | 2,224 | Deduplicated to 2,207 distinct applications and staged |
| `ODA_PARs_2020_2026__ATTACH` | Table (no geom) | 58 | Attachment metadata; not staged |
| `ODA_ObserationPT_20_26` | Point | 8,962 | Weed observation inventory; catalogued, not staged |
| `ODA_ObserationPT_20_26__ATTACH` | Table (no geom) | 141 | Attachment metadata; not staged |
| `ODA_ObserationLN_20_26` | MultiLineString | 489 | Weed observation inventory; catalogued, not staged |
| `ODA_ObserationLN_20_26__ATTACH` | Table (no geom) | 0 | Attachment metadata; not staged |
| `ODA_ObserationPLY_20_26` | MultiPolygon | 1,158 | Weed observation inventory; catalogued, not staged |
| `ODA_ObserationPLY_20_26__ATTACH` | Table (no geom) | 13 | Attachment metadata; not staged |

## Distinct application count & deduplication
- Raw `ODA_PARs_2020_2026` features: **2,224** (all `chemical treatment`).
- Exact duplicate feature copies removed: **17** (stale `2026-07-30` edit copies with null `Net_acres` duplicating `2026-12-16`/`2026-12-23` records sharing identical timestamp to the second, county, chemical, mix volume, and polygon area).
- Distinct applications staged: **2,207** (2,201 with named herbicide products; 6 chemical treatments with unspecified product; 0 aerial/helicopter).

## Active-ingredient conversion & confidence
- `Net_acres` matches `Amount_of_mix (gal) / Calibrated_Rate2 (gal/acre)` within 0.01 acres on 2,178 of 2,180 rows; where `Net_acres` was missing or had a negative-sign typo (`-12.0` for `180 gal / 15 GPA = 12.0 ac`), `Amount_of_mix / Calibrated_Rate2` was used and tagged in `net_acres_source`.
- Rates (`rate1concentrate`, `rate2concentrate`, `rate3concentrate`) are in `oz/acre` (fluid oz/acre for `lb/gal` liquid concentrates; dry oz/acre for `% DF` dry flowables).
- **2,142 of 2,207** applications were safely converted to active-ingredient weight: **1,385.89 lb (628.63 kg)** across **3,386.54 net treated acres** (73,865.07 gal total spray mix).
- Excluded from kg conversion (left null rather than estimated):
  - Products not listed in `Herbicide Details.xlsx`: `HiDep` (92 slots), `Class 40A 2,4-D` (1 slot), `Other (unspecified)` (12 slots).
  - Products with ambiguous concentration/unit pairings in `Herbicide Details.xlsx`: `Opensight` (13 slots; dry granule listed as `lb/gal`), `ProcellaCOR SC` (40 slots; aquatic PDU/fl oz ambiguity).

## Year-by-year summary (staged)
| Year | Distinct Applications | Named Product | Converted AI | Net Acres | Spray Mix (gal) | Active Ingredient (lb) | Active Ingredient (kg) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 263 | 262 | 256 | 526.88 | 10,453.28 | 137.42 | 62.33 |
| 2021 | 247 | 247 | 239 | 557.94 | 11,032.78 | 155.00 | 70.31 |
| 2022 | 295 | 291 | 283 | 472.93 | 10,736.23 | 224.86 | 102.00 |
| 2023 | 302 | 302 | 297 | 589.55 | 12,828.32 | 252.00 | 114.30 |
| 2024 | 360 | 360 | 347 | 606.29 | 12,140.50 | 240.08 | 108.90 |
| 2025 | 323 | 322 | 306 | 349.53 | 7,352.94 | 150.95 | 68.47 |
| 2026 | 417 | 417 | 414 | 283.43 | 9,321.03 | 225.58 | 102.32 |
| **Total** | **2,207** | **2,201** | **2,142** | **3,386.54** | **73,865.07** | **1,385.89** | **628.63** |

## Overlap check against Oregon ODF FERNS
- Operator overlap with `or_ferns_2020_2026` / `or_ferns_pre2020`: **0**.
- Spatial/temporal check (~1 km grid, same calendar year, 2020–2026): **14** coincidences (10 Right-of-way, 2 Parks / Rec Facilities, 1 Riparian, 1 Forest). The 1 Forest coincidence is adjacent to an unrelated private timber NOAP (`2026-582-07004`).
- Double-counted applications: **0**.

## Privacy
- All reporter, manager, creator, editor, and landowner names, vehicle numbers, roads/mileposts, site names, and free-text notes were stripped.
- Private ownership values are withheld as `Private individual (withheld)`.

## Files
| File | Contents |
|---|---|
| `oregon-oda-pars-2020-2026.csv` | 2,207 privacy-clean distinct ODA herbicide applications (2020–2026) |
| `oregon-oda-herbicide-details.csv` | 42-product reference table from `Herbicide Details.xlsx` |
| `oregon-oda-observations-inventory-2020-2026.csv` | Year-by-year inventory of the 3 weed observation layers (10,609 features, not staged) |
| `normalize_summary.json` | Machine-readable counts, year totals, and QA metadata |
