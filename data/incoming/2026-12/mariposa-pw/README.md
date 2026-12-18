# Mariposa County Public Works: Roadside Weed Abatement Records (CPRA #26-1697)

Two deliveries under Mariposa County request #26-1697:
1. **2026-12-14 delivery** — one 2-page January 2026 MSPUR Non-Ag Monthly Report (`mariposa-monthly-summary-2026-01.csv`, 16 product lines, 95 applications, filed by Central Sierra Pest Control under Commodity 40 Rights of Way).
2. **2026-12-18 portal release** — 24 files (8 DOCX daily inspection reports for Jan 14–27, 2026, 3 text-layer PCA recommendations, 1 scanned SDS, 3 road-list spreadsheets, 3 road-map PDFs, 3 contractor agreements, and 3 Owner Control no-spray lists).

Prepared, **not loaded** (`loaded: false`). Classification: **`reference_or_monitoring_only`** (portal batch) / **`summary_only_or_pur_duplicate`** (Jan 2026 MSPUR).

| File | Rows | What |
|---|---:|---|
| `mariposa-monthly-summary-2026-01.csv` | 16 | Jan 2026 MSPUR product lines (95 applications; 2026-12-14 delivery, unchanged) |
| `mariposa-pw-portal-file-manifest.csv` | 24 | sha256, file type, pages/sheets, category, and privacy action for the 2026-12-18 portal batch |
| `mariposa-daily-inspection-reports-2026-01.csv` | 8 | Jan 14–27, 2026 daily inspection logs for PWRD-2025 Roadside Weed Abatement (Central Sierra Enterprise) |
| `mariposa-pca-recommendations-2023-2024.csv` | 17 | recommended product lines from 3 PCA recommendations (NOT confirmed applications) |
| `mariposa-planned-roads-2020-2024.csv` | 761 | public county road names and planned mileage from 2020, 2023, and 2024 road-list spreadsheets |
| `normalize_summary.json` | — | summary for the 2026-12-14 MSPUR |
| `normalize_summary_portal.json` | — | summary for the 2026-12-18 portal batch |

## What It Is & Load Notes

- The 8 January 2026 DOCX daily inspection reports confirm that Central Sierra Enterprise performed county roadside weed abatement on named Mariposa County roads (Jan 14–27, 2026), providing route context for the Jan 2026 MSPUR (`mariposa-monthly-summary-2026-01.csv`).
- However, the DOCX daily logs contain **no product names or quantities**, and the MSPUR contains **no per-road breakdown**. Neither alone yields dated per-road product quantities for `public.applications`.
- PCA recommendations and planned road lists are reference only (not confirmed applications).
- **Location precision:** Named county roads without per-road quantities. **Confidence:** Medium.

## Privacy

- **Strictly withheld (manifest only, never extracted):** All 3 Owner Control (no-spray) lists (2020 XLSX, 2023 PDF, 2024 PDF) containing private landowner names, street addresses, phone numbers, and APNs, plus road-map PDFs with no-spray annotations.
- **Removed from extracted CSVs:** Inspector names and contractor crew/sprayer/driver/laborer names from DOCX reports; PCA/QAL license numbers, staff names, emails, phones, and street addresses from PCA recommendations; Owner Control notes and APNs from road spreadsheets.

## Reproduce

- 2026-12-14 MSPUR: `python data/incoming/2026-12/normalize_mariposa_pw.py <raw folder>`
- 2026-12-18 portal batch: `python data/incoming/2026-12/normalize_mariposa_pw_portal.py <raw folder>`
