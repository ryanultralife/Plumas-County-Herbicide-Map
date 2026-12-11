# El Dorado County: permit use reports, NOIs and monthly summaries (request P010503)

Released by the El Dorado County Agricultural Commissioner under request P010503, received 2026-12-10. Three CalAgPermits workbooks: Permit Use Report (2024-2026), Notice of Intent (4 rows, exported without a header row; the standard NOI layout without `Environmental Changes` is supplied in the script) and Monthly Summary (2024-2026). The county says there are no Tahoe-basin permit conditions. The Alpine monthly summary from the same request is in `../alpine`.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `el-dorado-permit-use-report-2024-2026.csv` | 14,464 | 14,464 | 183 | 2024: 5,446, 2025: 4,916, 2026: 4,102 |
| `el-dorado-notice-of-intent.csv` | 4 | 4 | 2 | 2024: 4 |
| `el-dorado-monthly-summary-2024-2026.csv` | 30,819 | 30,819 | 78 | 2024: 10,340, 2025: 10,688, 2026: 9,791 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/el-dorado-2024-2026.csv`, 248 permits; by issuing-county prefix 09: 244, 29: 2, 28: 1, 34: 1. Permits issued by other counties are operators working local ground and are kept, tagged with this county.

## What each file is

- `el-dorado-permit-use-report-2024-2026.csv`: County permit use report lines (production agriculture): product, EPA registration number, product quantity and treated area per site. The county reports product quantity, not pounds of active ingredient. Location is the PLSS section. **Confidence: reported use, section-level; pounds not derived here.**
- `el-dorado-notice-of-intent.csv`: Notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Location is the PLSS section (Meridian, Township, Range, Section). **Confidence: planned, section-level.**
- `el-dorado-monthly-summary-2024-2026.csv`: Monthly summary reports (non-production use such as rights-of-way, landscape and structural): product quantity per permit, month and commodity. No site or section, so they cannot become map dots. **Confidence: county-level only, no location.**

## Overlap with CDPR PUR 2025

Each line was matched against the CDPR 2025 PUR extract (records request #26-1234; see `../pur2025-statewide`) on permit number, EPA registration number, product quantity, unit and date (month for monthly summaries; no date where the export has none). Matches are counted, not removed. The CDPR extract covers 2025 only, so 2024 and 2026 lines always show as not in CDPR; 2024 for this county is already on the map from CDPR's `pur2024.zip`, and CDPR has not released 2026.

| File | Mode | Lines by year (in CDPR 2025 / not) |
|---|---|---|
| `el-dorado-permit-use-report-2024-2026.csv` | pur | 2024 not in CDPR: 5,446; 2025 in CDPR: 4,853; 2025 not in CDPR: 63; 2026 not in CDPR: 4,102 |
| `el-dorado-monthly-summary-2024-2026.csv` | monthly | 2024 not in CDPR: 10,340; 2025 in CDPR: 7,949; 2025 not in CDPR: 2,739; 2026 not in CDPR: 9,791 |

## Privacy

Dropped from every committed file: Applicator Address, Applicator License #, Applicator License Type, Applicator Name, Entered By, License #, License Type, Mitigation Notes, Operator, Reviewed By, SPCB Stamp #, Site Location, Site Name, Submitted By, Time Waiver Reason. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.

**Report status in the use report:** 2024: 5,008 accepted (ACC) of 5,446; 2025: 4,510 ACC of 4,916; 2026: 3,598 ACC of 4,102 (the rest are rejected, draft, incomplete or error reports). 2025 lines match CDPR almost entirely (4,853 of 4,916), so 2025 should come from CDPR only. **The 3,598 accepted 2026 lines are the new data here**: they are a candidate for a separate `pur-cac-el-dorado` application load built the way `build/ingest_plumas_cac_pur.py` builds Plumas (pounds from CDPR's own per-registration-number rates). That load file is not built in this folder.

## Reproduce

`python data/incoming/2026-12/normalize_el_dorado.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
