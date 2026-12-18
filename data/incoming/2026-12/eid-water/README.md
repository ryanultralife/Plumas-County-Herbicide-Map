# El Dorado Irrigation District (EID): Triennial Drinking Water SOC Monitoring (PRR-2026-272)

Released by El Dorado Irrigation District (PRR-2026-272), retrieved 2026-12-18. Ten PDFs:

- 9 text-layer BSK Associates Triennial Testing drinking-water Certificates of Analysis (2022 and 2025) for three EID water treatment plants: `EDHWTP` (El Dorado Hills), `R1WTP` (Reservoir 1), and `RAWTP` (Reservoir A)
- 1 June 2026 email PDF regarding a June 22, 2026 EID Board meeting on USFS Caldor Fire restoration activities in the Tahoe Basin (noting that EID's source-water herbicide residue testing across all 5 WTPs showed non-detect)

Prepared, **not loaded** (`loaded: false`). Classification: **`reference_or_monitoring_only`** (0 herbicide applications; drinking-water monitoring only).

| File | Rows | What |
|---|---:|---|
| `eid-water-file-manifest.csv` | 10 | sha256, page counts, WTP site, sample date, and category for all 10 PDFs |
| `eid-water-triennial-soc-results-2022-2025.csv` | 369 | SOC / herbicide / pesticide analytical results (EPA 504.1, 505, 515.4, 525.3, 547, 548.1, 549.2) |
| `normalize_summary.json` | — | machine-readable summary and detect counts |

## Findings

- **369 SOC / herbicide / pesticide analyte results** across 9 reports (2022-05-03 through 2025-08-12), including Glyphosate (EPA 547), Endothall (EPA 548.1), Diquat (EPA 549.2), Chlorinated Acid Herbicides such as 2,4-D / Picloram / Dalapon / Dicamba / Silvex (EPA 515.4), and Semi-Volatile Organics such as Atrazine / Simazine / Alachlor / Metolachlor (EPA 525.3).
- **0 detects (`0 / 369`)** across all 3 WTP intakes.
- **Location precision:** Water treatment plant intake. **Confidence:** High.

## Privacy

Excluded before writing: BSK laboratory `Report To` and `Sampled By` staff names, and all staff/USDA names, email addresses, and phone numbers from the June 2026 board meeting invitation email.

## Reproduce

`python data/incoming/2026-12/normalize_eid_water.py <raw folder>` (requires PyMuPDF and poppler's `pdftotext`).
