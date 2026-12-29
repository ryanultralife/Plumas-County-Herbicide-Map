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

## Guard

`scripts/check_application_counts.mjs` fails when a published page leads with a section, work-area, or town-row count, or when the live database totals do not match those pages.

`public.application_count_guard()` returns the distinct counts used by that check.
