# December 29 evening out-of-state releases, second batch

Raw files are held outside git.

## Mississippi Forestry Commission

Tracker id: `ms-forestry-commission-herbicide`. Staging source 198, `ms_mfc_cogongrass_treatments_2020_2026`.

The release "Spraying 2020 - 2026.zip" has 86 files: bid packets and contracts for 2020, 2022, 2024, 2025 and 2026, and five GIS layers. The tracker note that the release was not retrieved is corrected.

### GIS layers

| Layer | Features | Staged | Duplicate copies not staged | No treatment date | Invalid date |
|---|---:|---:|---:|---:|---:|
| Cogongrass_treated_2020_2022 (points) | 2,624 | 2,614 | 10 | 0 | 0 |
| Cogongrass_Treated_2023 (points) | 985 | 659 | 1 | 325 | 0 |
| Cogongrass_Treated_2024&2025 (points) | 7,304 | 6,764 | 67 | 473 | 0 |
| Cogongrass_Treated_2026 (points) | 538 | 537 | 0 | 0 | 1 |
| Invasives_Treated_Areas_2026 (polygons) | 420 | 0 | | | |
| Total | 11,871 | 10,574 | 78 | 798 | 1 |

Staged by year: 2020: 557; 2021: 479; 2022: 1,578; 2023: 659; 2024: 2,827; 2025: 3,937; 2026: 537.

- A duplicate copy is a point at the same location with the same attributes. In the 2020-2022 layer the GPS accuracy field may differ between copies. Copies are listed in `ms-mfc-features-not-staged.csv`. Points at the same location with different dates or attributes are kept, because they can be separate visits or spots.
- Points with no treatment date are in layers named as treated, but nothing records that they were treated. They are not staged. The 473 undated points in the 2024-2025 layer are one block between the 2025 and 2024 records, and all of them also have no spot size.
- One 2026 point has the treatment date 1970-01-01 and no chemical or spot size. It is not staged.
- Acres: the 2020-2022 layer records area in square metres, converted at 4,046.8564224 m2 per acre, with the square metres kept. The 2023 layer records acres. Acres are filled on the 3,273 staged rows for 2020-2023 and sum to 1,200.301. The 7,301 staged rows from the 2024-2025 and 2026 layers keep their values (.01, .05, .1, .25, .5) as spot size as recorded, in `raw_props.spot_size_as_recorded`. Their acres are blank, and these values are excluded from all acre totals until the agency confirms the unit. See "Spot size units, 2024-2026" below. No product quantities are recorded.
- Chemicals are recorded only in the 2024-2025 and 2026 layers: glyphosate, imazapyr, glyphosate plus imazapyr (including the value GandI_Combo), or Other. Five staged points are kudzu, the rest cogongrass.
- County is assigned from the point location using Census county boundaries.
- No point is within 50 m of a Camp Shelby cogongrass treatment centroid in source 76, so the loads do not overlap.
- The 420 polygons in Invasives_Treated_Areas_2026 come from a layer named "Reported Invasive Area". They have a species and estimated acres, but no treatment date or chemical. They are kept in `ms-mfc-reported-invasive-areas-2026.csv` as reported areas, not applications. They are not written to `staging.planned_use`, whose category check allows only timber, cfip_vmp, contract_scope, pca_recommendation and notice_of_intent. Sixteen polygons record estimated acres of -1, left blank.
- The bid packets and the 2026 invitation for bids describe the program and contract terms. They do not list planned sites.

The Mississippi page and map now show 12,594 state and DOI records, up from 2,020.

### Contract costs

76 figures, cost-094 to cost-169, in `contract-costs.csv` and `data/reference/contract_costs.json`: hourly rates for cogongrass spraying, mileage rates, and contract not-to-exceed amounts. They are contract figures, not evidence of spraying or payment. 2020 contracts: four contractors, hourly rates $40.00 to $58.69, not to exceed $40,000 each. 2022: four contractors, $95.00 to $98.50 an hour, not to exceed $46,750 each. 2024: ten contracts, $115.00 to $267.50 an hour, not to exceed $23,481.25 or $53,333.33. 2025: nine contracts, $150.00 to $192.00 an hour. 2026: eight contracts, $158.00 to $181.50 an hour. Two 2020 contracts give mileage as the federal mileage rate, with no dollar amount, so no mileage figure is recorded for them.

`build_contract_costs.py` now also reads this CSV, and it keeps figures that were added by hand to the JSON and are not in any CSV. Before this change, rerunning it dropped `rutland-invoice-2026-07-21`. The rebuilt JSON keeps all 232 earlier figures.

No landowner names are published.

## City of Albuquerque, New Mexico

Tracker id: `albuquerque-nm-city-herbicide`, request #26-26583. 55 Parks and Recreation PDFs, 2,097 pages. Every page is a scanned image with no text layer and no fonts.

| File | Pages |
|---|---:|
| 2-2020 | 1 |
| 3-2020 | 40 |
| 4-2020 | 59 |
| 5-2020 | 78 |
| 7-2020 | 50 |
| 8-2020 | 36 |
| 9-2020 | 10 |
| 10-2020 | 4 |
| 3-2021 | 109 |
| 4-2021 | 130 |
| 5-2021 | 89 |
| 6-2021 | 66 |
| 7-2021 | 52 |
| 8-2021 | 7 |
| 9-2021 | 11 |
| 11-2021 | 1 |
| 12-2021 | 1 |
| 3-2022 | 41 |
| 4-2022 | 41 |
| 5-2022 | 34 |
| 6-2022 | 26 |
| 7-2022 | 20 |
| 8-2022 | 19 |
| 3-2023 | 52 |
| 4-2023 | 99 |
| 5-2023 | 75 |
| 6-2023 | 52 |
| 7-2023 | 29 |
| 8-2023 | 15 |
| 9-2023 | 14 |
| 2-2024 | 4 |
| 3-2024 | 57 |
| 4-2024 | 44 |
| 5-2024 | 7 |
| 6-2024 | 6 |
| 7-2024 | 4 |
| 8-2024 | 12 |
| 9-2024 | 12 |
| 10-2024 | 2 |
| 3-2025 | 36 |
| 4-2025 | 56 |
| 5-2025 | 10 |
| 7-2025 | 3 |
| 8-2025 | 4 |
| 10-2025 | 1 |
| 2-2026 | 2 |
| 3-2026 | 48 |
| 4-2026 | 114 |
| 5-2026 | 78 |
| 6-2026 | 26 |
| 7-2026 | 51 |
| 8-2026 | 39 |
| 9-2026 | 113 |
| 11-2026 | 61 |
| SKM_C551i26122810130 | 46 |

Sampled pages are handwritten City of Albuquerque Park Management Division pesticide application forms, one application per page. Each form has the date, start and end time, park name, specific area, pest target, product used, pesticide license number, EPA number, amount of chemical, mix rate, total amount applied, wind direction and speed, temperature, and the applicator's name. Nothing was transcribed or staged. The forms carry applicator names, which would not be published.

## Follow-ups from the smaller evening releases

- Cedar Rapids (`cedar-rapids-ia-city-herbicide`): all 43 scanned pages were reviewed. Five pages list a product: page 1 (2026-04-30, quantity 9 3/4), page 7 (2026-05-01, 2 1/2), page 15 (2026-05-01, 1/4), page 19 (2026-05-01, 1 3/4) and page 23 (2026-04-30, quantity blank). Each is a 1st round visit with the pre-emergent row checked and type "Granular". No product name is written, and the units column is blank. These five are staged unmapped as source 199, `ia_cedar_rapids_contractor_work_orders_2026`. Quantities are kept as written and out of totals. Pages 3 and 10 have product rows checked (page 3 pre-emergent and herbicide, page 10 fertilizer and herbicide) but no type, quantity or product name, so they are not loaded. The other pages have blank product tables. Pages 9 and 22 are rotated and blank. Technician names and street addresses are not stored. The Iowa page is unchanged because the rows are unmapped.
- Fulton County quote cost-088: the 2024 estimate 1912 reads "Spray guardrails as indicated, IL 27 and IL 28. 11000 LF (~1.20 acre)". The recorded wording matches the source, so it is kept.

## Spot size units, 2024-2026

Nothing in the release confirms that the 2024-2025 and 2026 spot sizes are acres.

- Field name: the field is `size_spot`. In the 2026 layer metadata its alias is "Size of Spot". Neither the name nor the alias gives a unit.
- Layer metadata: the 2024-2025 layer metadata shows that the source layer also had a field `est_acres`, and that `est_acres` was deleted from the delivered shapefile on 2026-12-29. The delivered file does not contain those values, and the metadata does not say how `est_acres` related to `size_spot`. The 2026 layer metadata has no acres field.
- Contract and bid wording: the 2024, 2025 and 2026 contracts and bid packets say contractors report treatments in the ESRI Field Maps "Invasive Treatment Reporting" map. They do not define the spot-size choices or their units. The 2026 invitation for bids describes treatment needs from "small patches (<0.1 acre)" to "large infestations (5+ acres)", but it does not say that spot size is recorded in acres.

Nothing in the release confirms that the unit of the 2024–2026 spot sizes is acres. A comparison with the 2023 layer, which records acres, is supporting evidence only:

| Layer | Rows | 25th percentile | Median | 75th percentile | Mean | 0.01 or less | Over 0.01 to 0.5 | Over 0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023 (acres) | 659 | 0.1 | 0.2 | 0.25 | 0.390 | 0.0% | 91.0% | 9.0% |
| 2024 (spot size as recorded) | 2,827 | 0.01 | 0.05 | 0.1 | 0.085 | 48.8% | 51.2% | 0.0% |
| 2025 (spot size as recorded) | 3,937 | 0.01 | 0.05 | 0.1 | 0.116 | 42.7% | 57.3% | 0.0% |
| 2026 (spot size as recorded) | 537 | 0.05 | 0.1 | 0.1 | 0.102 | 3.0% | 97.0% | 0.0% |
| 2024–2026 combined (spot size as recorded) | 7,301 | 0.01 | 0.05 | 0.1 | 0.103 | 42.2% | 57.8% | 0.0% |

Both distributions consist mostly of small fractional values. In 2023, 600 of 659 rows (91.0%) are 0.5 acres or less, and the most common values are 0.1 (275), 0.25 (181) and 0.2 (83). All 7,301 rows from 2024–2026 use one of five values: .01, .05, .1, .25 and .5. The later values are smaller: the 2024–2026 median is 0.05, compared with 0.2 in 2023, and 3,079 later rows (42.2%) are 0.01. No 2023 row is 0.01 or less, and 59 rows from 2023 (9.0%) are over 0.5.

The similarity between the distributions does not confirm the unit. The December 30 database correction cleared acres on these 7,301 rows, added the spot size label to record details, and rebuilt the Mississippi map data. Until the Mississippi Forestry Commission confirms the unit, the 2024–2026 values are shown as spot size as recorded. The acres field on these rows is blank, and the values are excluded from every acre total.
