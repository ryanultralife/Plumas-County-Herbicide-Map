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

Total: 50,988 rows in these first datasets. The follow-up sets below add 149,345 rows.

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
- PCWA canal herbicide tables: application records, not monitoring.

## Follow-up monitoring sets

`followup_monitoring_results.csv.gz` holds 149,345 privacy-scrubbed pesticide sample results from nine more sets. `normalize_followup_monitoring.py` downloads and normalizes them, `followup_sources.json` lists the analyte rules, Iowa site ids and neutral site names, and `followup_monitoring_stats.json` has the counts for each set. `build_public_extract.py` reads the gzip file to regenerate the map layer.

| Dataset | Scope | Window | Full available size | Rows kept |
|---|---|---|---|---:|
| ca_central_coast_ceden | Pesticide analytes at CEDEN stations inside Regional Board 3, plus Region 3 station codes 302-317 | 2020-01-01 onward | 58,631 rows, 2001-2026 | 6,027 |
| mn_mda_pesticide_wqp | Minnesota Department of Agriculture pesticide monitoring in southern HUC4 basins 0704, 0708 and 0710 | 2025 season | 1,923,128 rows at 1,349 sites statewide; 131,382 in 2025 | 26,763 |
| mn_cedar_river_wqp | MDA, MPCA and USGS in Upper Cedar HUC 07080201 in Minnesota, plus one Dodge County MDA site on the Zumbro River | All years | 26,812 rows | 24,914 |
| tx_houston_buffalo_bayou_wqp | TCEQ and USGS stations inside the HCFCD Buffalo Bayou, Addicks and Barker watersheds, plus TCEQMAIN-11292 | All years | 29,097 rows in the search box plus 99 WQX3 rows | 7,273 |
| ia_cedar_shellrock_wqp | 73 WQP sites matched to the Cedar and Shell Rock River catalogue | 2010-01-01 onward | 76,681 rows plus 2,194 WQX3 rows | 16,640 |
| al_act_basin_wqp | Alabama-Coosa-Tallapoosa basin (HUC 0315) in Alabama | 2018-01-01 onward | 80,872 rows plus 328 WQX3 rows | 13,105 |
| ks_statewide_wqp | Statewide Kansas | 2020-01-01 onward | 1,117,230 rows at 3,015 sites plus 12,294 WQX3 rows | 32,227 |
| tn_al_tennessee_basin_wqp | Tennessee River basin HUC 0601-0603 in Tennessee and Alabama | 2018-01-01 onward | 160,306 rows at 916 sites plus 2,443 WQX3 rows | 17,158 |
| ca_santa_monica_bay_wqp | Santa Monica Bay box, lat 33.65-34.15, lon -118.98 to -118.30 | All years | 6,257 rows | 5,238 |

USGS results after 2024-03-11 come from the WQP WQX3 profile. QC, surrogates, non-pesticide analytes and unreported results are dropped before these counts. 2,997 Iowa rows already loaded and 2,631 MDA rows shared with the Cedar River set were removed. The legacy 21IOWA copies were dropped.

Each `result_key` is the dataset, a hash of the source result identity, and an occurrence number.

### Corrections

- Units: 1,350 detections had no result unit. Each takes the limit unit from the same row.
- Estimated values: `estimated_detect` is used only when the value is below the limit on the same row. 1,781 values the source marked estimated at or above that limit, or with no limit, are stored as `detect` with `source_estimated` in `qa_note` and shown as "detected, estimated value".
- 93 negative CEDEN values in the Santa Monica Bay set are CEDEN non-detect placeholders. They are stored as `non_detect` with `ND`.
- 178 CEDEN matrix-spike rows and 6 CEDEN replicate rows were removed as QC.
- Media: 761 USGS rows coded Water with a Bed Sediment fraction are sediment. Rainwater, well water and spring water are labeled as such.

### Held off the map

These rows stay in the file with `hold=` in `qa_note` and are not shown.

| Reason | Rows |
|---|---:|
| Suspected miscoded non-detects (Prairie Band Potawatomi Nation 1,277, Missouri DNR 9) | 1,286 |
| Wastewater influent or effluent (454) and septic-system samples (4) | 458 |
| TCEQ rows with medium "Other" and no source detail | 97 |
| Leachate and elutriation extracts | 14 |
| KDHE detection reported in mg/L, likely a unit mix-up | 1 |
| Implausible ADEM azinphos-methyl value | 1 |

### Privacy

Private wells and wells of unknown use (181 wells) are rounded to 2 decimal degrees, named "Groundwater well", and given opaque station and sample ids. Known monitoring wells in the Minnesota County Well Index keep their coordinates and are labeled by number. Site names that could identify a person were replaced with neutral labels. Free-text descriptions and comments are not stored.

## Bay Area and Southern California sets

`ca_coast_monitoring_results.csv.gz` holds 61,898 pesticide sample results from California. `normalize_ca_coast_monitoring.py` downloads and normalizes them, `ca_coast_sources.json` lists the extra CEDEN analytes, the drinking-water analyte names and the water systems shown under a neutral name, and `ca_coast_monitoring_stats.json` has the counts for each set.

Sources: the CEDEN chemistry export of 2026-12-15 (https://data.ca.gov/dataset/surface-water-chemistry-results), the Department of Pesticide Regulation SURF Excel files released in May 2026 (https://www.cdpr.ca.gov/environmental-monitoring/surface-water/), the State Water Board drinking-water results SDWIS4 and SDWIS5 (https://www.waterboards.ca.gov/drinking_water/certlic/drinkingwater/EDTlibrary.html), and the State Water Board drinking-water system service-area boundaries. These sources are public domain or carry no restrictions on public use.

| Dataset | Sites shown | Rows | Rows shown | Dates |
|---|---:|---:|---:|---|
| ca_r2_ceden | 31 | 643 | 632 | 2020-07-15 to 2025-07-22 |
| ca_r2_surf | 9 | 6,178 | 6,178 | 2020-01-16 to 2024-08-01 |
| ca_r4_ceden | 47 | 13,619 | 13,613 | 2020-03-16 to 2025-06-03 |
| ca_r4_surf | 10 | 5,446 | 5,446 | 2020-03-11 to 2024-08-14 |
| ca_r8_ceden | 27 | 832 | 789 | 2020-06-09 to 2026-06-04 |
| ca_r8_surf | 5 | 9,823 | 9,823 | 2020-01-06 to 2025-08-19 |
| ca_r9_ceden | 166 | 7,502 | 7,002 | 2020-02-04 to 2025-12-23 |
| ca_r9_surf | 13 | 8,323 | 8,313 | 2020-03-10 to 2024-08-13 |
| ca_dpr_study172_surf | 13 | 148 | 148 | 1999-05-01 to 2000-04-27 |
| ca_bay_socal_sdwis | 571 | 9,384 | 9,384 | 2025-01-03 to 2026-11-19 |

Surface water and sediment cover 2020-01-01 onward inside Regional Water Board regions 2, 4, 8 and 9, plus CEDEN stations whose codes belong to those regions. CEDEN uses the follow-up pesticide list plus 73 more pesticides and breakdown products. SURF contributes DPR, USGS and USEPA rows only. DPR study 172 is SURF study code 468 in the current 1950-2009 file.

Drinking water covers active community water systems and active facilities in the nine Bay Area counties and Los Angeles, Orange, Ventura, San Diego, Riverside and San Bernardino counties, from 2025-01-01. It includes 41 analytes: herbicides and their breakdown products, plus the fumigants DBCP and ethylene dibromide. One result per system and analyte is kept: the highest detection, otherwise the latest non-detect. `results_in_window` in `qa_note` records how many results it stands for. Each system is placed at the center of its mapped service area. All values are in ug/L. Of the 44 detections, 38 come from untreated wells or source-water intakes, 4 from monitoring sites, and 2 from points where treatment is not stated.

### Handling

- SURF stores non-detects as 0 and marks trace detections with the trace flag `t` and a stored 0. The SURF About document does not define either. Matching SURF's CEDEN copies to CEDEN and its USGS rows to the Water Quality Portal confirms both readings. Trace detections are `estimated_detect` with no value.
- 70 Calleguas Creek total-chlordane sums of 0, which the source describes as sums of detected data only, are non-detects.
- CEDEN runoff samples are labeled as runoff.
- Units stay as reported. SURF reports water and sediment in ppb; matched SURF and CEDEN values agree after converting ng/L to ppb.
- Excluded: 5,417 CEDEN QC rows, 137 rejected CEDEN records, 5 unreported CEDEN results and 82 SURF non-pesticide results, including dissolved copper.
- 84,978 SURF rows copied from CEDEN were skipped. About 63,800 of them are not in the current CEDEN export, mostly Orange, Ventura and Riverside County stormwater monitoring, and are left out. 9 results already in `ca_santa_monica_bay_wqp` were removed. 22 DPR results share a place, day and analyte with CEDEN but have different values, so both are kept.
- 23 community water systems with no mapped service area, mostly wholesale suppliers, are left out.
- 27 small community water systems whose names may identify a person or a short residential street are shown as "Small community water system, <County> County". Free-text comments, lab names and sampling-point names are not stored.

### Held off the map

| Reason | Rows |
|---|---:|
| Sample type not recorded or unknown | 301 |
| Placeholder coordinates at 33, -117 for six San Diego area sites | 209 |
| Suspected miscoded non-detects: 43 Southern California Bight 2023 sediment zeros, 11 San Mateo County 2022 water results stored as 0, and 1 detection below its detection limit | 55 |
| Ethion detections in ng/L with reporting limits that look like ug/L | 5 |

## Indiana set

`indiana_monitoring_results.csv.gz` holds 27,480 surface-water pesticide sample results from the Indiana Department of Environmental Management (IDEM). `normalize_indiana_monitoring.py` downloads and normalizes them from the Water Quality Portal (organization `INSTOR_WQX`), and `indiana_monitoring_stats.json` has the counts. The portal's data is listed as public domain. No Indiana rows were in the table before this set.

| Dataset | Sites shown | Rows | Rows shown | Dates |
|---|---:|---:|---:|---|
| in_idem_fixed_station_wqp | 38 | 27,480 | 26,042 | 2024-01-03 to 2026-05-26 |

The set covers the 2024, 2025 and 2026 Fixed Station Monitoring projects, which test pesticides at about 40 sites across Indiana. It includes 35 pesticides and breakdown products. Desethylatrazine is fetched by name because the portal files it outside the pesticide type. Site names come from IDEM's location descriptions followed by the station code.

### Handling

- IDEM records every unquantified result as "Present Below Quantification Limit" with no value. It has used only this condition since at least 2010, and nearly all field blanks carry it, so these 22,787 results are treated as non-detects. The source condition stays in `qualifier`.
- Values flagged J above their detection limit are shown as estimated detections.
- 1,375 times a chemical was measured twice in one sample: atrazine, simazine, desethylatrazine and deisopropylatrazine in ug/L and in ng/L. IDEM's monitoring plan lists these under two lab methods, EPA 525.3 and the more sensitive EPA 540. Both results stay in the table. The public map shows one per chemical per sample: the ng/L result, or the ug/L result when the ng/L result is held or when the ng/L result is unquantified and the ug/L result is a detection. This leaves 1,365 results off the map (1,363 ug/L and 2 ng/L) and uses the ug/L fallback 10 times. The rule applies only to this dataset, in `indiana_one_per_sample` in `build_public_extract.py`.
- The Indiana page and its popups say that Indiana reports results it could not measure as below the quantification limit and that they are shown as not detected.
- Excluded: 13,142 QC rows. Left out of scope: 4,118 fish-tissue results and 19,404 results from the 2024 Blue River and Indian Creek special project and the 2025 Marion County Public Health Department project, to keep the set near 30,000 rows. 2,248 results from three Lake Michigan water-utility intake sites are also left out, in line with not publishing intake locations.

### Held off the map

| Reason | Rows |
|---|---:|
| ng/L results whose detection limit is 100 times or more the usual 4 ng/L; where the same sample has a ug/L detection, these are about 8 to 6,000 times higher | 28 |
| The ug/L panel of one 2025-08-27 sample that reads about 10 ug/L for nearly every chemical, including banned insecticides, while its ng/L panel is ordinary | 26 |
| Detections matched by contaminated field blanks: 12 endrin and DDT results from 2024-11-14 to 2024-11-18, and 7 ng/L results from 2024-05-22 | 19 |

## Sites on a state line

Each site stays with the state that contains its coordinates. Within 150 m of another state's boundary, a site sampled by that neighboring state's agency is left off the map, and a site sampled by the state's own agency stays with a note that it is near the state line. This leaves off one Missouri Department of Natural Resources fish-tissue site on the Missouri River (11 results) and adds the note to one Tennessee site on the South Fork Holston River and three Indiana sites on the Illinois and Ohio lines. Fish tissue remains in scope, as it is in the Rhode Island, California, Tennessee and Alabama extracts.

## Load

```
python3 data/water-monitoring/load_water_monitoring.py --out <output-directory>
```

Apply `schema.sql`, then the generated batches. Do not commit the generated SQL or a new copy of the raw results.

The public map layer is a separate extract. After new results are loaded to staging, regenerate it with:

```
python3 data/water-monitoring/build_public_extract.py --out data/water_tests
```

That script writes the public GeoJSON under `data/water_tests/`, a homepage `preview.json` of site points and counts, and the accounting summary to `data/water-monitoring/public_extract_summary.json`. Non-pesticide exclusions are listed in `data/water-monitoring/non_pesticide_analytes.json`.

## Questions for the source

Tracker id: `nid`.

Documents: `2021_AquaticPesticideMonitoringResults.pdf`, `2022_AquaticPesticideMonitoringResults.pdf`, `2023_AquaticPesticideMonitoringResults.pdf`, `2024_AquaticPesticideMonitoringResults.pdf`, and `2025_AquaticPesticideMonitoringResults.pdf`.

Records: 84 rows with sample dates from 2021-05-10 through 2025-09-04. Columns `Sample #`, `Date`, `Water Body`, `Location`, `Latitude`, and `Longitude`. 82 rows are Sailors Ravine or Sailor's Ravine. 2 rows are labeled Squirrel Creek, sample ids `10472-052324-P` and `10472-052725-P`. Those rows have `Latitude` `54°56'45"` and `Longitude` `121°10'00"`. The 2020 report gives Sailors Ravine `Latitude` `38°56'13"` and `Longitude` `121°10'27"`. The 54° value is printed in the source PDFs. It is not a parsing error.

Question: What is the correct latitude for these 84 rows?

Tracker id: `ks-kdhe-herbicide-records`. 240 KDHE rows on the Water Quality Portal (organization 21KAN001_WQX) since 2020 report pesticide results in mg/L with the same magnitudes as the ug/L rows. Is the unit ug/L?

Tracker id: `al-adem-pesticide-monitoring-permits`. ADEM station 21AWIC-1140 reports azinphos-methyl at 27.185 ug/L on 2023-07-18. Is that value and unit correct?

Tracker id: `tx-tceq-herbicide-records`. 97 TCEQ rows in the Houston Ship Channel area have medium "Other". What medium was sampled?

Tracker id: `central-coast-rwqcb-pesticide-monitoring`. Four CEDEN samples with lab ids ending in -MS1 are flagged as ordinary samples but look like matrix spikes. Should they be marked QC?
