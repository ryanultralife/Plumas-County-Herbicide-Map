# Clinton County, Illinois: Highway Department spraying logs, 2020-2026

Tracker id `il-clinton-county-herbicide`. Released by Clinton County and retrieved 2026-12-30.
Prepared for the December 30 daily batch. **Not loaded. No database writes have been made.**

The release is a reply letter and two scanned spraying logs from the Clinton County Highway Department:

| File | Pages | Forms |
|---|---:|---:|
| spray log 24-26.pdf | 47 | 94 |
| spray log 20-23.pdf | 59 | 118 |

Each page holds two handwritten forms. Each form has a date, weather, mix, target and location. There is no amount field, and no product amount or unit is written on any form. A few forms have a margin note of "2 loads" or "1 TANK". Those notes are kept as notes and are not treated as product amounts. No pounds are derived.

All 106 pages were read by eye. That gives 212 forms, one row per form, dated 2020-04-21 through 2026-08-21.

| Year | Forms |
|---|---:|
| 2020 | 16 |
| 2021 | 40 |
| 2022 | 29 |
| 2023 | 33 |
| 2024 | 29 |
| 2025 | 29 |
| 2026 | 36 |

| Legibility | Forms |
|---|---:|
| clear | 138 |
| partly clear | 74 |

No duplicate pages and no duplicate forms were found. One 2022 form, dated 9/27/22, is filed among the 2023 forms on page 43 of the 2020-2023 scan. It is kept with its written date.

The mix line lists product names only, such as Buccaneer, Interline, Hyvar, AMS and Intention, or Grazon for thistle. From August 2025 the second mix name is written Liberty on many forms. It is kept as written. A second reading corrected one 2021 mix item previously transcribed as "Pule-90" to "Prefer 90". One 2021 form writes Interline twice and does not list AMS.

Targets are mostly guard rails, signs, rip rap, thistle, Johnson grass, and fire hydrants or phone boxes. One form has a blank target line. One form has a blank location line; its target line names the dog pound and cemetery.

Locations are road and area names, and most forms name several roads. None of the rows is mapped. A road list does not give one verified point, and no road was placed at an approximate point. Staff initials on the forms are not stored. Landmarks that may identify a person, such as a named yard, corner or business, are withheld and replaced with [landmark withheld]. This affects 23 records, including those whose landmarks had already been removed earlier. Public road names are kept.

A read-only check of the database on 2026-12-30 found no earlier Clinton County, Illinois records. Clinton County records already present are in Kentucky and Pennsylvania, which are different counties.

## Second reading

A second reading on 2026-12-30 checked all 212 forms and corrected 71 fields on 59 records: 43 locations, 18 weather lines, 3 written dates and their 3 derived dates, and 2 mixes and their 2 chemical values. The corrected dates stay in the same years: 2024-04-15 and 2024-04-24 are 2024-07-15 and 2024-07-24; 2021-04-27 is 2021-09-27. Per-year counts and the overall date range are unchanged. Rows remain sorted newest first. No duplicate forms were found after the corrections.

Five fields on five forms remain unclear because more than one reading is plausible. The earlier reading is kept with `[unclear]` appended, the field is listed in `raw_props.unclear_fields`, and the note explains the uncertainty. These 5 forms are partly clear with medium confidence; 3 of them were previously clear.

## Files

| File | What |
|---|---|
| `il_clinton_county_highway_spraying_log.csv` | 212 form rows, newest first |
| `clinton_il_spraying_log_pending_insert.sql` | pending insert into `staging.sources` and `staging.state_records`, guarded against running twice, with a count check. Not run |

The Illinois page lists these 212 rows as prepared, not mapped, and its shared label still says 71 of the 212 are partly clear; the current count is 74. Each CSV and SQL row records its legibility in raw_props: 138 are clear (high confidence) and 74 are partly clear (medium confidence). The Illinois map image is unchanged, because none of the rows is mapped. The ingest log entry is dated 2026-12-30. Its staging source id is filled in after the load.
