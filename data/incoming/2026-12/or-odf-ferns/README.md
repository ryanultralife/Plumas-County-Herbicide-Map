# Oregon ODF FERNS notifications: existing staged source and refresh path

Checked 2026-12-23 (PT). Nothing was loaded or changed in Supabase for this note.

## What these records are

ODF FERNS (Forest Activity Electronic Reporting and Notification System) records are **notifications of planned operations, not confirmed applications**. A landowner or operator files a notification before an operation. The planned start and end dates can span many months or a whole year. The service has no chemical or product field. `IsHeliSpray` marks helicopter spray.

## Existing staged source (verified in `staging.*`)

| Item | Value |
|---|---|
| `staging.sources` id | 6 |
| `source_key` | `or_ferns_2020_2026` |
| Name | Oregon ODF FERNS Chemical & Helicopter Notifications (2020-2026) |
| URL | https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer |
| Pulled at | 2026-12-18 11:30 PT |
| `row_count` | 51,609 |
| Source notes | NOAP polygons (48,942), lines (993) and points (1,674) for 2020-2026, filtered to herbicide/insecticide/fungicide/rodenticide/repellent or `IsHeliSpray=1` |
| Rows in `staging.state_records` | 51,609 (51,609 distinct `record_id`), notification years 2020-2026 |
| Distinct notifications (`raw_props.noap_id`) | 18,759 |
| Helicopter rows (`helicopter = true`) | 11,593 |
| Rows with coordinates | 49,934 (all 1,674 point rows and 1 line row have none) |
| On the Oregon map | `public.oregon_map_agg`, `src = 'ODF FERNS'`: 49,934 records, 11,593 aerial, 8,524 cells |

The cited figures of 51,609 and 49,934 are each correct. 51,609 is the staged row count, and 49,934 is the subset with coordinates that the map draws. Of the 51,609 rows, 50,406 are herbicide activities. The other 1,203 are rodenticide (939), animal repellent (243), insecticide (20) and fungicide (1).

| Activity | Rows |
|---|---|
| Herbicide Application (Unit) | 47,739 |
| Herbicide Application (County-wide roadside or spot treatment for noxious weeds) | 1,674 |
| Herbicide Application (Road) | 993 |
| Rodenticide Application | 939 |
| Animal Repellent Application | 243 |
| Insecticide Application | 20 |
| Fungicide Application | 1 |

Row keys: `record_id` is `<polygon|line|point>:<Id>`, where `Id` is the service feature ID. The notification ID is `raw_props.noap_id`, and the notification number is `raw_props.noap_identifier`. One notification can have several unit features.

Labeling: the source name says "Notifications", and the Oregon state page says "OR ODF FERNS Forestry Notices (2020-2026)". Neither says outright "planned operations, not confirmed applications". The map counts these rows in its record totals like the other sources.

## Live pull, 2026-12-23

- Service: https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer, layers 0 (all polygons), 1 (all lines) and 2 (all points).
- Query: `where=ActType LIKE '%erbicide%' OR ActType LIKE '%nsecticide%' OR ActType LIKE '%ungicide%' OR ActType LIKE '%odenticide%' OR ActType LIKE '%epellent%' OR IsHeliSpray=1`. IDs came from `returnIdsOnly=true`, and attributes were then fetched by `objectIds` in pages of 1,000 (the service `maxRecordCount` is 2,000). No geometry was requested for the comparison.
- Live totals, all years: 74,855 polygons, 1,699 lines and 2,735 points, for 79,289 features.
- Live totals, notification years 2020-2026: **51,609 features**, the same as staged.
- SHA256 of the live attribute harvest (`live_ferns.json`, sorted JSON): `d430ff8e26987fe93459486e4f8bdb78c02f41c52d33029c3ebfab17801c5fac`

## Comparison by feature key and notification ID

| Measure | Count |
|---|---|
| Staged features | 51,609 |
| Live features, 2020-2026 | 51,609 |
| New feature keys in live | 0 |
| Staged feature keys missing from live | 0 |
| Changed features (notification ID, unit ID, notification number, start/end date, activity, year, helicopter) | 0 |
| Staged notification IDs | 18,759 |
| Live notification IDs, 2020-2026 | 18,759 |
| New notification IDs | 0 |
| Staged notification IDs missing from live | 0 |

The staged source is **current** for its 2020-2026 scope, so no rows were inserted, updated or added as a second source.

Notes:
- Helicopter flag: in the live service, `IsHeliSpray` is 1 (yes), 0 (no), null, or **-1** on 4,184 staged-window features (1,516 in 2025 and 2,668 in 2026). The field has no coded-value domain, so what -1 means is not documented. The staged rows store -1 as `helicopter = false`. Counting only `IsHeliSpray = 1` as aerial, staged and live agree exactly (11,593). If -1 were later confirmed to mean helicopter, the aerial count would rise. That is unresolved.
- Outside the staged scope, the live service also has 27,680 matching features: notification years 2014-2019 (27,484), 2027 (185 features from 40 notifications, submitted 2026-12-15 to 2026-12-22) and 11 with no notification year. These were not staged, because the existing source covers 2020-2026. Whether to extend the scope is a separate decision.
- 45 live features were edited after the 2026-12-18 pull, and all of them are 2027 notifications.

## Refresh path

Run `refresh_or_ferns.py` in this folder. It reads only and never writes to the database.

1. Export the staged rows (the query is in the script docstring) to a JSON list.
2. `python3 refresh_or_ferns.py --out live_ferns.json --staged staged_or_ferns.json`
3. If it reports no differences, the source is current.
4. If it reports differences, update `or_ferns_2020_2026` in place by `record_id`. Insert only new keys and update changed ones. Do not add a second source or a second copy. Keep the records labeled as notifications of planned operations. Refresh `public.oregon_map_agg` only as part of the normal Oregon map refresh.

## License and terms

Oregon GEO states that state geospatial data is in the public domain and free to use, and advises reading each dataset's metadata (https://www.oregon.gov/eis/geo/pages/faq.aspx). The FERNS service metadata names Oregon Department of Forestry as the source and states no separate license.

## Privacy note

The staged rows carry an `operator` value taken from FERNS `OperatorName`, and some of those values are individuals' names. `public.oregon_map_agg` exposes the most common operator per cell as `top_operator`. This note does not change that. It is flagged here for review.
