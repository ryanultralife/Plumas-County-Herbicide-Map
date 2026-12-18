# Town of Paradise Public Works: Roadside Herbicide Records (CPRA #26-923)

Released by Town of Paradise (CPRA #26-923), retrieved 2026-12-18. Fourteen PDFs (486 pages total):

- 11 image-only scanned packets (`0081_001.pdf` through `0092_001.pdf`, 471 pages) containing 2020–2026 handwritten Town of Paradise Public Works Activity Sheets (dates, road-level locations, products, amounts) and MSPUR Non-Ag Monthly Reports (Permit `0407053`, Butte County)
- 1 two-page scanned 2026 contractor TELUS Agronomy MSPUR (`Spray report for Fall 2026.pdf`, March 2026 & November 2026, Butte County Commodity 40 Right-of-Way)
- 2 No-Spray zone files (`No Spray Zones.pdf`, `Town of Paradise No Spray Map.pdf`)

Prepared, **not loaded** (`loaded: false`). Classification: **`needs_transcription`** (471 scanned pages of 2020–2026 handwritten activity sheets + MSPUR packets; `Spray report for Fall 2026.pdf` transcribed as county-level monthly summary).

| File | Rows | What |
|---|---:|---|
| `paradise-pw-file-manifest.csv` | 14 | sha256, page counts, text-layer counts, document type, year coverage, and privacy status |
| `paradise-pw-fall-2026-contractor-mspur.csv` | 7 | transcribed March & November 2026 contractor MSPUR lines (Butte County, Commodity 40 Right-of-Way) |
| `normalize_summary.json` | — | machine-readable summary and transcription queue note |

## PUR Overlap & Transcription Priority

- **Priority 2026 net-new:** `0092_001.pdf` (34 pages, image-only) covers 2026 Paradise PW MSPURs and daily activity sheets, which are not in CDPR PUR 2020–2025. `Spray report for Fall 2026.pdf` (2 pages, transcribed here) is also net-new 2026, though county-level only (no road names).
- **2020–2025 (`0081_001.pdf`–`0091_001.pdf`, 437 pages):** Monthly MSPUR totals overlap CDPR PUR 2020–2025 (Butte County, Permit `0407053`), while the handwritten daily Activity Sheets add road-level locations if transcribed later.
- **Location precision:** County-level for MSPURs; road-level inside the untranscribed handwritten Activity Sheets. **Confidence:** High for the transcribed Fall 2026 MSPUR.

## Privacy

- **Strictly withheld (manifest only, never extracted):** `No Spray Zones.pdf` (12 pages of private resident street addresses) and `Town of Paradise No Spray Map.pdf`.
- **Withheld from transcribed CSV:** Individual contractor operator name, street address, phone number, and license number on `Spray report for Fall 2026.pdf`.
- Staff names on handwritten Activity Sheets are never extracted.

## Reproduce

`python data/incoming/2026-12/normalize_paradise_pw.py <raw folder>` (requires PyMuPDF).
