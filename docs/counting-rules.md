# Counting rules

Count applications by distinct application. Never count by map section, work area, town row, polygon part, or map cell.

A record that covers several places is still one application, notification, or permit. Draw it in every place it belongs. Do not add those places into the application total.

## Current rules

- Oregon ODF FERNS: count distinct `raw_props.noap_id`. Each staged row is one work area. One notification can cover many work areas.
- Washington DNR forest practices: count distinct `raw_props.FP_ID`. Each staged row is one PLSS section polygon. One application can cover many sections.
- Vermont VAAFM right-of-way permits: count distinct `raw_props.permit_no`. Each staged row is one permit-town pair. One permit can cover many towns.
- California `public.applications`: one row is one application (`app_id` is unique). `public.map_totals()` sums mapped application rows, not USGS estimates.
- California PUR pounds: one application row stores the sum of every active-ingredient weight on that application (`lbs_chm_used`). The named ingredient is the heaviest one, and that name sets the chemical class. A known ingredient with no weight keeps its name and leaves the amount blank. Adjuvant-only rows stay blank. Product weight is never used. County reports converted with a CDPR rate use the same all-ingredient sum. Other sources keep the active-ingredient amounts they reported.
- USGS figures are county pesticide-use estimates in pounds. Keep them out of application counts.
- The temporary Madera County 2026 pesticide-use summary is outside map totals. Its headline counts only accepted, individually reported uses. Accepted monthly summaries are shown separately and are not in that headline.
- The temporary Sonoma County 2026 pesticide-use summary is outside map totals. Its headline counts only reports the county has accepted. Accepted monthly summaries are shown separately and are not in that headline.
- Spray logs that record acres and gallons of spray mix, with no product amounts, stay out of application totals and spray totals. Gallons of mix are diluted spray, not product or active-ingredient amounts. Acre totals on those logs add every entry, so ground treated more than once is counted each time.

## New-data log

`data/ingest_log.json` records loads that went live on the site. Append with `build/log_ingest.py`. A missing `state` field means California. Existing California entries stay California loads.

The California "New data" bubble, its county matching, and every other California consumer of the log count only California entries. An out-of-state load is never treated as a California load, even when a county name matches a California county.

Out-of-state and multi-state loads appear on `/states/` and on each matching state page. County is optional outside California. `--state` may be repeated for a multi-state load. `--link` is the live page.

Kinds that do not count toward application totals:

- `water_tests`: water-test results outside California
- `map_layer`: a new map layer
- `state_figures`: state sales or survey figures, counted as chemicals covered
- `other`: permits, notifications, planned or assigned areas, designated areas, planned schedules, and annual totals
- California `water`, `names`, and `fix` also stay out of application totals

Only `kind` `applications` counts toward application totals, and only with the distinct-application rules above. Do not count map cells, work areas, town rows, or polygon parts as applications.

When a load has a `staging.sources` id, store it as `staging_source_id` (a number, or a list when one live load covers several sources). A daily recap reads both `ingest_log.json` and `staging.sources`. Count a staged source once: if a log entry already lists that id, do not count the same `staging.sources` row again. Water-test results and state figures are not in `staging.sources`, so those entries have no staging source id. Logging the same staging source again does not add a second row.

Add a California load with the existing command:

```
python build/log_ingest.py --county Placer --kind applications --source "..." --rows N --summary "..."
```

Add an out-of-state load with:

```
python build/log_ingest.py --state OR --kind other --source "Oregon Department of Forestry FERNS forestry notifications, 2014-2019" --rows 14521 --unit notifications --summary "14,521 distinct forestry notifications of planned operations." --link /states/oregon/ --staging-source-id 131 --date 2026-12-23
```

## Guard

`scripts/check_application_counts.mjs` fails when a published page leads with a section, work-area, or town-row count, or when the live database totals do not match those pages.

`public.application_count_guard()` returns the distinct counts used by that check.
