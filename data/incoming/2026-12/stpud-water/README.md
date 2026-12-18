# South Tahoe Public Utility District (STPUD): Drinking Water Well SOC Monitoring (2018–2025)

Released by South Tahoe Public Utility District (PWSID `CA0910002`), retrieved 2026-12-18. Thirty-six text-layer Title 22 drinking-water well analytical lab reports (1,666 pages total, 2018–2025) plus a companion archive zip containing the exact same 36 PDFs.

Prepared, **not loaded** (`loaded: false`). Classification: **`reference_or_monitoring_only`** (0 herbicide applications; drinking-water well monitoring only).

| File | Rows | What |
|---|---:|---|
| `stpud-water-file-manifest.csv` | 36 | sha256, page counts, duplicate check, lab format, and SOC row count for all 36 PDFs |
| `stpud-water-soc-results-2019-2025.csv` | 1,576 | SOC / herbicide / pesticide analytical results across 25 unique well/sample IDs (2018-11-27 to 2025-06-30) |
| `normalize_summary.json` | — | machine-readable summary and detect counts |

## Findings

- **1,576 SOC / herbicide / pesticide analyte results** across 25 unique STPUD well/sample IDs (Airport, Al Tahoe, Arrowhead, Bakersfield, Bayview, Blackrock, Clement Ave, College, Elks Club, Glenwood, Helen Ave, Paloma, South Upper Truckee, Sunset, Valhalla, etc.) covering EPA 505, 515.4, 525.2, 531.2, 547 (Glyphosate), 548.1 (Endothall), 549.2 (Diquat), and 1613B.
- **0 detects (`0 / 1,576`)** (lab surrogate % recoveries and non-detect qualifier codes excluded/normalized).
- **Location precision:** Drinking-water well name. **Confidence:** High.

## Privacy

Excluded before writing: staff `Attn` names on laboratory cover pages and data sheets, and client/laboratory street addresses, phone numbers, and fax numbers.

## Reproduce

`python data/incoming/2026-12/normalize_stpud_water.py <raw folder>` (requires PyMuPDF).
