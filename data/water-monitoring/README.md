# Water monitoring results, not applications

These are **monitoring results, not applications**. They are stored in `staging.water_monitoring_results` and are kept out of spray totals, `public.applications`, `map_agg`, and `map_totals`.

The table is in `staging`. Row level security is on. `anon`, `authenticated`, and `public` have no grants.

`staging.sierra_valley_gmd_water_quality` is unchanged. It still holds the 2,643 Sierra Valley GMD results, and none of those values or well locations are copied here or committed.

`public._water` and `public._water_raw` are waterbody geometry, not monitoring results, so they were not reused.

## What is stored

Units are kept as reported. A non-detect stays a non-detect, with `numeric_value` null, even when the source wrote 0. A reported 0 with no not-detected flag is `reported_zero`, not a detection and not a non-detect. Percent recoveries are `percent_reported`.

Each row key is dataset, source path, and source line. Reloading uses `ON CONFLICT DO NOTHING`. Exact duplicate source lines are kept as separate source lines. They are not collapsed.

| Dataset | Source rows loaded | Notes |
|---|---:|---|
| cvrwqcb_pra279_passive | 40 | Includes trip blanks |
| cvrwqcb_pra279_wy2526_chemistry | 5,434 | All delivered chemistry rows, including QC, surrogates, and non-pesticide analytes. `record_class` and `analyte_group` separate them |
| eid_triennial_soc | 369 | All non-detect |
| nid_aquatic_pesticide | 317 | 84 rows have latitude 54°56'45". Decimal latitude is blank on those rows |
| north_tahoe_pud_source_water | 175 | Public water system sources, all non-detect |
| pcwa_pesticide_herbicide | 586 | All non-detect. Canal herbicide tables are applications and were not loaded |
| stpud_well_soc | 1,576 | Includes 49 exact duplicate source lines, kept |
| iowa_dnr_surface_water | 15,466 | Includes 40 exact duplicate source lines, kept |
| iowa_usgs_river | 23,597 | Includes 113 exact duplicate source lines and 825 percent rows, kept |
| ri_newport_wqp | 3,004 | Sediment, tissue, and water. 1,855 reported zeros with no detection condition. Includes 275 exact duplicate source lines, kept |
| tcpud_glyphosate | 17 | Earlier reference rows |
| ceden_plumas_pesticides | 6 | 4 Benner Creek herbicide rows and 2 paraquat rows |
| chester_pud_pesticides | 44 | Earlier reference rows |
| napa_ncfcwcd_receiving_water | 42 | Earlier reference rows |
| scwa_glyphosate_monitoring | 20 | Monitoring samples only. The SCWA application hold is unchanged |
| plumas_sdwis_pesticides | 319 | Pesticide and fumigant analytes only, from the Plumas SDWIS extract |

Total: 51,012 rows.

Iowa DNR and USGS Iowa share no location id, coordinate, or station name, so no cross-set rows were removed.

## Not loaded

- Sierra Valley GMD: left in `staging.sierra_valley_gmd_water_quality`.
- `ceden_herbicide_results.csv`: the same 4 Benner Creek rows already in `ceden_plumas_results.csv`.
- `data/water/ceden_pra633_benner_qa.csv`: the same Benner Creek hexazinone row.
- Dixie Fire draft results: metals, nutrients, PAHs, and PCBs. No pesticide analytes.
- CEDEN Plumas non-pesticide chemistry: 2,060 rows of field measurements, nutrients, and similar analytes.
- Plumas SDWIS non-pesticide analytes.
- NDEP water monitoring: one summary sentence, no numeric result.
- DPR GWPP well-kit analyte list: analytes, not results.
- County EDT files under `data/water/*.json`, `ceden_plumas.json`, `tahoe_pesticide_monitoring.json`, and `water_monitoring.json`: summaries, not result rows. The PCWA overlap with the Placer EDT summary could not be checked row by row.
- Minnesota Cedar River, Houston Buffalo Bayou, Iowa Cedar/Shellrock, Kansas WQP, and the Tennessee/Alabama/Santa Monica WQP files: catalogues or summaries only. No result rows are in the repository.
- Central Coast CEDEN: no result rows in the repository. The Central Coast request is still outstanding.
- MN MDA pesticide monitoring: no result rows in the repository. The Cedar River catalogue reports 0 MDA pesticide stations in that area.
- Alabama ACT: no monitoring result rows in the repository.
- PCWA canal herbicide tables: application records, not monitoring.

No large dataset was downloaded again.

## Load

```
python3 data/water-monitoring/load_water_monitoring.py --out /var/tmp/monitoring/sql
```

Apply `schema.sql`, then the generated batches. Do not commit the generated SQL or a new copy of the raw results.

## Questions for the source

1. Rhode Island WQP: 1,855 rows report 0 with no detection condition. Are those non-detects?
2. Nevada Irrigation District: 84 Sailors Ravine rows have latitude 54°56'45". What is the correct latitude?
3. Placer County Water Agency: do the treated-water pesticide results repeat the state drinking-water extract?
