# Central Valley Water Board (Region 5) PRA 279 follow-up: Irrigated Lands chemistry, WY 2025 Q4 to WY 2026 Q3

Delivery of 2026-12-15 from the Rancho Cordova office, a follow-up to PRA 279. The office said that the
Irrigated Lands Regulatory Program surface water data in CEDEN run through WY 2025 Q3 (2025-06-25) and
attached the four later quarterly chemistry submittals and the 2025 Annual Monitoring Report. The data are
Sacramento Valley Water Quality Coalition surface-water monitoring (grab samples), not the Forest
Activities Program sampling normalized in `../cvrwqcb-pra279/` (PR #118).

**Nothing is loaded.** No database change and no map change. The raw workbooks and the report PDF are not
committed. Workbook metadata (which names an author) is not read into any output.

| File | Contents |
|---|---|
| `normalize_cvrwqcb_pra279_wy2526.py` | Reads the raw delivery (not committed) and writes the files below |
| `cvrwqcb-pra279-wy2526-chemistry.csv` | 5,434 rows, one row per delivered chemistry result, all four workbooks |
| `cvrwqcb-pra279-wy2526-stations.csv` | 17 monitoring stations with coordinates and the site names from the annual report |
| `normalize_summary.json` | Row counts, analyte groups and the annual-report cross-check from the last run |

## Sources and layout

| Quarter | Workbook | Layout | Rows |
|---|---|---|---:|
| WY25 Q4 | WY 2025 Qtr 4 Chemistry Submittal.XLS | CEDEN-style sheets Locations, ChemResults, LabBatch | 2,152 |
| WY26 Q1 | WY 2026 Qtr 1 Chemistry Submittal.xlsx | same | 492 |
| WY26 Q2 | WY 2026 Qtr 2 Chemistry Submittal.xlsx | same | 1,320 |
| WY26 Q3 | WY 2026 Qtr 3 Chemistry Submittal.xlsx | CEDEN_Chemistry format 2.0, no header row, no Locations sheet | 1,470 |

Every delivered row is kept (5,434 parsed, 5,434 kept, 0 excluded). Non-detects, DNQ values, QA codes and
lab comments are kept as delivered. The CEDEN placeholder -88 in MDL/RL is written as blank.

The Q3 sheet has no header row. Its columns were mapped by comparing values with the named columns of the
earlier quarters (station, project, lab sample id, sample date and time, agency, sample type, matrix,
lab batch, lab agency, analysis date, method, analyte, fraction, dilution, analyte type TRG/SUR/IS, result,
unit, detected Y/N, MDL, RL, QA code). Q3 has no result qualifier column, so `result_qualifier` is derived:
`ND` when Detected = N, `DNQ` when the QA codes include DNQ, otherwise `=`. Q3 pyrethroid results are in
ng/L; the earlier quarters report them in ug/L. Units are kept as delivered.

## Row classes

`record_class` separates monitoring-site results from QC:

| record_class | WY25 Q4 | WY26 Q1 | WY26 Q2 | WY26 Q3 | Total |
|---|---:|---:|---:|---:|---:|
| environmental (grab, first replicate) | 666 | 80 | 264 | 310 | 1,320 |
| field_duplicate | 124 | 47 | 114 | 86 | 371 |
| field_blank | 124 | 47 | 113 | 83 | 367 |
| matrix_spike (on a coalition sample) | 252 | 72 | 146 | 166 | 636 |
| lab_duplicate | 16 | 8 | 22 | 6 | 52 |
| lab_qc (station LABQA: lab blanks, control spikes, filter blanks, reference material) | 636 | 160 | 402 | 493 | 1,691 |
| qc_unassigned_station (station 000NONPJ) | 334 | 78 | 259 | 326 | 997 |
| **Total** | **2,152** | **492** | **1,320** | **1,470** | **5,434** |

In the first three workbooks a field duplicate is a Grab row with Replicate = 2 (sample id ending WE2); a
lab duplicate is a Grab row with LabReplicate = 2. In Q3 the sample type says FieldDuplicate or
LabDuplicate directly.

Station `000NONPJ` rows have no station assigned. Where their lab sample id matches a coalition sample
(for example the unspiked parent result printed beside its matrix spike), they repeat that sample's
result, so they are not counted as site results. Others are batch matrix spikes with the placeholder
date 01/Jan/1950 (34 rows, `sample_date` left blank and noted). Use `record_class` = `environmental`
(plus `field_duplicate` if wanted) for site results.

## Dates

Monitoring-site sample dates run from 2025-07-29 to 2026-06-24:

| Quarter | Site sample dates |
|---|---|
| WY25 Q4 | 2025-07-29 to 2025-09-10 |
| WY26 Q1 | 2025-10-27 to 2025-12-30 |
| WY26 Q2 | 2026-01-26 to 2026-03-25 |
| WY26 Q3 | 2026-04-20 to 2026-06-24 |

Eight lab QC rows for E. coli reference material and blanks carry the date 2025-04-06 as delivered; they are
kept and noted in `sample_date_note`.

## Analytes

The workbooks hold the full monitoring suite, not only herbicides: 24 herbicide analytes, 29 insecticides,
4 fungicides, surrogates, and conventional parameters (nutrients, organic carbon, solids, turbidity,
E. coli, hardness, copper). `analyte_group` labels each row. Glyphosate, triclopyr, clopyralid, imazapyr and
aminopyralid are not analyzed in any quarter.

Herbicides analyzed: 2,4-D, 2,4-DB, 2,4,5-T, 2,4,5-TP, acifluorfen, bentazon, dacthal, dicamba,
dichloroprop, 2,2-dichloropropionic acid, dinoseb, diquat, diuron, ethalfluralin, hexazinone, metolachlor,
metribuzin, oxyfluorfen, paraquat, pendimethalin, pentachlorophenol, picloram, prometryn, trifluralin.
The herbicide list changes by quarter: WY26 Q2 has the widest list, including 2,4,5-T and 2,4,5-TP.

Herbicide detections in environmental and field-duplicate rows (12 rows):

| Quarter | Site | Date | Sample | Herbicide | Result (ug/L) |
|---|---|---|---|---|---|
| WY25 Q4 | UCBRD | 2025-07-30 | environmental | 2,4-D | 0.82 (QA D,DG) |
| WY25 Q4 | UCBRD | 2025-07-30 | field duplicate | 2,4-D | 0.84 (QA LB) |
| WY25 Q4 | SSKNK | 2025-08-13 | environmental | 2,4-D | 0.11 |
| WY25 Q4 | SSKNK | 2025-08-13 | field duplicate | 2,4-D | 0.12 |
| WY26 Q1 | COLDR | 2025-12-29 | environmental | pendimethalin | 0.13 |
| WY26 Q1 | COLDR | 2025-12-29 | field duplicate | pendimethalin | 0.12 |
| WY26 Q1 | COLDR | 2025-12-29 | environmental | oxyfluorfen | 0.121 |
| WY26 Q1 | COLDR | 2025-12-29 | field duplicate | oxyfluorfen | 0.282 (QA FDP) |
| WY26 Q2 | COLDR | 2026-02-11 | environmental | oxyfluorfen | DNQ 0.0694 |
| WY26 Q3 | PSLCD | 2026-05-27 | environmental | metolachlor | 0.099 |
| WY26 Q3 | COLDR | 2026-05-27 | environmental | metribuzin | -0.02, flagged detected (see anomalies) |
| WY26 Q3 | COLDR | 2026-05-27 | field duplicate | metribuzin | DNQ 0.019 |

All other environmental and field-duplicate herbicide results are non-detects. Hexazinone was analyzed
only in WY26 Q2 (3 environmental or field-duplicate rows), all non-detect; it was detected only in matrix
spikes.

## Stations and coordinates

17 stations. The Locations sheets of WY25 Q4, WY26 Q1 and WY26 Q2 give NAD83 GPS coordinates, consistent
across quarters for every station. Q3 has no Locations sheet, so its 651 station rows take the coordinates
of the same station from the earlier Locations sheets (`location_status` =
`coordinates_from_earlier_quarter_locations_sheet`). All 2,746 rows at monitoring stations, including
field blanks and matrix spikes, have coordinates. The 2,688 QC rows (LABQA, 000NONPJ) have none.

WY25 Q4 uses station code `504XPNC32BL` for Pine Creek at Boat Launch (PNCBL); Q3 uses `504XPNCBL`.
`station_code_canonical` maps both to `504XPNCBL`.

The stations file compares the Locations sheet coordinates with Table 3 of the 2025 Annual Monitoring
Report and adds the site names from that table. 14 stations match. Two stations, PCULB (512XPCULB) and
NRTCN (514XNRTCN), are not in the 2025 report's site table, so they have no site name here. **Pine Creek
(PNCBL) does not match:** the Locations sheet gives 39.74502, -121.95595 and the report gives 39.75338,
-121.97124, about 1.6 km apart. The Locations sheet point is kept and the difference is noted in `qc_note`.

## Overlap with PR #118

None. PR #118 holds 40 passive-sampler (Chemcatcher) results from three forest sampling events in
June 2021, March-April 2022 and October-November 2022, for clopyralid, hexazinone, imazapyr, oxyfluorfen
and triclopyr. This delivery holds grab-sample results from July 2025 to June 2026 at Irrigated Lands
monitoring stations. The dates, methods and sites do not overlap; the nearest #118 site with coordinates
is about 12 km from any station here. Only hexazinone and oxyfluorfen appear in both, and they are not
comparable because passive-sampler results are not stream concentrations.

The earlier CEDEN Plumas export in `data/incoming/2026-10/cvrwqcb-r5/` shares no station with this
delivery.

## What the 2025 Annual Monitoring Report adds

The report covers October 2024 to September 2025, so only its last quarter overlaps this delivery
(WY25 Q4). It adds:

- Site names, subwatersheds and site categories (Representative, Integration, Special Project) for 15 of
  the 17 stations (Table 3), and site descriptions.
- An independent check: Table 14 lists every pesticide detected in the water column during the
  monitoring year. Its 24 rows dated July to September 2025 all match WY25 Q4 environmental and
  field-duplicate detections in site, date, analyte, duplicate status, qualifier and value (pyrethroids
  compared after converting ug/L to ng/L). The script repeats this check when the PDF is present.
- Context: pyrethroid trigger-limit exceedances (Table 15), for example at PNCBL and LSNKR on
  2025-09-10.

The report gives no station results for WY26, and it is not committed.

## Anomalies

- Q3 is in a different format (no header, no Locations, ng/L for pyrethroids, no result qualifier column).
- WY25 Q4 Pine Creek station code `504XPNC32BL` differs from `504XPNCBL` in Q3.
- Pine Creek coordinates differ by about 1.6 km between the Locations sheet and the annual report.
- Q3 COLDR 2026-05-27 metribuzin grab result is -0.02 ug/L but flagged detected (Detected = Y). It is kept
  as delivered and flagged in `qc_note`. The field duplicate is DNQ 0.019 ug/L.
- Field-blank detections: WY25 Q4 bifenthrin DNQ 0.00025 ug/L (FRSHC); Q3 permethrin DNQ 1.5 ng/L (PNCBL),
  tebuconazole DNQ 0.0021 ug/L and imidacloprid DNQ 0.00096 ug/L (COLDR), ethalfluralin DNQ 0.0078 ug/L
  (SSKNK), plus some conventional parameters. These are flagged IP/IPF or EUM in the delivery.
- WY25 Q4 lab blank paraquat DNQ 1.85 ug/L (QA J,LC).
- WY26 Q2 repeats four E. coli lab QC rows that differ only in project code; they are kept and noted.
- 34 batch QC rows carry the placeholder date 01/Jan/1950.

## Confidence

High for the values, qualifiers and coordinates: they are copied directly from machine-readable
workbooks, nothing is transcribed, and every WY25 Q4 pesticide detection matches the annual report.
Medium for the derived fields in Q3 (column mapping without a header, and the derived result qualifier)
and for the record classes, which are inferred from sample type, replicate numbers and station codes.

## Load

Nothing is loaded. No loader reads this folder yet. These are water-monitoring results, not application
records, so they would not change `map_agg`.

Reproduce (from the repo root):
`python3 data/incoming/2026-12/cvrwqcb-pra279-wy2526/normalize_cvrwqcb_pra279_wy2526.py <delivery folder>`
(needs pandas, xlrd for the .XLS file, and pdftotext for the report cross-check).
