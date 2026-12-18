# Nevada Irrigation District (NID) — Aquatic Pesticide Monitoring Results (2020–2025)

Prepared, **not loaded** (`loaded: false`).

## Classification
- **Overall:** `reference_or_monitoring_only`
- Water-quality monitoring results collected under the NPDES Aquatic Pesticide Permit (2020–2025) across Nevada County (104 rows) and Placer County (213 rows). These are **environmental water-monitoring samples**, not pesticide application records for `public.applications`.

## Files
| File | Contents |
|---|---|
| `nid-aquatic-pesticide-monitoring-2020-2025.csv` | 317 water-monitoring rows (2020: 57, 2021: 48, 2022: 48, 2023: 53, 2024: 57, 2025: 54) |
| `nid-file-manifest.csv` | SHA-256 manifest of all 7 raw PDFs (6 monitoring tables + 1 PRA response letter excluded from tabular output) |
| `normalize_summary.json` | Machine-readable counts and classification summary |

## Privacy & QA
- The `Employee` surname column is **completely stripped** from all 2020–2025 rows.
- PRA response letter correspondence is excluded from tabular output.
- Source PDFs contain a known latitude typo (`54°56'45"` instead of `38°56'13"`) on some Sailors Ravine rows in 2022–2025; raw DMS values are preserved verbatim without alteration.
