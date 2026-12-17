# Nevada Division of Environmental Protection (NDEP) — Tahoe-Area Pesticide General Permits (2026-12-17)

**Status: Not loaded.** Permit index only; no chemical names, application records, poundages, acreages, or coordinates are present in this release.

## Source
- `PGP.xlsx` (10,554 bytes, SHA-256 `5b2166853d1e1a51296f649a8ce25f32190c178f5a224da4e5b90b8211aef7f4`), delivered 2026-12-17 as NDEP's response listing 4 approved Pesticide General Permits that may be in the Tahoe Basin (`GerPermitsRpt`, print date 2026-12-16; `Sheet1` empty). Raw workbook is not committed.
- Full permit documents are hosted in NDEP's interactive OnBase Public Access web application (`https://ndep-onbase.nv.gov/`, document type `NDEP - BWPC - Pesticide General Permit`, searched by permit number) and were **not retrieved** in this pass.

## California Scope Assessment
SprayMap California covers California's 58 counties; Nevada-only permits (including Washoe County, NV and Douglas County, NV) are out of scope for California map loads.

| Permit | Status | Submittal | Normalized Site / Agency | City | State | CA Scope |
|---|---|---|---|---|---|---|
| `PGP-82` | Approved | 2012-04-20 | Carson and Bridgeport Ranger Districts (Humboldt-Toiyabe National Forest) | — | NV/CA | `possible_ca_overlap` |
| `PGP-84` | Approved | 2012-04-25 | Douglas County Weed Control | Gardnerville | NV | `nv_only_out_of_scope` |
| `PGP-91` | Approved | 2012-06-01 | Washoe County Health District | Reno | NV | `nv_only_out_of_scope` |
| `PGP-93` | Approved | 2012-07-10 | Douglas County Mosquito Abatement | Gardnerville | NV | `nv_only_out_of_scope` |

- `PGP-82` (source typo `Carso and Bridgeport Ranger Districts`) is the only permit with potential California relevance because the Carson and Bridgeport Ranger Districts of the Humboldt-Toiyabe National Forest span both Nevada and California (Lake Tahoe Basin, Alpine, El Dorado, Mono, and Sierra counties). Even so, an NDEP permit covers Nevada jurisdiction; retrieving the `PGP-82` permit PDF from NDEP OnBase would confirm whether any permitted treatment areas cross the state line or overlap California watersheds.

## Privacy & Withheld Fields
- The `PERMIT WRITER` column (NDEP staff names) and workbook author metadata (`creator` / `lastModifiedBy`) are stripped by `../normalize_ndep_pgp.py` and omitted from all committed files.

## Files
- `ndep-file-manifest.csv` — source file SHA-256 manifest (preserved).
- `ndep-pgp-permits.csv` — normalized 4-row permit index (`loaded=false`).
- `normalize_summary.json` — machine-readable summary (`loaded=false`).
- `../normalize_ndep_pgp.py` — reproducible normalizer script.
