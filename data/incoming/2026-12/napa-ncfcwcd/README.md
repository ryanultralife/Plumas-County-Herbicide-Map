# Napa County Flood Control & Water Conservation District (NCFCWCD): Aquatic Herbicide Application Logs & Monitoring (2020–2026)

Released by Napa County (CPRA #26-2007), retrieved 2026-12-18. Eleven PDFs covering NCFCWCD's Stream and Watershed Maintenance Program under Statewide General NPDES Permit CAG990005 (Water Quality Order 2013-0002-DWQ):

- 7 text-layer Annual Monitoring Reports (2020–2026) with Table 1 annual herbicide summaries, Appendix A dated application logs, and receiving-water chemical monitoring tables
- 3 scanned contractor agreements (Hanford A.R.C., Recon Environmental, Frye Restoration)
- 1 scanned 2014 Aquatic Pesticide Application Plan (APAP)

Prepared, **not loaded** (`loaded: false`). Classification: **`loadable_applications`**.

| File | Rows | What |
|---|---:|---|
| `napa-ncfcwcd-file-manifest.csv` | 11 | sha256, page counts, text-layer counts, and category for all 11 PDFs |
| `napa-ncfcwcd-applications-2020-2026.csv` | 356 | dated, named-waterbody application rows from Appendix A (286 herbicide, 69 adjuvant, 1 row with blank product in 2025 source PDF) |
| `napa-ncfcwcd-annual-summaries-2020-2026.csv` | 14 | Table 1 annual totals reconciled against Appendix A sums |
| `napa-ncfcwcd-receiving-water-monitoring.csv` | 42 | Pre/During/Post treatment Glyphosate and Imazapyr receiving-water monitoring summary rows |
| `normalize_summary.json` | — | machine-readable summary and QA counts |

## PUR Overlap & Load Notes

- **2026 (81 rows: 46 Glyphosate = 1,402.18 oz / 10.95 gal; 8 Imazapyr = 83.20 oz / 0.65 gal; 27 adjuvant rows):** 100% net-new; not in CDPR PUR 2020–2025.
- **2020–2025 (275 rows):** Named-waterbody and reach precision (e.g., Napa River OVOK, South Wetlands, JFK Park, Tulocay Creek, Milliken Creek, Hopper Creek, Conn Creek, Bale Slough, Bear Creek) that county-level non-ag PUR summaries lack. Check for county-total overlap with non-ag PUR 2020–2025 before loading alongside PUR.
- **Location precision:** Named waterbody and reach (no coordinates or PLSS in source; nothing geocoded or fabricated). **Confidence:** High.
- **Quantities:** Preserved in exact delivered units (`mix_gallons`, `concentrate_oz`).

## Source QA Notes

- **2023 Appendix A (17 rows):** Embedded raster table image on page 7, transcribed visually. Imazapyr sums to 289.92 oz (2.27 gal), matching Table 1 exactly. Glyphosate rows sum to 293.12 oz (2.29 gal); the source PDF's own Excel SUM printed 241.92 oz (1.89 gal), omitting the final 51.2 oz row on 2023-09-27.
- **2025-10-21 (Pratt Ave, Tree of Heaven, 7.92 oz):** Product cell is blank in the source PDF and left blank here.
- **2026 Table 1:** The 2026 report's Table 1 repeated the 2025 totals (9.31 gal Glyphosate, 2.06 gal Imazapyr) verbatim; Appendix A holds the actual 2026 log (10.95 gal Glyphosate, 0.65 gal Imazapyr).

## Privacy

Excluded before writing: staff names, contact emails/phones, and laboratory Attn lines and street addresses.

## Reproduce

`python data/incoming/2026-12/normalize_napa_ncfcwcd.py <raw folder>` (requires PyMuPDF).
