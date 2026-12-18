# Sacramento County Department of Water Resources (#26-8902)

Prepared, **not loaded** (`loaded: false`). Nothing in this directory has been loaded into Supabase.

## Classification
- **45 text-extractable MSPUR PDFs (2020–2026):** `summary_only_or_pur_duplicate` — 193 monthly summary rows (187 product rows + 6 zero-use reports) under Permit `3401283`, County 34 (Sacramento). Rows for 2020–2025 overlap statewide CDPR PUR; 2026 rows (41 rows) are post-PUR monthly summaries without PLSS/coordinate locations.
- **10 APAP / Annual Reports / NOI PDFs:** `reference_or_monitoring_only` — 2016 and 2024 Aquatic Pesticide Application Plans, 2020–2025 Annual Reports, and 2016/2024 Notices of Intent.
- **15 image-only scanned PDFs:** `needs_transcription` — 11 scanned North/South Spray Logs (2020, 2022–2026; 269 pages total) plus 4 scanned monthly MSPUR PDFs (`Jan 2023 Report.pdf`, `Feb 2025.pdf`, `Oct 2025.pdf`, `Nov 2025.pdf`).

## Files
| File | Contents |
|---|---|
| `sacramento-dwr-mspur-2020-2026.csv` | 193 normalized MSPUR rows (2020: 14, 2022: 5, 2023: 42, 2024: 46, 2025: 45, 2026: 41), units preserved verbatim |
| `sacramento-dwr-file-manifest.csv` | SHA-256 manifest of all 70 raw PDFs (raw PDFs are not committed) |
| `normalize_summary.json` | Machine-readable counts and classification summary |

## Privacy & QA
- Operator street address and phone number are stripped from all MSPUR rows.
- No staff names, emails, or signatures are extracted.
- Confidence: `high` for text-extractable MSPUR rows.
