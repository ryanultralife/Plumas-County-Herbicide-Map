# Midpeninsula Regional Open Space District (First Batch, 2026-12-15)

Prepared, **not loaded** (`loaded: false`). Nothing in this directory has been loaded into Supabase.

## Classification
- **Overall:** `summary_only_or_pur_duplicate`
- All 16 data PDFs are CalAgPermits `MSPUR Non-Ag, Non-Prod Ag Monthly Report` summaries submitted to DPR for San Mateo County (County 41, 9 rows) and Santa Clara County (County 43, 10 rows).
- 2023 (2 rows) and 2025 (1 row) overlap statewide CDPR PUR (2020–2025).
- 2026 (16 rows: 8 product rows + 8 zero-use reports) are post-PUR-2025 county-level monthly summaries lacking site-level PLSS or lat/lon coordinates and therefore are not directly loadable into `public.applications`.

## Files
| File | Contents |
|---|---|
| `midpen-mspur-first-batch.csv` | 19 normalized rows (11 product rows + 8 zero-use reports) across 16 MSPUR PDFs |
| `midpen-file-manifest.csv` | SHA-256 manifest of all 17 raw PDFs (16 MSPURs + 1 PRA request letter excluded from tabular output) |
| `normalize_summary.json` | Machine-readable counts and classification summary |

## Privacy & QA
- Operator street address and phone number are stripped from all MSPUR rows.
- PRA request correspondence PDF is excluded from tabular outputs.
- Confidence: `high`.
