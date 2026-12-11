# Placer County: permit use reports, NOIs and monthly summaries (2024-2026)

Released by the Placer County Agricultural Commissioner, received 2026-12-10; the county says this concludes its response. Three CalAgPermits workbooks: AgPURs (permit use reports), NOIs and MSPURs (monthly summaries).

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `placer-ag-permit-use-report.csv` | 12,523 | 12,523 | 168 | no date column in this export |
| `placer-ag-notice-of-intent-2024-2026.csv` | 2,269 | 2,269 | 60 | 2024: 738, 2025: 889, 2026: 642 |
| `placer-monthly-summary-2024-2026.csv` | 48,604 | 48,604 | 63 | 2024: 17,077, 2025: 15,014, 2026: 16,513 |

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/placer-2024-2026.csv`, 231 permits; by issuing-county prefix 31: 209, 51: 13, 29: 2, 34: 2, 30: 1, 28: 1, 58: 1, 49: 1, 09: 1. Permits issued by other counties are operators working local ground and are kept, tagged with this county.

## What each file is

- `placer-ag-permit-use-report.csv`: County permit use report lines (production agriculture): product, EPA registration number, product quantity and treated area per site. The county reports product quantity, not pounds of active ingredient. Location is the PLSS section. **Confidence: reported use, section-level; pounds not derived here.**
- `placer-ag-notice-of-intent-2024-2026.csv`: Notices of intent: applications the permittee planned to make, filed before restricted-material use. They are not confirmed use and are not loaded as applications. Location is the PLSS section (Meridian, Township, Range, Section). **Confidence: planned, section-level.**
- `placer-monthly-summary-2024-2026.csv`: Monthly summary reports (non-production use such as rights-of-way, landscape and structural): product quantity per permit, month and commodity. No site or section, so they cannot become map dots. **Confidence: county-level only, no location.**

## Overlap with CDPR PUR 2025

Each line was matched against the CDPR 2025 PUR extract (records request #26-1234; see `../pur2025-statewide`) on permit number, EPA registration number, product quantity, unit and date (month for monthly summaries; no date where the export has none). Matches are counted, not removed. The CDPR extract covers 2025 only, so 2024 and 2026 lines always show as not in CDPR; 2024 for this county is already on the map from CDPR's `pur2024.zip`, and CDPR has not released 2026.

| File | Mode | Lines by year (in CDPR 2025 / not) |
|---|---|---|
| `placer-ag-permit-use-report.csv` | nodate | undated, in CDPR: 4,555; undated, not in CDPR: 7,968 |
| `placer-monthly-summary-2024-2026.csv` | monthly | 2024 not in CDPR: 17,077; 2025 in CDPR: 11,902; 2025 not in CDPR: 3,112; 2026 not in CDPR: 16,513 |

## Privacy

Dropped from every committed file: Applicator Address, Applicator License #, Applicator License Type, Applicator Name, Environmental Changes, License #, License Type, Operator, SPCB Stamp #, Site Location, Site Name, Submitted By. The `Search Criteria` sheets (they name the county staff user who ran each export) and export footer lines are never read or written. Operator (permittee) names are kept, as in the SLO and Yuba archives.
One permittee name is withheld (2 rows blanked, permit left out of the roster) because it matches a county user named on the export's Search Criteria sheet.

**The AgPURs export has no application dates** (no date, document number or report-status column), so its lines cannot be split by year or matched to CDPR by date. 4,555 of its 12,523 lines match a CDPR 2025 line on permit, registration number, quantity and unit; the rest are most likely 2024 (already on the map from CDPR) or 2026. It is kept as a reference file and is not a load candidate unless the county re-exports it with dates.

## Reproduce

`python data/incoming/2026-12/normalize_placer.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]` (raw workbooks are git-ignored and stay off-repo).

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV. No application rows are prepared in this folder, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it.
