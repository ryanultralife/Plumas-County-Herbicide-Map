# Counts behind the chemical pages

`chemicals.json` feeds `build/gen_chemical_pages.py`, which writes `/chemicals/<name>/`. Pages are built ahead of
time from this file, so a visit or a crawl never touches the database.

## What is counted
- California applications in `public.applications` with a source that starts with `pur`, 2020 to 2025. One row is
  one application, filed under its heaviest active ingredient.
- `counties`: `{county: [applications by year, pounds by year]}`, years in the order of the top-level `years`.
- Alameda County 2024 and 2025 are left out (`not_in_yet`). The county export for those years names ingredients
  and units differently, and holds about a sixth of the applications the state reports.
- Plumas County 2025 (`partly_in`) comes from a county export that covers mostly forestry herbicides, so pages
  show its 2025 numbers as "so far".
- `usgs`: USGS county farm-use estimates summed to states, `{state: {year: [low, high, counties with no low]}}`.
  These are estimates and stay apart from the application counts.
- `other_records`: agencies outside California whose records name the chemical. Names only, no counts, because
  those sources count in different ways (see `docs/counting-rules.md`).
- `state_2023_lb`: the state's own 2023 pounds from its top 100 list, used as a check on the page. Given only
  where the list covers at least 99.5% of the chemical's 2023 pounds here.

## Checks made on December 29, 2026
- The two rollups agree: 24,393,855 rows scanned, 19,058,735 named-ingredient applications before Alameda's
  2024 and 2025 came out.
- 2023 pounds sit within 2% of the state's for most chemicals. The larger gaps are products sold as mixes:
  the state splits a mix by ingredient, and here the whole application sits under the heaviest one. Those pages say so.

## How to refresh
The table has about 24 million rows, so never group it in one query. Read it in pieces by page range, about
20,000 pages at a time (1 to 2 seconds each), and add the pieces up:

    select ingredient, county, year, count(*), sum(amount)
    from public.applications
    where ctid >= '(0,0)' and ctid < '(20000,0)' and source like 'pur%'
    group by 1, 2, 3;

Then map reported names to chemicals with `build/chemical_page_list.py`, write `chemicals.json`, and run:

    python3 build/gen_chemical_pages.py
    python3 build/gen_search_files.py

Run both after `build/gen_chemical_maps.py` too, because that script rewrites the pages it owns.
