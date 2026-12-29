# City of Ukiah (PRA #26-261) — CPRA Release (2020–2026)

- **Agency:** City of Ukiah (Wastewater Treatment Plant, Permit `2300528`, plus municipal pest control contracts)
- **County:** Mendocino
- **Release received:** 2026-12-28
- **Files in release:** 35 PDFs (raw release files are not committed)
  - 3 MSPUR Non-Ag, Non-Prod Ag Monthly Reports for City of Ukiah WWTP (March 2025, April 2025, January 2026)
  - 2 City Council Resolutions (`CC Reso 2022-44`, `CC Reso 2023-19`; context only)
  - 3 Hunters Services Inc. Pest Control Agreements/Amendments (`1920234`, `2324-110`, `2324-110-A1`; context only)
  - 27 Invoice / `IV` PDFs (1 exact SHA-256 duplicate skipped: `Invoice 357107 8-13-24.pdf` == `IV 357107.pdf`; 17 short invoices catalogued as context; 9 multi-page packet files representing 6 unique quarterly invoices with scanned handwritten service slips logged in the transcription backlog)

## Deduplication & Load Summary

- **2025 DPR PUR overlap (zero double-counting):** March 2025 (`WEB254098195`, 2 lines, 12 applications) and April 2025 (`WEB254111579`, 3 lines, 4 applications) match 5 existing unmapped `source='pur'` rows in `public.applications` (`pur:2025:699720`, `699721`, `1054623`, `1054624`, `1054625`; `45.73` lb AI, `owner='23252300528'`).
  - All 5 existing rows are placed at the City of Ukiah Wastewater Treatment Plant (`39.1138, -123.1931`, `loc_quality='approx-facility-centroid'`, `method='ground'`).
  - `23252300528` is added to `public.operator_names` as `CITY OF UKIAH WWTP`.
  - Pre-update state is preserved in `public._undo_solano_ukiah_20261228`.
- **January 2026 new rows (`source='cpra-ukiah'`):** `WEB264264808` (Report Status: Ok, Submittal Status: Draft) adds 2 mapped rows (2 distinct applications, `0.700` lb AI: `0.687617` lb `GLYPHOSATE, ISOPROPYLAMINE SALT` from Cornerstone Plus + `0.012417` lb `FLUMIOXAZIN` from Chateau EZ Herbicide), placed at `39.1138, -123.1931` (`approx-facility-centroid`).

## Transcription Backlog

Six unique multi-page Hunters Services Inc. quarterly invoice packets (`364423`, `370328`, `374654`, `382214`, `388109`, `393570`, 20–44 pages each; 9 PDFs total counting overlapping `IV`/`Invoice` exports) contain scanned handwritten structural pest-control service slips across 18 municipal facilities. Products observed on legible slips include Contrac All-Weather Blox, Essentria IC3, ECO PCO WPX, and Up-Cyde Pro 2.0 EC; handwritten quantities cannot be OCR-extracted reliably and are held in the transcription backlog rather than guessed.
