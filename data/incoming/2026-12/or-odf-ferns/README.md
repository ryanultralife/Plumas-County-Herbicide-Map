# Oregon ODF FERNS notifications: staged sources, privacy withholding and refresh path

ODF FERNS (Forest Activity Electronic Reporting and Notification System) records are **notifications of planned operations, not confirmed applications**. A landowner or operator files a notification before an operation. The planned start and end dates can span many months or a whole year. The service has no chemical or product field.

Service: https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer (layers 0 all polygons, 1 all lines, 2 all points).

Activity filter used for both staged sources: `ActType LIKE '%erbicide%' OR ActType LIKE '%nsecticide%' OR ActType LIKE '%ungicide%' OR ActType LIKE '%odenticide%' OR ActType LIKE '%epellent%' OR IsHeliSpray=1`.

## Staged sources (`staging.*` only)

| | `or_ferns_2020_2026` | `or_ferns_pre2020` |
|---|---|---|
| `staging.sources` id | 6 | 131 |
| Coverage | notification years 2020-2026 | notification years 2014-2019, plus 5 undated features whose planned start is before 2020 |
| Rows before this update | 51,609 | 0 (not staged) |
| Rows after this update | 51,609 (unchanged) | 27,489 (25,728 polygons, 705 lines, 1,056 points) |
| Distinct notifications (`raw_props.noap_id`) | 18,759 | 14,521 |
| Notification IDs shared with the other source | 0 | 0 |
| Rows with coordinates | 49,934 | 27,489 |
| Operator withheld as `Private individual (withheld)` | 31,121 rows (787 distinct values) | 19,218 rows |
| Helicopter true / false / unknown (NULL) | 11,593 / 35,832 / 4,184 | 0 / 22,455 / 5,034 |

`staging.sources` id 6 keeps its id, key, name and `row_count` (51,609). Only the `operator`, `helicopter` and free-text fields of its rows changed.

The pre-2020 rows were deduplicated against id 6 by notification ID (`raw_props.noap_id`) and by `record_id`: no overlap, so all 27,489 were inserted once. Each pre-2020 row carries `raw_props.record_kind = 'notification_of_planned_operation'`.

Pre-2020 rows by year: 2014 384, 2015 6,452, 2016 5,329, 2017 5,300, 2018 5,029, 2019 4,995, plus the 5 undated features.

Pre-2020 activities: Herbicide Application (Unit) 24,667; Rodenticide 888; Herbicide Application (Road) 705; county-wide noxious weed herbicide 606; county-wide roadside or spot herbicide 450; Animal Repellent 170; Insecticide 2; Fungicide 1.

### 2027 notifications not staged

The live service also has 185 features (40 notifications, all "Herbicide Application (Unit)") with notification year 2027, submitted 2026-12-15 to 2026-12-22. FERNS notifications are filed ahead of planned work, so these were not staged. They go into the yearly refresh once 2027 is over.

### Earlier check (2026-12-23, before this update)

The 2020-2026 source was compared with the live service by feature key and notification ID: 51,609 staged, 51,609 live, 0 new, 0 missing, 0 changed. It was current, so nothing was added to it. `refresh_or_ferns.py` in this folder is the read-only refresh check.

## Privacy: operator withholding

The `operator` column comes from FERNS `OperatorName`. Many values are private individuals' names. Those were replaced with `Private individual (withheld)` in both Oregon FERNS sources. Business, agency and tribal names are kept.

Classifier: `classify_or_ferns_operator.py` (conservative; anything not clearly an organization is withheld). In order:

1. Blank or "None": left blank.
2. Family, living, revocable or testamentary trusts, "estate of" and "trustee": withheld as private.
3. Kept as an organization only if the value is in a short list of known company names, contains an organization, agency or tribal word (for example Inc, LLC, Forestry, Timber, Lumber, Farms, Department, District, County, State, SWCD, Tribe), starts with a known company or agency account code (for example RRC, WY, WTHI, HRC), or names an agency (ODF, SWCD, State Forests, a district).
4. The placeholder "OO OO" is not a person's name. It is stored as `Unknown operator (not named)` in both sources: `or_ferns_pre2020` (1,109 rows) and id 6 `or_ferns_2020_2026` (870 rows: 866 "OO OO" and 4 "oo oo").
5. Everything else, including uncertain values, is withheld.

Counts for id 6 before the update, by distinct operator value: private 787 values / 31,121 rows; organization 98 / 19,616; placeholder 2 / 870; blank 1 / 2. One business value that had a personal contact name appended (12 rows) was stored as the business name only.

Counts for pre-2020 rows: private 19,218 withheld; organization 7,156; placeholder 1,109; blank 6.

Anonymized examples (shapes only, no real names):
- Withheld: a first and last name; a last name followed by a first name; a first name, middle initial and last name; two people joined by "&"; a surname followed by "Family Trust".
- Kept: "Starker Forests Inc.", "Roseburg Resources Company", "Western Helicopter Services, Inc.", "Santiam State Forests", "Clackamas SWCD", "ODF Tillamook", a company account code followed by a district name.

Free text: FERNS `OperationName` and `UnitName` are free-text labels, and some contain private individuals' names or personal trusts. Both fields were removed from `raw_props` in both Oregon FERNS sources (flags `operation_name_removed` / `unit_name_removed` record whether a value existed). They are also left out of the committed pre-2020 file. A staging backup of the id 6 rows taken before the update (`staging.or_ferns_backup_20261223`, readable only by the database owner) keeps the original operator values; its free-text fields were removed too.

The Oregon map files in `states/` contain no operator names.

**Live Oregon map:** `public.oregon_map_agg` has since been refreshed. It now includes `or_ferns_pre2020` and the withheld operator values (see the page update below).

## Helicopter flag: `IsHeliSpray` = -1

In the live service, `IsHeliSpray` is 1, 0, null or -1. On the 2020-2026 rows, -1 appears on 4,184 features (1,516 in 2025 and 2,668 in 2026).

Checked for a definition of -1:
- The service metadata (`MapServer/info/metadata`) and the layer metadata for layers 0-2: abstract and disclaimer only, no field definitions.
- The field list of layer 0 on the public MapServer: `IsHeliSpray`, alias "Is Heli Spray", type small integer, **domain null** (no coded values).
- ODF's `Management_Notification_View` feature service (https://services.arcgis.com/uUvqNMGPm7axC2dD/arcgis/rest/services/Management_Notification_View/FeatureServer): same field, no description.
- ODF FERNS external user manual (https://www.oregon.gov/odf/aboutodf/documents/external%20user%20manualv2.pdf): no mention of the helicopter field or its values.

**No documentation defining -1 was found.** The 4,184 rows are therefore staged as unknown: `helicopter` is NULL, with `raw_props.helicopter_status = 'unknown'` and `raw_props.is_heli_spray_raw = -1`. They are not counted as helicopter and not counted as ground. The aerial count stays **11,593** (only `IsHeliSpray = 1`).

Pre-2020 rows have `IsHeliSpray` 0 on 22,455 and null on 5,034, with no 1 and no -1. Null is staged as unknown (`helicopter` NULL), so no pre-2020 row is counted as helicopter.

## Files

- `refresh_or_ferns.py`: read-only refresh check against the live service.
- `classify_or_ferns_operator.py`: operator classifier described above.
- `or_ferns_pre2020_normalized.csv.gz`: the 27,489 pre-2020 rows as staged, without the free-text name fields. SHA256 of the uncompressed CSV: `4748a37531f80623a0dbe6d2aec8cd40b20efc42b28e4c80153d5ee58081f7f4`.
- `render_or_map.py`: renders `states/maps/or.png` (1540x946 RGBA) from staged Oregon points. Usage: `python3 render_or_map.py <county shapefile base> <ferns points json> <glyphosate json> <other points json> <out.png>`.

## Oregon state page and map image

Updated 2026-12-23 after `public.oregon_map_agg` was refreshed. The refreshed view holds **77,423 ODF FERNS records (11,593 aerial) for 2014-2026, in 10,331 cells**. These figures were checked read-only against the view.

The difference from the 79,098 staged rows (51,609 + 27,489) is 1,675 rows in `or_ferns_2020_2026` that have no coordinates: 1,674 point features and 1 line feature. The view only includes rows with coordinates inside the Oregon bounding box, and no staged row with coordinates falls outside it. All 27,489 pre-2020 rows have coordinates.

`states/oregon/index.html` and `states/maps/or.png` now show 77,423 records (11,593 aerial) and describe FERNS as covering 2014-2026. Both keep the label "planned operations, not confirmed applications" and the note that 4,184 notifications have unknown helicopter status. The earlier note that 2014-2019 notifications were not yet in the map is removed.

Corrected 2026-12-27: each staged row is one work area, not one notification. The 77,423 mapped rows come from 32,112 distinct notifications (`raw_props.noap_id`), 1,738 of them with helicopter spraying. All 79,098 rows come from 33,280 notifications. Helicopter status is unknown for 9,218 rows (4,184 from 2020-2026 and 5,034 from before 2020). The page and picture now lead with notifications. The state switcher and the `/?state=ca` links are unchanged.

Corrected 2026-12-29: the live Oregon map and embed still added work-area rows and labeled the mixed total as records. `public.oregon_count_totals()` now returns the distinct notification counts, and the live status uses those counts on the statewide view. Counting rules are in `docs/counting-rules.md`.

## License and terms

Oregon GEO states that state geospatial data is in the public domain and free to use, and advises reading each dataset's metadata (https://www.oregon.gov/eis/geo/pages/faq.aspx). The FERNS service metadata names Oregon Department of Forestry as the source and states no separate license.

## Placeholder follow-up (2026-12-23)

In id 6 `or_ferns_2020_2026`, the 870 rows whose operator was the placeholder "OO OO" or "oo oo" were changed to `Unknown operator (not named)`, matching `or_ferns_pre2020`. No other rows changed. id 6 still has 51,609 rows, 31,121 of them withheld as `Private individual (withheld)`. The 2 id 6 rows and 6 pre-2020 rows with a blank operator were left blank.
