# Ameren Missouri transmission herbicide records, 2017-2025 (staged)

Public, downloadable data only (no sign-in, no records request). Writes are limited to `staging.sources`, `staging.state_records` and `staging.planned_use`. Nothing was loaded into `public.applications`, `staging.us_map_agg` or `staging.water_monitoring_results`. The Missouri state page and `states/maps/mo.png` are updated. The root `index.html`, `CELLS_KEY`, `states/index.html` and `data/records_requests.json` are unchanged. Raw downloads are not committed.

## Staging summary

| State | staging.state_records before | added | after |
|---|---:|---:|---:|
| MO | 2,009 | 192 | 2,201 |

| source id | source_key | rows | years | notes |
|---|---|---:|---|---|
| 188 | mo_ameren_transmission_herbicide_2017_2025 | 192 | 2017-2025 | Ameren Missouri completed transmission right-of-way ground herbicide work |

The database assigned the source id. Inserts are insert-only and skip a row when the same `source_key` and `record_id` already exist. File `mo-ameren-transmission-herbicide-2017-2025.csv`, SHA256 `37d10bbc608faeb73c8492a82a63f5cb744fa7215210def470bd5056395df4ee`.

## 1. Ameren Missouri completed transmission herbicide work

- **Publisher:** Union Electric Company d/b/a Ameren Missouri, annual vegetation management reports filed with the Missouri Public Service Commission under 20 CSR 4240-23.030.
- **Files:** the public `AmerenAnnualTXWorkplan<year>.completed work.xlsx` attachment in each filing. Only the Missouri `AMO` sheet is used. The Illinois `AIC` and `IL` sheets in the 2023-2025 workbooks are left out.
- **2024:** the corrected attachment `AmerenAnnualTXWorkplan2024.completed work_CORRECTED.xlsx` is used. Ameren said the first version had broken links. The herbicide values are the same in both.
- **Not loaded:** the 2026 scheduled-work workbook, which is a plan.
- **Rows:** one row for each transmission line and quarter with ground herbicide miles above zero, from the "Ground Herbicide (L,H,B) Maintenance" columns. Ameren's transmission strategy lists low volume foliar, high volume foliar and basal methods. The workbook does not spell out L,H,B. Aerial herbicide is zero in every year.
- **Fields:** `raw_props.miles_treated` and `raw_props.quarter`, with the line name, alpha code, voltage, circuit miles, case number and filing links. `chemical` and `acres` are blank, and no product quantities are recorded. Miles are not converted to acres. `county` is blank because the source names lines, not counties. `helicopter` is false because this is ground work. Supervisor initials are not copied. Confidence is medium.

| Year | Case | Filing | Document | Lines | Rows | Miles |
|---|---|---|---:|---:|---:|---:|
| 2017 | EO-2018-0253 | https://efis.psc.mo.gov/Case/FilingDisplay/101551 | 15404 | 18 | 20 | 332.9 |
| 2018 | EO-2019-0292 | https://efis.psc.mo.gov/Case/FilingDisplay/120555 | 17382 | 4 | 4 | 87.0 |
| 2019 | EO-2020-0313 | https://efis.psc.mo.gov/Case/FilingDisplay/120722 | 26517 | 21 | 21 | 311.0 |
| 2020 | EO-2021-0330 | https://efis.psc.mo.gov/Case/FilingDisplay/209354 | 13885 | 11 | 11 | 391.0 |
| 2021 | EO-2022-0273 | https://efis.psc.mo.gov/Case/FilingDisplay/110778 | 17384 | 40 | 40 | 966.0 |
| 2022 | EO-2023-0341 | https://efis.psc.mo.gov/Case/FilingDisplay/111029 | 26519 | 20 | 20 | 328.0 |
| 2023 | EO-2024-0271 | https://efis.psc.mo.gov/Case/FilingDisplay/587208 | 777359 | 11 | 11 | 343.0 |
| 2024 | EO-2025-0266 | https://efis.psc.mo.gov/Case/FilingDisplay/639032 | 867040 | 22 | 22 | 509.0 |
| 2025 | EO-2026-0256 | https://efis.psc.mo.gov/Case/FilingDisplay/641535 | 871096 | 41 | 43 | 746.0 |
| Total | | | | 188 | 192 | 4,013.9 |

### Totals check

Extracted miles were compared with each workbook's quarterly Totals row (`mo-ameren-totals-check.csv`). Every quarter matches except 2019 Q2, where the extracted total is 268 and the workbook total is 266. The 2019 totals formula stops at row 126 and leaves out row 128, Dupo Ferry-Selma, which has 2 herbicide miles and 1 other mile. The 2019 annual report gives 914 miles for all activities, which agrees with the full set of rows (914.5) rather than the workbook footer (911.5). The row is kept and flagged.

### Notes on the source

- The 2022, 2023 and 2024 completed workbooks still carry the heading "Scheduled Work Listed By Miles". Each annual report files them as completed work. In 2023 and 2024 the `MO` summary sheet uses the AMO totals as completed miles.
- In 2020 and 2022 every herbicide entry is identical to the schedule filed the year before, while other work types in those workbooks changed.
- Some entries exceed the listed circuit miles, for example Osage Plant-Osage Sub (Four Circuits), 8 miles on 1.8 circuit miles in 2018. Values are kept as reported.
- Seven rows have the ROW name "ITC" and are kept because they are on the Missouri sheet.
- The 2025 Carry Over sheet lists postponed reclamation work on Dorsett Sub Tap-4, Dorsett Sub Tap-8 and Central Watson. Those three 2025 rows are kept and flagged. The two lines whose herbicide is listed as delayed have no 2025 herbicide rows.

## 2. Map locations

- **Map source:** Homeland Infrastructure Foundation-Level Data (HIFLD) Electric Power Transmission Lines, U.S. Department of Homeland Security. Produced by Oak Ridge National Laboratory, Los Alamos National Laboratory, Idaho National Laboratory and the National Geospatial-Intelligence Agency Homeland Security Infrastructure Program team. Listed on data.gov as a U.S. government work (https://catalog-old.data.gov/dataset/electric-power-transmission-lines, license https://www.usa.gov/government-works).
- **Copy used:** HIFLD Next, Public Environmental Data Partners, https://hifld.publicenvirodata.org/collections/hifld/datasets/transmission-lines-1 (GeoPackage v1.0.0; latest source date 2024-09-26).

**Match rule.** A line is mapped only when all of these hold:

1. The Ameren line name is a plain two-endpoint name such as "Bland-Franks-3". Taps, supplies, expansions and partial or "MO side" lines are not matched.
2. Both endpoint names equal the HIFLD origin and destination substation names after removing case, periods and a voltage suffix such as "(345KV)". The one spelling alias is Rivermines = Rivermine.
3. The HIFLD path is one segment, or two segments joined at a single unnamed TAP or UNKNOWN node whose ends are within 0.5 miles of each other.
4. Every segment is owned by Union Electric Co - (MO), is in service, and has the same voltage as the Ameren line.
5. The HIFLD length is within 12% of the Ameren circuit miles, or of the circuit miles divided by the number of circuits named (for example "1 & 2").
6. If more than one path qualifies, their midpoints are within 1 mile of each other. The shortest path in segment count is used.

The point is the midpoint along the matched line. It is marked approximate (`raw_props.location_approximate`) because the treated stretch within the line is unknown. `raw_props.hifld_match` keeps the HIFLD ids, length and the HIFLD `INFERRED` flag, which marks lines with some inferred attributes.

**Result:** 25 rows on 14 lines (881.2 miles treated) are mapped. The other 167 rows have no coordinates. Most HIFLD substation names in Missouri are unnamed codes. `mo-ameren-line-matches.csv` gives the result for each line.

## 3. Planned use

- **Ozark Electric Cooperative**, https://www.ozarkelectric.com/right-of-way, read 2026-12-29. The "Scheduled ROW Work" table lists 7 Herbicide Application jobs by Progressive Solutions, each with a named substation, feeders and target dates of 2026-06-01 to 2026-09-30. They are in `staging.planned_use` as `contract_scope` rows with `request_id` `mo-ozark-electric-row-schedule-2026`. No products or acres are stated, and the rows are not mapped. Mechanical clearing rows are left out. File `mo-ozark-electric-planned-use-2026.csv`.
- **White River Valley Electric Cooperative**, https://www.whiteriver.org/reliability/row/, is skipped. The heading reads "2027 Integrated Vegetation Management Projects" while the text says the projects are "tentatively scheduled for 2026", and the page gives no dates for the 14 herbicide areas. The page was last modified 2026-12-21, which suggests 2027 but does not settle it.

## 4. State page and map

`states/missouri/index.html` now counts 2,201 records and describes the Ameren rows and the planned Ozark Electric schedule. `states/maps/mo.png` adds the 14 approximate Ameren line points. The Missouri page has no water-test section.

## Questions for the source

Ameren Missouri, Missouri Public Service Commission case EO-2026-0256. Filing: https://efis.psc.mo.gov/Case/FilingDisplay/641535

1. The completed transmission workplans give herbicide miles by line and quarter but no product or amount. Which herbicide products were used, and how much of each?
2. In 2020 and 2022 the completed herbicide entries are identical to the schedule filed the year before. Were those entries recorded as completed work, or carried over from the schedule?
3. The 2025 Carry Over sheet lists postponed reclamation work on Dorsett Sub Tap-4 (4 miles) and Dorsett Sub Tap-8 (2 miles), the same miles shown as completed herbicide. Was that herbicide work completed in 2025?

## Files

- `mo-ameren-transmission-herbicide-2017-2025.csv`: staged Ameren rows.
- `mo-ameren-totals-check.csv`: extracted miles against workbook totals.
- `mo-ameren-line-matches.csv`: HIFLD match result for each line.
- `mo-ozark-electric-planned-use-2026.csv`: planned-use rows.
- `build_rows.py` and `build_planned.py`: build the CSVs.
- `render_mo_map.py`: draws `states/maps/mo.png`.
