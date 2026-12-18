# San Joaquin County Public Works (Partial Production, 2026-12-14)

Prepared, **not loaded** (`loaded: false`). Final production from San Joaquin County is scheduled for **2026-12-28**.

## Classification
- **Channel Maintenance MSPUR (`SJC Channel Maintenance.xlsx`):** `summary_only_or_pur_duplicate` — 87 CalAgPermits monthly summary rows (2021–2026) under Permit `3900683`, `Sub Status = DPR`. 2021–2025 rows (83) overlap CDPR PUR; 2026 rows (4) are county-level monthly summaries without coordinates.
- **Herbicide / EPA reference (`Copy of Herbicide Name and EPA Number_.pdf`):** `reference_or_monitoring_only` — 14 product/EPA lookup rows.
- **Nutrien PCA Recommendations (7 PDFs), Job Numbers Map, CPRA Response Letter:** `reference_or_monitoring_only`.
- **Daily Spray Sheets (2020–2026, 7 PDFs, 1,472 pages) & Monthly Ag Pesticide Reports (2020–2026, 7 PDFs, 60 pages):** `needs_transcription` — image-only handwritten/scanned logs. A 27-row partial sample transcription (`san-joaquin-pw-roadside-sample-transcription.csv`) from select 2021, 2024, and 2026 pages is included for QA reference with per-row confidence (`high`/`medium`/`low`).

## Files
| File | Contents |
|---|---|
| `san-joaquin-pw-channel-maintenance-mspur-2021-2026.csv` | 87 normalized monthly summary rows (2021: 21, 2022: 18, 2023: 11, 2024: 23, 2025: 10, 2026: 4) |
| `san-joaquin-pw-herbicide-epa-reference.csv` | 14 product-to-EPA registration reference rows |
| `san-joaquin-pw-roadside-sample-transcription.csv` | 27 sample handwritten roadside log rows (public road/canal intersections only; honest confidence labels) |
| `san-joaquin-pw-file-manifest.csv` | SHA-256 manifest of all 25 raw files in the partial production |
| `normalize_summary.json` | Machine-readable counts and classification summary |

## Privacy & QA
- `Entered By` and `Submitted By` staff usernames are stripped from `SJC Channel Maintenance.xlsx`.
- No applicator names, signatures, or private street addresses are included.
