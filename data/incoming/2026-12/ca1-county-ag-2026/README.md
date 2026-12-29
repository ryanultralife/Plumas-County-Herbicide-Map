# County agricultural commissioner use reports, CA-1 batch (loaded 2026-12-28)

54,217 rows with 801,669.30 lb of active ingredient were inserted into `public.applications`: 54,207 from the county
CalAgPermits exports for Colusa, El Dorado and Alpine, Placer, Yolo, Nevada and Santa Cruz, and 10 from 2025 San Benito
County Water District use reports. 5,920 rows are mapped (167,763.02 lb) and 48,297 are `unmapped-countywide`.

`map_agg` was recomputed for the 327 affected cells and refreshed. `juris_agg` and `app_samples` were refreshed once.
`CELLS_KEY` is v32. `map_totals()` went from 43,907 cells, 20,035,389 rows and 952,059,273 lb to 43,933 cells,
20,041,309 rows and 952,227,036 lb.

Raw releases stay outside git.

## Files

- `ca1-input-lines.csv`: the 54,207 county lines selected for loading. `source_row` is the row number in the county's export sheet. Only WEB document numbers are kept. License numbers, addresses, submitter names, free text and private individuals' names are left out.
- `normalize_ca1_county_ag.py` writes `ca1-inserted-rows.csv`, `ca1-operator-names.csv` and `normalize_summary.json`.
- `line-decisions.json` accounts for every line in the ten exports.
- `dpr-ai-rates.csv`: CDPR pounds of all active ingredients per unit of product, by registration number. Multi-ingredient rates were scaled from the earlier main-ingredient rate by the PUR 2024 `PROD_CHEM` percents. `basis` says whether the rate comes from the same registration in CDPR 2025 or 2024, a related registration suffix, a same-name product, the CDPR 2024 product table, or a unit conversion. A `+all_ai` suffix marks a scaled rate. Carbon dioxide rates are unchanged.
- `amount-withheld.csv`: 11 lines kept with a blank `amount` (see Values to review).
- `site-codes.csv`: CDPR site names used in `project` and for land type.
- `permit-single-section.csv`: the 78 permit-years whose permit sites for that year fall in exactly one PLSS section.

Source checksums (sha256) as received:

| Input | Bytes | sha256 |
|---|---:|---|
| colusa-mspur | 2,058,001 | be845244e44aba113e88a03f095f710da414d989e7c1e2f1ee64f85d28eedca9 |
| alpine-mspur | 258,725 | 1eaa91824441844388fa135c900d2759de20850a59b671a4f3914c8b3c1fea01 |
| el-dorado-mspur | 3,811,797 | c678df0bd8968cef7f4d82c3db22c2bdeddc31970884860ed9dab7e378fb840a |
| el-dorado-pur | 3,407,019 | b91b73cc85bda48400b89e731344884729273a19ec1e6d46bdee2b0365555414 |
| placer-mspur | 4,606,159 | c71969f684b68580a88928d12366dd4386623eccec0a29d937844a4dc4d6a84f |
| yolo-mspur | 10,738,764 | 80a3022603685002ba9ebbc89fbdcdc672363545427feb95c60e042c59005c43 |
| nevada-mspur | 1,645,390 | ea90797088bf79fb75b7fdbe1ef11749841a711518a007d2f6a5d7ada85d7a32 |
| nevada-pur | 129,940 | 83dbe83ee3aab154634e818cc3d202d84eeacba27ec3c8b5684c4e9673e26ec5 |
| nevada-prodag | 172,444 | cefb0ebd291d9b04b659ca404f4c4b226a79ebaec14039ea3919938e44ec8fff |
| santa-cruz-mspur | 4,220,791 | 962ac77081860c6556119cc8838ba539a8028347959150b3757ef815c609c8dc |
| colusa permit sites | 27,201,739 | 46f0b2440e18e34febc90c4f1c9da50c5f9db9b0a553b61701effe919df65705 |
| yolo permit sites | 34,703,329 | 3bc7f5f5423d74410059cab8cfdb131af267a2578517472b58cadee40d088a9b |
| santa-cruz permit sites | 653,958 | 77805689da01b091ce621dea274d7cfe87b101954fd51419072f6e22257ba14b |

## Results

| File | Source | Lines | In CDPR PUR | Inserted | Mapped | Unmapped | Pre-2026 | lb AI | Other skips |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| colusa-mspur | `cpra-colusa-ag` | 16,366 | 11,543 | 2,749 | 300 | 2,449 | 48 | 177,189.41 | 90 pre2026 unresolved, 92 no date, 1,483 pre2026 zero use, 29 pre2026 no quantity, 24 overlap cpra caltrans d3, 4 incomplete no operator site or unit, 349 zero use, 3 no product line |
| alpine-mspur | `cpra-alpine-ag` | 1,694 | 759 | 291 | 0 | 291 | 0 | 110.04 | 498 pre2026 zero use, 3 pre2026 incomplete or error, 143 zero use |
| el-dorado-mspur | `cpra-el-dorado-ag` | 30,819 | 18,710 | 9,043 | 0 | 9,043 | 175 | 74,379.18 | 136 pre2026 draft, 67 draft, 72 incomplete or error, 2,002 pre2026 zero use, 751 zero use, 18 superseded by accepted report, 5 pre2026 unresolved, 12 overlap cpra caltrans d3, 3 overlap facts usfs |
| el-dorado-pur | `cpra-el-dorado-ag` | 14,464 | 10,249 | 3,994 | 3,994 | 0 | 1 | 95,435.55 | 112 pre2026 draft, 73 draft, 29 superseded by accepted report, 7 incomplete or error |
| placer-mspur | `cpra-placer-ag` | 48,604 | 30,149 | 15,829 | 0 | 15,829 | 123 | 132,570.12 | 1,670 pre2026 no quantity, 693 no product line, 149 pre2026 unresolved, 4 no registration, 14 incomplete no operator site or unit, 24 overlap cpra caltrans d3, 72 product without quantity |
| yolo-mspur | `cpra-yolo-county-ag` | 81,483 | 68,549 | 12,231 | 913 | 11,318 | 235 | 204,977.25 | 113 pre2026 unresolved, 394 pre2026 draft, 19 pre2026 incomplete or error, 2 pre2026 rejected, 86 draft, 17 overlap cpra caltrans d3, 56 incomplete or error, 16 superseded by accepted report |
| nevada-mspur | `cpra-nevada-ag` | 13,519 | 7,595 | 4,002 | 0 | 4,002 | 0 | 30,433.34 | 96 pre2026 draft, 101 draft, 1,203 pre2026 zero use, 6 pre2026 incomplete or error, 9 overlap cpra caltrans d3, 504 zero use, 3 incomplete or error |
| nevada-pur | `cpra-nevada-ag` | 675 | 520 | 154 | 154 | 0 | 0 | 27,632.78 | 1 pre2026 draft |
| nevada-prodag | `cpra-nevada-ag` | 1,081 | 757 | 279 | 279 | 0 | 0 | 1,144.49 | 22 pre2026 draft, 4 no date, 3 draft, 16 duplicate of nevada pur |
| santa-cruz-mspur | `cpra-santa-cruz-ag` | 28,237 | 18,806 | 5,635 | 280 | 5,355 | 40 | 57,250.74 | 119 pre2026 draft, 140 draft, 2,730 pre2026 zero use, 785 zero use, 18 pre2026 unresolved, 3 incomplete or error, 1 no date |
| sbcwd-2025-notices | `cpra-sbcwd` | 10 | 0 | 10 | 0 | 10 | 0 | 546.40 |  |

## Which lines are loaded

- **2026 lines** are new because no CDPR PUR release covers 2026 yet.
- **Report status.** Accepted lines are loaded. Lines that were submitted but not yet accepted (OK/SUB, OK/CTY, pending) are loaded when no accepted report exists for the same operator and period. REJ/DPR lines are treated the same way, because 1,284 of 1,286 such lines in the pre-2026 exports are present in CDPR PUR. 63 lines superseded by an accepted report are skipped. Draft, incomplete and error lines are dropped. The Colusa and Placer exports give no status (`not_reported`). The source status is kept in the CSV.
- **No quantity.** Zero-use reports, reports with no product line (696) and 72 Placer lines that name a product with no quantity are not loaded. No amount is assumed for them.
- **Incomplete lines.** 18 lines with no operator id, commodity or unit are left out; lines like these in earlier years are not in CDPR PUR. 4 Placer lines without a registration number are also left out.
- **Other sources.** 86 Caltrans 2026 lines in Colusa, El Dorado, Placer, Yolo and Nevada are skipped because the Caltrans District 3 work orders (`cpra-caltrans-d3`) cover that use. 3 Forest Service lines on an El Dorado right-of-way permit are skipped as likely overlap with FACTS. 16 Nevada production-ag lines that repeat permit use report lines are loaded once.

## Pre-2026 lines

Pre-2026 lines were compared with CDPR PUR line by line on county, operator (permit or license), month and product,
then quantity. Each CDPR row is used once. No whole county period is missing from CDPR PUR.

Only 622 pre-2026 lines (12,029.53 lb AI) were loaded. A document qualified when none of its lines matched CDPR PUR,
the operator had no CDPR PUR rows for that month, it was filed more than 150 days late, and no nearby CDPR rows for
that operator and product or with the same quantities could be the same use. In the exports without a status, the
filing also had to be in a later year. Loaded lines carry "(filed late, absent from CDPR PUR)" in `project`.

| Export | Year | Operator | Rows |
|---|---|---|---:|
| el-dorado-mspur | 2024 | 49ER TERMITE & PEST CONTROL | 121 |
| yolo-mspur | 2022 and 2023 | ORKIN PEST CONTROL-W SAC | 184 |
| placer-mspur | 2025 | BELL PEST CONTROL | 102 |
| el-dorado-mspur | 2025 | BELL PEST CONTROL | 37 |
| santa-cruz-mspur | 2022 | DAVEY TREE EXPERT COMPANY | 37 |
| colusa-mspur | 2021 | COLUSA MOSQUITO ABATEMENT DIS. | 24 |
| others | 2020-2024 | 17 smaller groups | 117 |

375 other unmatched pre-2026 lines (`pre2026_unresolved`) are not loaded because their absence from CDPR PUR is not clear.

## Conventions

- `app_id` is `source:YYYY-MM:file-tag:source_row`, so a rerun produces the same ids.
- `owner` is the permit id `[county][yy][permit]` as in CDPR PUR. Operators who file under a license rather than a permit carry their public business name instead of the license number.
- `activity` is the CDPR site code. `amount` is the sum of active-ingredient pounds; the named ingredient is the heaviest one. 2,541 adjuvant rows have no ingredient and no amount. Acres are kept only when the area was reported in acres. The reported application method is kept; monthly summaries record none.
- Individuals are shown as "Private individual (withheld)". Businesses and agencies keep their names. 1,110 operator names were added where the operator id had none; 4 existing names were left as they were.
- Notices of intent and permit conditions are not use and are not counted.

## Placement

| Basis | `loc_quality` | Rows |
|---|---|---:|
| Section reported on the line | (none, as in CDPR PUR) | 4,427 |
| Permit has one section that year, describing a specific site | `approx-permit-site-section` | 906 |
| Permit has one section that year, but the site covers varied or district-wide areas | `low-permit-reference-section` | 587 |
| Everything else | `unmapped-countywide` | 48,297 |

Mapped rows sit at the PLSS section centroid. Permit sections were read only for Colusa, Yolo and Santa Cruz, the three
releases with permit-site exports. El Dorado, Placer and Nevada monthly summaries therefore stay unmapped. No placement
of existing CDPR PUR rows was changed.

The 2026-12-28 load used `lib.comtrs_centroid`. `ca1-inserted-rows.csv` and the database rows were not regenerated.
`normalize_ca1_county_ag.py` now looks up `county_cd + plss` in the CDPR table (`lib.co_mtrs_centroid`). If a later
rerun has to fall back to the approximation, `loc_quality` is set to `approx-plss-centroid` unless a permit-site
flag is already present.

## Values to review

- 15 rows for six products (Adament Flow, Sumari Triton Ant Gel Bait, Pre-Empt Fly Bait, Rightline Dithiopyr 2 EW, Elisys Fungicide, Apivar 2.0) have no CDPR reference and carry no ingredient or amount. Their `project` ends "(active ingredient unknown)".
- 11 rows are kept with a blank active-ingredient amount. The reported product quantity stays in the CSV and in `project`; no substitute is estimated. All 11 are unmapped, so the map is unchanged. Their previous values are backed up in `staging._undo_ca1_amount_withheld_20261228`.

| app_id | Product | Reported | Amount previously derived (lb) |
|---|---|---:|---:|
| `cpra-placer-ag:2026-08:mspur:42305` | IGI CARBON DIOXIDE | 15,900 LI | 53,485.14 |
| `cpra-placer-ag:2026-02:mspur:42307` | IGI CARBON DIOXIDE | 2,100 LI | 7,064.08 |
| `cpra-placer-ag:2026-01:mspur:42326` | IGI CARBON DIOXIDE | 1,500 LI | 5,045.77 |
| `cpra-yolo-county-ag:2026-06:mspur:75175` | SUMMIT BTI MP | 7,230 LB | 7,230.83 |
| `cpra-yolo-county-ag:2026-07:mspur:76465` | SUMMIT BTI MP | 18,860 LB | 18,862.16 |
| `cpra-yolo-county-ag:2026-08:mspur:77698` | SUMMIT BTI MP | 102,280 LB | 102,291.74 |
| `cpra-yolo-county-ag:2026-09:mspur:78888` | SUMMIT BTI MP | 38,670 LB | 38,674.44 |
| `cpra-yolo-county-ag:2026-10:mspur:79933` | SUMMIT BTI MP | 12,200 LB | 12,201.40 |
| `cpra-nevada-ag:2026-05:mspur:13089` | IGI CARBON DIOXIDE | 20 LI | 67.28 |
| `cpra-nevada-ag:2026-04:mspur:13123` | IGI CARBON DIOXIDE | 200 LI | 672.77 |
| `cpra-nevada-ag:2026-03:mspur:13124` | IGI CARBON DIOXIDE | 100 LI | 336.38 |

**Carbon dioxide reported in liters** (IGI Carbon Dioxide, 7173-313-AA). CDPR lists the product as a pressurized gas and converts liters at about 3.37 lb of product per liter, from a density of 12.748 lb per gallon and a specific gravity of 1.53. That specific gravity matches carbon dioxide gas relative to air, and a liter of gas weighs far less than 3.37 lb. CDPR itself applied this factor to the same operator's 11 Nevada County lines for December 2024 to December 2025 (120 to 600 liters, mostly 300 liters per application, or about 1,009 lb each). The operator has no CDPR carbon dioxide history in Placer. In 2026 the same operator reported the product in pounds at 54.1 lb for 20 applications in Placer and 200 and 250 lb per application in Nevada. Statewide in CDPR 2023-2025, pounds reported per application have a median of 10 lb, against 50.5 lb derived from liter reports. Only one CDPR line exceeds 10,000 liters. Because the liter conversion is not credible, all six liter-reported carbon dioxide rows in this batch have a blank amount. Carbon dioxide reported by weight is unchanged.

**Summit Bti MP** (6218-83). CDPR 2020-2025 has 9 lines for this registration statewide, all for one Orange County operator and all between 7.5 and 91 grams. None is in Yolo. The five 2026 Yolo lines report 7,230 to 102,280 lb each. The operator's past use in Yolo was of formulated larvicide granules, not this technical powder. No comparable CDPR use exists for the product, so the amounts are blank.

- The Placer ag PUR export has no dates, so it was not loaded.

## San Benito County Water District 2025 notices

The 10 lines held back in `../ca2-agency-mspur-2026/` come from two contractor completion notices that serve as use
reports: 2025-07-30 (REC-9544611, 20 acres, 4 lines) and 2025-11-11 (PUR-16325483, 55 acres, 6 lines). CDPR PUR has the
July notice's Cornerstone Plus line but none of the other four, and nothing matching the November mix. They are loaded
as `cpra-sbcwd`, unmapped countywide. A similar March 2025 mix in CDPR PUR is a different event.

Across both batches, 65 San Benito lines already in CDPR PUR were skipped: 50 monthly lines for 2020-2023, 9 PUR
lines for 2024 and 6 lines on the 2025 notices.

## Private and summary data

- `staging.contractor_use` (private; defined in `../ca2-agency-mspur-2026/contractor_use.sql`) holds 184,729 contractor and license records for this batch, including lines already in CDPR PUR. 184,469 are linked to an `app_id`. The 10 San Benito records there are now linked to the rows loaded here.
- `data/operator_coverage.json` was recomputed for the seven counties in this batch.
- `data/county_summary.json` adds the sources loaded in CA-2 and this batch (54,703 rows) using the grouping in `build/gen_county_summary.py`, and drops the Sacramento DOT 2026 entry that is no longer held. `db_rows_total` is now the sum of the counties; it had been 246 short. Loads between #335 and #381 are still not reflected in that file.

## Checks

- Applied to 4,000 CDPR 2025 rows, the rate table gives 121,185.5 lb against 121,185.2 lb in CDPR.
- 60 inserted rows across all ten exports were checked against the original workbooks.

## Pound rule
Transport GHP `8033-96-AA-101563` and Transport Mikron `8033-109-AA-101563` scale through a same-product alias (about 1.83x). Four registration numbers remain unmatched and stay at the earlier main-ingredient value: 12455-151-ZA, 38167-36-AA-5905, 53883-118-ZA, 53883-90-AA. Multi-ingredient factors use 2024 `PROD_CHEM` percents. 2025 observed shares are not in the repo, so HOMEPLATE stays on the 2024 factor (about 1.82x) rather than the 2025 observed share (about 1.77x). Overlap matching for this batch used county, operator, month, product and quantity, not pounds, so the pound-rule change does not alter which lines were treated as already in CDPR PUR.

Live totals are being restated. This release was loaded under the earlier largest-ingredient (or main-ingredient) pound rule. The committed rows and summaries were not regenerated. A later rerun of the loader uses the all-ingredient sum; the named ingredient stays the heaviest one.
