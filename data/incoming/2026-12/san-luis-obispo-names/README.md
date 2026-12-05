# San Luis Obispo operator names, loaded 2026-12-04

Roster: `data/incoming/2026-12/san-luis-obispo-2021-2026.csv` (from the county's
2026-12-04 records reply; see `data/incoming/2026-12/san-luis-obispo/README.md`).
1,663 permits staged (one placeholder record skipped). Coverage of the county's
reports: Q4 2021, Q4 2022, Q4 2023, Q4 2024, Q4 2025 and Q3 2026. 2020 is not
available under the county's 5-year retention; older years are on DPR's CalPIP.

Reproducer: `names_from_slo_roster.sql` (insert-only, source `cac-slo-2021-2026`).

- 2,926 operator IDs in public.applications match a roster permit (723,840 rows).
- 456 already had a name and kept it (200 of those spell the name differently
  from the SLO roster; not changed).
- 2,470 IDs got a name (operator_names 78,904 -> 81,374), covering 340,209 rows.
  Most are in San Luis Obispo (307,824 rows with home-county prefix 40); the rest are
  SLO-permitted operators reporting in Santa Barbara, Ventura, Los Angeles, Kern and others.

Mapped applications with a named operator:
- San Luis Obispo: 86,558 of 403,592 (21.4%) -> 402,245 (99.7%)
- Statewide: 14,193,446 -> 14,523,731 of 16,559,248 (85.7% -> 87.7%)

Names only; no map rows change, so CELLS_KEY is not bumped.
