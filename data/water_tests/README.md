# Water test results, not spraying

Public map extract of pesticide sample results. These are monitoring results, not
applications. They are not added to spray totals or record counts. The California
extract is not written to `data/ingest_log.json`. Out-of-state water-test loads
may be logged as `water_tests` and do not count as applications.

The extract is built from the same files and parsing as
`data/water-monitoring/load_water_monitoring.py` and from
`data/water-monitoring/followup_monitoring_results.csv.gz`,
`data/water-monitoring/ca_coast_monitoring_results.csv.gz` and
`data/water-monitoring/indiana_monitoring_results.csv.gz`.

Regenerate:

```
python3 data/water-monitoring/build_public_extract.py --out data/water_tests
```

Lab QC, surrogates/recoveries, non-pesticide analytes, and negative values are left out.
Non-detects stay not detected, never zero. Units stay as reported.
State bounds are in `states.json`.
`preview.json` is a homepage extract of site points and counts, without sample
rows. The same build step writes it.
State pages show the extract in a separate "Water test results" section below the
spray map, with one line naming the area and years covered.

`ca.geojson` stores repeated dates, analytes, statuses, units and sample types as
indexes into `metadata.result_tables` to keep the file small; `js/water-tests.js`
restores them on load. Drinking-water system results for the Bay Area and Southern
California carry a seventh value: how many results that one result stands for.
The California and Indiana coverage and source notes are in `states.json`.
`in.geojson` shows one result per chemical per sample, preferring ng/L over ug/L unless the ng/L result is held, or is unquantified while ug/L detected the chemical.
