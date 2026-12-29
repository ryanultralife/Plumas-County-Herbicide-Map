# Water test results, not spraying

Public map extract of pesticide sample results. These are monitoring results, not
applications. They are not added to spray totals, record counts, or
`data/ingest_log.json`.

The extract is built from the same files and parsing as
`data/water-monitoring/load_water_monitoring.py` and from
`data/water-monitoring/followup_monitoring_results.csv.gz`.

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
