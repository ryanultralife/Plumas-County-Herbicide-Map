# Water monitoring results, not applications

These are **monitoring results, not applications**. They are stored in `staging.water_monitoring_results` and are kept out of spray totals, `public.applications`, `map_agg`, and `map_totals`.

The table is in `staging`. Row level security is on. `anon`, `authenticated`, and `public` have no grants.

`staging.sierra_valley_gmd_water_quality` is unchanged. It still holds the 2,643 Sierra Valley GMD results, and none of those values or well locations are copied here or committed.

`public._water` and `public._water_raw` are waterbody geometry, not monitoring results, so they were not reused.

## What is stored

Units are kept as reported. A non-detect stays a non-detect, with `numeric_value` null, even when the source wrote 0.

Each row key is dataset, source path, and source line. Reloading uses `ON CONFLICT DO NOTHING`.

| Dataset | Rows loaded | Notes |
|---|---:|---|
| cvrwqcb_pra279_passive | 40 | 25 field samples and 15 trip blanks |
| cvrwqcb_pra279_wy2526_chemistry | 5,432 | Delivered chemistry, including QC, surrogates, and non-pesticide analytes. 2 repeated lab QC E. coli rows removed |
| eid_triennial_soc | 369 | All non-detect |
| nid_aquatic_pesticide | 317 | 84 rows have latitude 54°56'45" in the source PDFs. Decimal latitude is blank on those rows |
| north_tahoe_pud_source_water | 175 | Public water system sources, all non-detect |
| pcwa_pesticide_herbicide | 586 | All non-detect. Canal herbicide tables are applications and were not loaded |
| stpud_well_soc | 1,554 | 22 rows from a duplicate Bakersfield PDF removed. 61 rows reassigned to the well named on the lab page |
| iowa_dnr_surface_water | 15,466 | 40 normalized duplicate lines are distinct activity ids |
| iowa_usgs_river | 23,597 | 113 normalized duplicate lines are distinct activity ids, including field replicates. 825 percent rows are surrogates |
| ri_newport_wqp | 3,004 | Sediment 1,887, tissue 995, water 122. 275 normalized duplicate lines are distinct activities or tissue samples |
| tcpud_glyphosate | 17 | Earlier reference rows |
| ceden_plumas_pesticides | 6 | 4 Benner Creek herbicide rows and 2 paraquat rows |
| chester_pud_pesticides | 44 | Earlier reference rows |
| napa_ncfcwcd_receiving_water | 42 | Earlier reference rows |
| scwa_glyphosate_monitoring | 20 | 12 field samples, 4 blanks, 4 duplicates. The SCWA application hold is unchanged |
| plumas_sdwis_pesticides | 319 | Pesticide and fumigant analytes only, from the Plumas SDWIS extract |

Total: 50,988 rows.

## Sample results, QC, surrogates, and non-pesticide analytes

| Kind | Rows |
|---|---:|
| Pesticide sample results | 45,113 |
| QC, including blanks, duplicates, spikes, lab QC, and USGS field replicates | 3,771 |
| Surrogates and percent recoveries | 1,590 |
| Non-pesticide environmental analytes | 514 |
| **Total** | **50,988** |

Pesticide sample results include Rhode Island sediment and tissue rows, not only water. QC includes chemistry QC rows for non-pesticide analytes. Field duplicates are counted as QC.

## Reported zeros

The original Water Quality Portal result files were checked, including `ResultCommentText`, `ResultLaboratoryCommentText`, `MeasureQualifierCode`, and organization.

- Rhode Island EMAP (`EMAP_CS_WQX`, `EMAP_CS`): 1,770 rows report 0 with no detection condition. The result comment says the concentration was undetectable and the value was set to 0, or that the result is below the MDL and not detectable. These are stored as `non_detect`.
- USGS Iowa (`USGS-IA`): 178 rows report 0 with no detection condition. The laboratory comment says below the detection level. These are stored as `non_detect`.
- USGS Massachusetts (`USGS-MA`) in the Rhode Island file: 85 rows report 0 with no detection condition, and the comment, qualifier, and detection-limit fields are blank. These stay `reported_zero`.
- No other loaded set has a reported 0 that was left as a detection.

The earlier README count of 2,244 Rhode Island detections counted those zeros. That count came from the harvest script, which treated a numeric value as a detection unless the detection condition said not detected.

## Duplicate lines

The normalized WQP files dropped `ActivityIdentifier`, sample time, tissue, and comments. The original result files have no fully identical rows.

- Iowa DNR: 40 normalized duplicate lines are distinct `ActivityIdentifier` values, often at different sample times. Kept.
- Iowa USGS: 113 normalized duplicate lines are distinct `ActivityIdentifier` values, including field replicates. Kept.
- Rhode Island: 275 normalized duplicate lines are distinct activities or distinct tissue samples. Kept.
- STPUD: 49 exact duplicate lines were not replicates. A split or continued well header made the extractor keep the previous well name, so another well's results were stored under Helen Ave Well 02, Bayview Well, or College Well. 61 rows were reassigned: 21 to South Upper Truckee Well 03, 21 to Blackrock Well 02, and 19 to Helen Ave Well 02. No row was dropped for that reason.
- STPUD: 22 rows came from `Source Quality - SOC Asbestos 524 TCDD Br F  Bakersfield  2024-07-16 (2).pdf`, which has the same extracted text as the file without `(2)`. Those 22 copies were removed.
- CVRWQCB WY2526: the Q2 workbook repeats two lab QC E. coli rows with the same sample id. The second copies, source lines 2759 and 2760, were removed.

Iowa DNR and USGS Iowa share no location id, coordinate, or station name.

## PCWA and the EDT extract

No EDT result rows were loaded into this table. `data/water/placer.json` is a county summary, not result rows. There is no row overlap to remove here. The PCWA pesticide/herbicide file has 586 rows, all non-detect.

## Not loaded

- Sierra Valley GMD: left in `staging.sierra_valley_gmd_water_quality`.
- `ceden_herbicide_results.csv`: the same 4 Benner Creek rows already in `ceden_plumas_results.csv`.
- `data/water/ceden_pra633_benner_qa.csv`: the same Benner Creek hexazinone row.
- Dixie Fire draft results: metals, nutrients, PAHs, and PCBs. No pesticide analytes.
- CEDEN Plumas non-pesticide chemistry: 2,060 rows of field measurements, nutrients, and similar analytes.
- Plumas SDWIS non-pesticide analytes.
- NDEP water monitoring: one summary sentence, no numeric result.
- DPR GWPP well-kit analyte list: analytes, not results.
- County EDT files under `data/water/*.json`, `ceden_plumas.json`, `tahoe_pesticide_monitoring.json`, and `water_monitoring.json`: summaries, not result rows.
- Minnesota Cedar River, Houston Buffalo Bayou, Iowa Cedar/Shellrock, Kansas WQP, and the Tennessee/Alabama/Santa Monica WQP files: catalogues or summaries only.
- Central Coast CEDEN: no result rows in the repository.
- MN MDA pesticide monitoring: no result rows in the repository.
- Alabama ACT: no monitoring result rows in the repository.
- PCWA canal herbicide tables: application records, not monitoring.

## Load

```
python3 data/water-monitoring/load_water_monitoring.py --out <output-directory>
```

Apply `schema.sql`, then the generated batches. Do not commit the generated SQL or a new copy of the raw results.

The public map layer is a separate extract. After new results are loaded to staging, regenerate it with:

```
python3 data/water-monitoring/build_public_extract.py --out data/water_tests
```

That script writes the public GeoJSON under `data/water_tests/` and the accounting summary to `data/water-monitoring/public_extract_summary.json`. Non-pesticide exclusions are listed in `data/water-monitoring/non_pesticide_analytes.json`.

## Questions for the source

Tracker id: `nid`.

Documents: `2021_AquaticPesticideMonitoringResults.pdf`, `2022_AquaticPesticideMonitoringResults.pdf`, `2023_AquaticPesticideMonitoringResults.pdf`, `2024_AquaticPesticideMonitoringResults.pdf`, and `2025_AquaticPesticideMonitoringResults.pdf`.

Records: 84 rows with sample dates from 2021-05-10 through 2025-09-04. Columns `Sample #`, `Date`, `Water Body`, `Location`, `Latitude`, and `Longitude`. 82 rows are Sailors Ravine or Sailor's Ravine. 2 rows are labeled Squirrel Creek, sample ids `10472-052324-P` and `10472-052725-P`. Those rows have `Latitude` `54°56'45"` and `Longitude` `121°10'00"`. The 2020 report gives Sailors Ravine `Latitude` `38°56'13"` and `Longitude` `121°10'27"`. The 54° value is printed in the source PDFs. It is not a parsing error.

Question: What is the correct latitude for these 84 rows?
