# Ventura County Public Works Agency — Roads & Transportation (#26-5484)

Prepared, **not loaded** (`loaded: false`). (Note: Ag Commissioner OIN/RMP permits from request #26-5467 are already normalized in `data/incoming/2026-12/ventura/`.)

## Classification
- **Activity P414 Complete Log (2020–2026, 1,340 pesticide rows):**
  - **2020–2025 (1,115 rows):** `summary_only_or_pur_duplicate` — dated work-order pesticide usage logs that overlap statewide CDPR PUR 2020–2025 and lack PLSS/lat-lon coordinates.
  - **2026 (225 rows, through 2026-12-09):** `loadable_applications` *pending geocoding* — confirmed, dated post-PUR-2025 roadside pesticide applications with product, quantity, unit, work-order acres, `mgmt_unit`, `project_no`, and occasional road `location_remarks`, but no PLSS section or lat/lon coordinates yet.
- **Roundup Usage Report (2020–2026, 7 rows):** `summary_only_or_pur_duplicate` — annual gallons and acres totals.
- **Weed Spraying Log Worksheets (439 road/ditch segments):** `reference_or_monitoring_only` — roadside/ditch boom-spraying segment roster by area and overhead code.
- **Monthly Pesticide Use Reports (2020–2026, 7 scanned PDFs, 238 pages):** `summary_only_or_pur_duplicate` / `needs_transcription`.
- **BMP & Vegetation Control Practices (2 PDFs):** `reference_or_monitoring_only`.

## Files
| File | Contents |
|---|---|
| `ventura-pw-activity-p414-pesticide-log-2020-2026.csv` | 1,340 pesticide rows joined with work-order acres (2020: 251, 2021: 188, 2022: 143, 2023: 171, 2024: 201, 2025: 161, 2026: 225) |
| `ventura-pw-roundup-annual-summary-2020-2026.csv` | 7 annual Roundup summary rows |
| `ventura-pw-road-worksheets.csv` | 439 road/ditch worksheet segment rows |
| `ventura-pw-file-manifest.csv` | SHA-256 manifest of all 13 raw files |
| `normalize_summary.json` | Machine-readable counts and classification summary |

## Privacy & QA
- All 1,413 `labor` rows (employee names and employee IDs) in Activity P414 are **completely excluded**.
- Equipment IDs and internal labor/unit cost columns are excluded.
- Quantities and units are preserved verbatim (`GALLON`, `OZ`, etc.).
