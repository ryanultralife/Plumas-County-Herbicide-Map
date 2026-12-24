# City of Redding / Redding Electric Utility (PRR-2026-732, received 2026-12-24)

- Source: City of Redding / Redding Electric Utility (REU), California Public Records Act request PRR-2026-732 (records tracker id `reu-row-herbicide`), delivered via JustFOIA portal on 2026-12-24.
- Raw release (62 PDFs, 148 MB) is held outside git and is not committed, because the scanned contractor reports carry applicator names, license numbers, and free-text site comments. `redding-reu-file-manifest.csv` lists all 62 PDFs with categories, page counts, byte sizes, and SHA-256 hashes.
- Status: **loaded (2026-12-24).** 246 rows loaded into `public.applications` (`source = 'cpra-redding-reu'`, `owner = 'City of Redding'`).

## File Inventory (62 PDFs)

| Category | Files | Pages | Role |
|---|---:|---:|---|
| Parks 2026 MSPUR Non-Ag Monthly Reports (Mar–Nov 2026, incl. Jun late submittal) | 10 | 11 | Application data (76 product-month lines, 482 applications) |
| REU Substation Vegetation Control Reports (2020–2025) | 16 | 211 | Application data (97 herbicide treatments; 113 no-herbicide inspections/mechanical clearing; 1 blank page) |
| REU Veg Weekly Pole Vegetation Control Reports (2019–2022) | 3 | 82 | Application data (2,096 sprayed poles across 73 dates in 2020–2022, aggregated by treatment date) |
| Product Labels & Safety Data Sheets (Parks & Veg) | 26 | 309 | Reference only (not loaded) |
| REU Veg Billing Invoices (2019–2022) | 3 | 25 | Non-application invoices (not loaded) |
| REU Substation Purchase Order (`PO_PUR000357_4 Substation.pdf`) | 1 | 5 | Non-application contract (not loaded) |
| REU Non-Exempt Poles for Bid (2022) | 1 | 28 | Non-application bid list (not loaded) |
| Parks PCA Product Use Recommendation & Pole Clearing Map | 2 | 18 | Non-application recommendation/reference (not loaded) |

## Extraction, Locations & Confidence

1. **REU Substation Vegetation Control Reports (97 rows, 2020–2025, confidence: `medium`):**
   - Scanned handwritten forms; all 211 pages were rendered and visually transcribed (`redding-reu-substation-transcription.psv`).
   - Placed at exact WGS84 coordinates for all 12 City of Redding Electric Utility substations from the public ArcGIS Substations FeatureServer (`e735ea84afed42f29f72a4601d3c7617`), with `loc_quality = 'approx-substation-centroid'`. Street addresses, contractor/applicator names, license numbers, and free-text notes are withheld.
2. **Parks 2026 MSPUR Monthly Reports (76 rows, Mar–Nov 2026, confidence: `high`):**
   - Digital CalAgPermits monthly summary reports submitted to Shasta County (Permit #4500005); `09.2026MonthlyReport Parks.pdf` had broken PDF font encoding and was visually transcribed from the rendered page.
   - Note: `08.2026MonthlyReport Parks.pdf` was submitted 2026-09-02 with header `9/2026` and is dated `2026-08-01` per filename alongside the `09.2026` report submitted 2026-09-28.
   - Monthly summaries do not list individual parks or parcels; placed at City of Redding centroid (`40.586540, -122.391675`) with `loc_quality = 'low-city-centroid'`.
3. **REU Veg Weekly Pole Vegetation Control Reports (73 date-summary rows covering 2,096 sprayed poles, 2020–2022, confidence: `medium`):**
   - Typed scanned tables read with Tesseract OCR (`Recommendation A`: Landmark XP, Esplanade 200SC, Rodeo at 28 oz/pole). 12 OCR dates read as `4/31/2022` on pages 6, 7, and 10 of the 2022 report were corrected to `1/31/2022`.
   - REU pole numbers have no public GIS layer; aggregated by treatment date (one row per date, pole count noted in `project`) and placed at City of Redding centroid with `loc_quality = 'low-city-centroid'`.

## CDPR PUR Overlap & Dedupe Decision

- **Parks 2026 MSPUR (76 rows):** Zero overlap with CDPR PUR; Shasta County PUR in `public.applications` covers 2020–2025 only.
- **REU Substations (97 rows, 2020–2025) & Veg Pole Clearing (73 rows, 2020–2022):** In Shasta County CDPR PUR 2020–2025, `activity = '40'` (Rights of Way) has 2,873 rows, of which **95.2% (2,735 rows) have no coordinates (`lat IS NULL`)** and carry no operator or substation identity. Even where contractor monthly PCO totals feed into Shasta's unmapped PUR Rights-of-Way totals, none of those rows map to the 12 REU substations or identify City of Redding.
- **Zero pounds double-counting:** `amount` and `unit` are left blank (`NULL`) on all 246 loaded rows (product volumes and mix rates are not converted to lbs AI), so `map_totals().lbs` is unchanged.

## Load Summary

- Loaded into `public.applications` via `build/normalize_redding_reu.py` -> `redding-reu-applications-rows.csv`: **246 rows**, 0 duplicates.
- Updated `public._map_next_stage` and refreshed `public.map_agg` concurrently:
  - `map_totals()`: mapped `20,011,439` -> `20,011,685` (`+246`), cells `43,694` -> `43,707` (`+13`), lbs `951,953,986` (unchanged).
- `index.html` `CELLS_KEY` bumped to `map_agg:v26-redding-reu:n,lbs,acres,c,ai,src,owners,meth,n_approx`.
