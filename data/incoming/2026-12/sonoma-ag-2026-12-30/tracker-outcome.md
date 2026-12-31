# Tracker outcome draft: Sonoma County request 26-1369

Tracker: `ca-sonoma-ag-pesticide-use-roster`.

The county files were compared with loaded state PUR for 2020-2025. The accepted 2026 permit reports were prepared as a new source, `cpra-sonoma-ag`: 64,674 rows and 2,404,337.56 lb of active ingredient, on section centroids, covering January 1 to November 24, 2026. They are not loaded yet.

Outside that total, 984 reports not yet accepted (12,737.67 lb) and 684 rejected reports with no accepted replacement (5,667.97 lb) are prepared for `staging.pending_applications`.

429 late-filed 2020-2024 lines are also prepared for `staging.pending_applications`. 363 other unmatched accepted lines from earlier years stay held because a Madera late-filing test did not pass.

Monthly summaries are prepared as a countywide summary outside map totals: 11,139 accepted rows, 90,815.58 lb, January through November 2026. The 1,031 monthly summaries that are not yet accepted are in no total.

35 reported amounts have their pounds withheld: 31 on accepted reports and 4 on rejected reports held outside the total. The log entry waits for the map rebuild.
