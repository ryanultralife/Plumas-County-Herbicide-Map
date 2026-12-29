# Solano County Public Works — CPRA Release (2020–2026)

- **Agency:** Solano County Department of Resource Management — Public Works (Operations Division)
- **County:** Solano (Permit `4800284`)
- **Release received:** 2026-12-28
- **Files in release:** 167 total (166 PDFs + 1 XLSX; raw release files are not committed)
  - 85 Monthly Pesticide Reports (83 monthly MSPUR PDFs 2020–2026, 1 combined PDF, 1 combined XLSX `Solano County Public Works 2020-2026 PURs.xlsx`)
  - 36 Roadside Herbicide Application Logs (2024–2026): 3 filled dated application sheets with road lists (`2025-07-03`, `2026-05-21`, `2026-09-09`), 15 monthly summary sheets, 18 blank zero-use templates
  - 43 PCA Recommendations (2020–2026; context only)
  - 2 Procurement records (Nutrien Ag Solutions; context only)
  - 1 Right-of-Way Herbicide Application Guideline (context only)

## Deduplication & Load Summary

- **2020–2025 DPR PUR overlap (zero double-counting):** All 195 product-month rows for 2020–2025 (`33,029.27` lb AI) are already in `public.applications` as unmapped `source='pur'` rows under permit-based operator IDs (`48194800284`, `48214800284`, `48234800284`, `48254800284`).
  - **3 July 2025 rows** (`pur:2025:2725787`, `2725788`, `2725789`; `302.39` lb AI) are placed at `38.4710, -121.8733` (`loc_quality='low-corridor-midpoint'`, `acres=62.73`) using the July 3, 2025 Roadside Application Sheet (Putah Creek / Fox / Midway / Webber roads).
  - **192 remaining 2020–2025 rows** are enriched with `method='ground'`, `land_type='roadside'`, and `loc_quality='unmapped-countywide'` (no fabricated county centroid).
  - `48254800284` is added to `public.operator_names` as `SOLANO COUNTY PUBLIC WORKS`.
  - Pre-update state is preserved in `public._undo_solano_ukiah_20261228`.
- **2026 new rows (`source='cpra-solano-pw'`):** 32 product-month/sheet rows covering 147 reported applications and `3,237.319` lb AI (29 rows / 144 applications / `3,159.237` lb AI from the 2026 MSPUR XLSX, plus 3 rows / 3 applications / `78.082` lb AI from the May 21, 2026 Roadside Application Sheet which was omitted from the blank May 2026 MSPUR PDF).
  - **6 mapped rows** (`loc_quality='low-corridor-midpoint'`, `150.615` lb AI): May 21, 2026 (`38.3672, -122.0407`, `19.83` acres) and September 9, 2026 (`38.3963, -121.9647`, `18.36` acres).
  - **26 unmapped rows** (`loc_quality='unmapped-countywide'`, `3,086.704` lb AI): countywide monthly summaries with no road names.
- **Active ingredient convention:** Matches CDPR PUR by excluding `INERT INGREDIENTS` and leaving adjuvant rows (`ACTIVATOR 90`, `HASTEN-EA`, `BRANDT NO FOAM A`, `MSO CONCENTRATE WITH LECI-TECH`) with `NULL` active ingredient and `NULL` pounds. A product line sums every non-inert ingredient pound value and names the heaviest one. The committed rows were not regenerated. Live totals are being restated.
