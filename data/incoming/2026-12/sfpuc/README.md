# San Francisco Public Utilities Commission — Hetch Hetchy Water & Power (#26-12220)

Prepared, **not loaded** (`loaded: false`).

## Classification
- **Overall:** `reference_or_monitoring_only` (permit-only; duplicates existing Tuolumne County OIN permit records).
- Verified both released PDFs (`HHWP-#306341v.PDF` for 2024 and `HHWP-#315922v.PDF` for 2025):
  - Both are Tuolumne County Agriculture Department Operator Identification Number (OIN) permits (`55-24-5535403` and `55-25-5535403`) issued to `CITY & COUNTY SAN FRANCISCO` for Sites `ZZZ998` (LANDSCAPE MAIN, 16.6 acres) and `ZZZ999` (RIGHTS OF WAY, 10 acres).
  - All 4 extracted permit-site rows are **confirmed duplicates** of Permit `5535403` already normalized in `data/incoming/2026-12/tuolumne/tuolumne-oin-permit-sites.csv`.
  - **Zero pesticide application records** appear in either PDF.

## Files
| File | Contents |
|---|---|
| `sfpuc-tuolumne-oin-permits-2024-2025.csv` | 4 permit-site rows with `duplicate_of_tuolumne_oin_csv = true` |
| `sfpuc-file-manifest.csv` | SHA-256 manifest of both raw PDFs |
| `normalize_summary.json` | Machine-readable verification summary |

## Privacy & QA
- Site street address, agency office addresses, phone/fax numbers, and signatures are stripped.
