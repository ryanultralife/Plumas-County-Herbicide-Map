# CVRWQCB PRA 279 — Dec 14, 2026 Timber Herbicide NOIs (`SprayMap Files.zip`)

Prepared, **not loaded** (`loaded: false`). Companion to existing passive-sampler (`cvrwqcb-pra279-sampling-results.csv`) and Dec 17 CFIP/VMP (`cvrwqcb-pra279-cfip-vmp-plans.csv`) outputs in this folder; existing files are untouched.

## Classification
- **Overall:** `reference_or_monitoring_only`
- All 25 files under `SprayMap Files/Notifications/` (2018–2026) are **planned timber herbicide Notices of Intent (NOIs)** submitted to the Central Valley Regional Water Quality Control Board (Region 5) Forest Activities Program — primarily Sierra Pacific Industries (Camino, Martell, Tahoe, Northern Sierra districts), UC Berkeley Center for Forestry (Blodgett Forest), and THP/NTMP filings.
- NOIs represent *planned* spray windows and herbicides, **not confirmed application reports**, and are therefore not loadable into `public.applications`. Confirmed applications for 2020–2025 appear in statewide CDPR PUR.

## Files Added
| File | Contents |
|---|---|
| `cvrwqcb-pra279-timber-nois-2018-2026.csv` | 25 normalized NOI records (2018: 1, 2019: 1, 2020: 5, 2021: 5, 2022: 3, 2023: 6, 2024: 2, 2026: 2) |
| `cvrwqcb-pra279-timber-nois-file-manifest.csv` | SHA-256 manifest of all 41 files in `SprayMap Files.zip` |
| `timber_nois_normalize_summary.json` | Machine-readable counts and classification summary |

## Privacy & QA
- Private individual landowner/forester names, Water Board staff names, emails, phone numbers, and street addresses are stripped.
- Outlook `.msg` files are inventoried by filename and SHA-256 only (no email headers/bodies extracted).
