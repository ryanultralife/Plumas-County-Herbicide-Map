# San Bernardino County Public Works / Flood Control District (#26-36639)

Prepared, **not loaded** (`loaded: false`). (Note: the 3 Agriculture/Weights & Measures workbooks — `OIN locations.xlsx`, `RMP locations.xlsx`, and `PURS.xlsx` — are already normalized in `data/incoming/2026-12/san-bernardino/`.)

## Classification
- **Aquatic Pesticide Annual Reports 2020–2025 (`Annual Reports.zip`, 564 files):** `reference_or_monitoring_only` / `summary_only_or_pur_duplicate` — extracted **771 Appendix A rows** ("Applications Made by Parks and District") across 2020–2025. These 2020–2025 aquatic applications overlap CDPR PUR 2020–2025 and report named basins/parks/channels without PLSS coordinates. The zip also contains 72 laboratory EDD `.xls` water-monitoring files and field logs.
- **Flood Ops & Zone 1 Herbicide Spraying zips (2020–2026):** `needs_transcription` — verified by SHA-256 and per-member CRC that `Herbicide Spraying 2020-2026_Zone 1.zip` is a **byte-for-byte duplicate** of `Herbicide Spraying 2020-2026_Flood Ops.zip` (same 7 image-only scanned PDFs).
- **`Herbacide Application Log.pdf` (1p) & `Herbacide Application Records.pdf` (4p):** `needs_transcription` — image-only scans.
- **APAP Permit & Plan zip, MOUs, Contract, Board Agenda Item:** `reference_or_monitoring_only`.

## Files
| File | Contents |
|---|---|
| `san-bernardino-pw-apap-annual-reports-2020-2025.csv` | 771 Appendix A aquatic application rows (2020: 82, 2021: 59, 2022: 95, 2023: 165, 2024: 180, 2025: 190) |
| `san-bernardino-pw-file-manifest.csv` | SHA-256 manifest of all 13 top-level raw files |
| `normalize_summary.json` | Machine-readable counts and classification summary |

## Privacy & QA
- No staff names, signatures, emails, or personal contact details are extracted.
- Quantities and units are preserved verbatim from Appendix A tables.
