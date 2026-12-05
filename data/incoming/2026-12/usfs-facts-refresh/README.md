# USFS FACTS refresh, 2026-12-04

Source: USDA Forest Service EDW "Activity FACTS Common Attributes" map service
(`EDW_ActivityFactsCommonAttributes_01/MapServer/0`), every treatment with
`admin_region='05' AND method='Chemical'` in the California counties listed in
`scraper/regions.json`. Same row shape and app_id as `scraper/sources/facts.py`
(`facts:{objectid}`). Federal agency data; there are no personal contact fields.

Reproduce: `python data/incoming/2026-12/usfs-facts-refresh/pull_facts_r05.py`
(writes the git-ignored CSV `data/raw/usfs-facts/facts_r05_ca_<date>.csv`), then
load it into a copy of `public.applications` and insert with
`on conflict (app_id) do nothing` (see `insert.sql`).

## Result

- Pulled 11,322 treatments (the previous pull, 2026-06-24, had 10,714 on the map).
- Inserted 643 new treatments: 502 completed, 141 planned; 584 of them fall in the
  map's 2020-2026 window with coordinates.
- Rows already in the table were not changed, including every `status='planned'` row.

| County | New | of which planned | New completed by year |
|---|---|---|---|
| Placer | 148 | 94 | 2026: 54 |
| Tuolumne | 114 | 3 | 2026: 108 |
| Shasta | 95 | 18 | 2026: 77 |
| Lassen | 58 | 3 | 2026: 55 |
| El Dorado | 56 | 3 | 2025: 5, 2026: 48 |
| Sierra | 44 | 0 | 2026: 44 |
| San Bernardino | 32 | 0 | 2026: 32 |
| Butte | 25 | 0 | 2026: 25 |
| Amador | 16 | 0 | 2026: 16 |
| Inyo | 14 | 12 | 2026: 2 |
| Yuba | 11 | 0 | 2026: 11 |
| Plumas | 9 | 0 | 2025: 2, 2026: 7 |
| San Diego | 9 | 0 | 2026: 9 |
| Tulare | 5 | 4 | 2026: 1 |
| Mono | 4 | 4 | - |
| Nevada | 3 | 0 | 2026: 3 |

Completed counts by year cover only rows with a completed year of 2024 or later;
the remaining new completed rows are earlier years.

## Not changed, for review

- 78 rows already on the map now show a different status in FACTS (Tulare 36,
  Yuba 27, Fresno 12, Shasta 2, Tehama 1). Most are planned rows that FACTS now
  lists as completed. They were left as they are.
- 35 rows on the map are no longer returned by the service (Shasta 20, Lassen 7,
  Tuolumne 6, El Dorado 1, San Diego 1). They were kept, not deleted.
- Rows dated after 2026 (Placer 42, Yuba 42, Shasta 15, Tulare 11, Madera 5,
  El Dorado 2, Lassen 2, Butte 1, Nevada 1) are all `status='planned'`. Their
  year is FACTS' planned fiscal year, not an error. They stay as they are and
  fall outside the map's 2020-2026 window.
