# Solano County Water Agency: NPDES annual aquatic herbicide application reports, 2020-2025

- Source: Solano County Water Agency response (received 2026-12-23) to a California Public Records Act request. Six PDFs, all with a text layer, prepared by the Agency's consultant.
- Raw PDFs are held outside git and are not committed. The letters and certification pages carry staff, consultant and agency case-manager names, signatures and phone numbers. No output here reads any of those. Only the Agency name is kept. SHA-256 of each source PDF is in `normalize_summary.json`.
- Status: **nothing loaded** to `public.applications`. The four monitored treatments are prepared in application column order but marked `loaded=no`. The tracker entry `scwa-herbicide` stays `delivered`.

## What the reports say

`scwa-annual-reports-2020-2025.csv`, one row per year:

| Year | Report | Aquatic applications |
|---|---|---|
| 2020 | No-use letter | None. The letter states the Agency made no aquatic applications of algaecides or aquatic herbicides in 2020. |
| 2021 | No-use letter | None. Same statement for 2021. |
| 2022 | Annual self-monitoring report | One monitored glyphosate treatment, Horse Creek, 2022-09-29 to 2022-10-07. |
| 2023 | Annual self-monitoring report | One monitored glyphosate treatment, Ulatis Creek, 2023-09-27 to 2023-10-30. |
| 2024 | Annual self-monitoring report | One monitored glyphosate treatment, A-1 Channel, 2024-09-05 to 2024-09-27. |
| 2025 | Annual self-monitoring report | One monitored glyphosate treatment, A-1 Channel. Treatment dates are not stated; monitoring samples run 2025-11-11 to 2025-11-18. |

The reports are self-monitoring reports under the statewide aquatic pesticide NPDES permit (WQO 2013-0002-DWQ). The permit requires sampling of one application event per environmental setting per year, so each report describes **one monitored event**. They are not a complete list of the Agency's applications for the year. The Agency also said on 2026-12-23 that flood channel spraying is managed verbally with its contractor, without internal tracking.

The reports give no product name beyond "glyphosate-containing", and no amount, acreage or applicator.

## Prepared treatment rows (not loaded)

`scwa-treatment-events-2022-2025.csv`: 4 rows, one per monitored treatment, in `public.applications` column order plus `loc_quality`, the treatment window, date precision and waterbody.

- `lat`/`lon` is the report's background sample coordinate for that waterbody (`loc_quality = sample_point`). It marks the monitored reach, not a recorded application point.
- `date` is the treatment start date. 2025 has no date.
- `amount` and `acres` are blank because the reports give none.
- Confidence: medium that a glyphosate treatment of the named waterbody took place in the stated window; low for location precision; no amount.

## Monitoring samples (not applications)

`scwa-monitoring-samples-2022-2025.csv`: 20 water-quality samples, 5 per year (background, event, duplicate, blank, post), with glyphosate in micrograms per litre. These are **monitoring results, not applications**, and are kept out of spray totals. Blank samples have no coordinates.

Event and duplicate glyphosate results: 2022 Horse Creek ND (<5.0) / ND (<5.0); 2023 Ulatis Creek 41 / 30; 2024 A-1 Channel 160 / 160; 2025 A-1 Channel 380 / 380.

## PUR overlap check

Checked against `public.applications` (Pesticide Use Reporting) through `public.operator_names`, read-only.

- **Agency's own operator IDs:** SOLANO COUNTY WATER AGENCY is listed under 48204801140, 48224801140, 5720571213A and 5721571213A. They have 115 PUR rows: 2020 31, 2021 53, 2022 25, 2023 6, and none in 2024-2025. None has coordinates.
- **The no-use years are not contradicted:** the 2020 and 2021 letters concern aquatic applications only, and the Agency's PUR rows in those years are consistent with other, non-aquatic use.
- **Timing:** the Agency's PUR rows fall in Feb, Mar, Apr, Jun, Jul, Sep, Oct, Nov and Dec (2020); Jan-Jun, Aug, Sep, Nov and Dec (2021); Jan, Feb, Jul and Dec (2022); and Apr (2023). None fall in the Sep-Oct 2022 or Sep-Oct 2023 treatment windows.
- **Contractor reporting cannot be excluded.** Pesticide use is usually reported under the applicator's own operator ID. The Agency said applications are reported to DPR through PUR and that its contractor manages flood channel spraying. A contractor could have reported the 2022-2025 aquatic treatments under its own name, and the reports do not name the applicator.
- **Possible contractor:** Solano Irrigation District has unlocated non-agricultural PUR rows with glyphosate in Sep-Nov: 2023 5, 2024 4, 2025 3. It cannot be ruled out as the reporter, and it cannot be confirmed either. Its open request (sid-canal-herbicide) may settle this.
- **Nearby PUR rows** around the sample points are agricultural only.

**Decision:** do not load the 4 prepared rows now. They could double count PUR rows reported by a contractor, they have no amounts, and each report covers only one monitored event. Load them only if the overlap is ruled out, for example from the Solano Irrigation District's records or from contractor-level PUR detail. They would then go in through the existing `ingest_*` pattern with complete rows, followed by a map refresh by the maintainer of that step.

## Files

- `../normalize_scwa.py`: writes the CSVs and summary from the six PDFs.
- `scwa-annual-reports-2020-2025.csv`, `scwa-treatment-events-2022-2025.csv`, `scwa-monitoring-samples-2022-2025.csv`, `normalize_summary.json`.
