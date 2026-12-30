# South Dakota Forest Service chemical treatments and screening of sources 190-194 (2026-12-29)

Public Forest Service FACTS data. Writes are limited to staging sources from this batch and from the previous New Hampshire, Maryland, Arizona and Kentucky batch (sources 190-194), plus the affected state pages and maps.

Backup of sources 190-194 before screening is kept outside the repo.

## South Dakota

Source 195 `sd_usfs_facts_chem_completed_pre2020`: 4,080 rows, 1,042 mapped, FY1989-2019, 170,707.4 reported acres.

From 4,176 completed pre-FY2020 rows whose method contains Chemical, 96 were left out and are listed in `sd-facts-excluded.csv`:

| Reason | Rows |
|---|---:|
| Name says duplicate acres | 12 |
| Completed year, zero acres accomplished | 14 |
| Activity is treatment monitoring | 6 |
| WALL FLEA DUST CONTROL, objectid 59046 | 1 |
| Duplicate copy of the same subunit, completion date, acres and activity | 31 |
| Range-control copy of the same invasive treatment | 2 |
| Reported acres far above site units | 30 |

The flea-dust row reports 10,350 acres accomplished and 1,600 site units, with no GIS acres and no coordinates. It is an insect treatment, so it was not dropped for being insecticide. It was left out because the acreage discrepancy is unresolved.

Insect prevention rows that remained are labeled "Insecticide / Chemical (USFS FACTS)".

FY2020-2026 Chemical rows, 395, were already stored separately and were not loaded again.

South Dakota state records after this load: 4,522, of which 1,453 are mapped. The page and map show 442 municipal and DOI records, and 4,475 Forest Service chemical treatments for FY1989-2026.

`sd_usfs_facts_chem_completed_pre2020.csv` sha256 ca621bde757395c1a6f267c867961c6a509ff6b1e7433bcb761ab92c49750e77.

## Screening of sources 190-194

Rows that share subunit, completion date, acres and activity under different object ids: AZ 36 extra rows, KY 13, NH 2.

Removed 47 confirmed duplicate copies, keeping the lowest object id unless that copy was marked excluded from accomplishment:

- NH 1: Lower Falls, FY2015. Same polygon. The copies differ only by implementation project and cost.
- KY 13: identical copies, including one copy marked exclude_accomplishment = Y (objectid 1904129).
- AZ 33: identical copies, including reloads marked "LOAD FROM PDR", and milepost notes that describe the same stretch in reverse order.

Kept as separate treatments:

- NH Swift River, objectids 3058871 and 4361209. Equipment differs, and one remark says to see notes for other treatment activity that day.
- AZ objectids 7830512 and 7915814, mileposts 298.9-290.16 and 296.4-298.9.
- AZ objectids 7873460 and 7916114, mileposts 289.7-289.9 and 290.16-296.4.
- AZ objectids 7847245 and 7847267, mileposts 304-305.5 and 368.1-369.56. The stored point and polygon are the same, but the remarks name different mileposts, so they were not treated as confirmed duplicates.

BLM pair 429453 and 429540: identical polygon, completion date 2022-04-08, and 200 acres, under different funding names. Removed 429540.

BLM pair 432542 and 433039: identical polygon and 40 acres, but completion dates differ, 2024-04-19 and 2024-05-01. Not confirmed as duplicates. Both kept.

BLM 517078, Lucky Hills Herbicide 25, 4,913 acres: completion date 2026-12-10, which is in FY2027. The reported year is kept.

Insect and disease rows were kept, matching earlier Forest Service batches, and relabeled: Insect Prevention and Insect Control as "Insecticide / Chemical (USFS FACTS)"; Disease Control as "Fungicide / Chemical (USFS FACTS)".

The Arizona "Invasives - Mechanical /Physical" row was kept because its method is Manual Chemical and its equipment is a hand sprayer.

Earlier Forest Service batches label the operator "USFS — 04" and similar forest codes, so those labels were not changed to forest names.

Kentucky's seven completed FY2020-2024 Manual Chemical rows were added to source 194. None of those object ids were already stored.

Removed rows are listed in `../sparse-states-nh-md-az-ky-2026-12-29/screening-duplicates-removed.csv`.

| Source | Rows after screening | Mapped |
|---|---:|---:|
| 190 az_doi_fuels_chemical | 291 | 291 |
| 191 md_doi_fuels_chemical | 5 | 5 |
| 192 nh_usfs_facts_chem_completed_pre2020 | 372 | 256 |
| 193 az_usfs_facts_chem_completed_pre2020 | 2,286 | 1,645 |
| 194 ky_usfs_facts_chem_completed_pre2020 | 1,129 | 879 |

State records after screening: NH 606, MD 260, AZ 2,854, KY 1,500, SD 4,522.
