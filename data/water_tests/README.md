# Water test results, not spraying

Public map extract of pesticide sample results. These are monitoring results, not
applications. They are not added to spray totals, record counts, or
`data/ingest_log.json`.

The extract is built from the same files and parsing as
`data/water-monitoring/load_water_monitoring.py`. It does not read
`staging.water_monitoring_results`.

Regenerate:

```
python3 data/water-monitoring/build_public_extract.py --out data/water_tests
```

Lab QC, surrogates/recoveries, and non-pesticide analytes are left out.
Sierra Valley GMD is excluded entirely. Non-detects stay not detected, never zero.
Units stay as reported.
