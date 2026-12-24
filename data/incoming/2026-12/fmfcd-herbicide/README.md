# Fresno Metropolitan Flood Control District: first rolling production (received 2026-12-23)

- Source: Fresno Metropolitan Flood Control District, California Public Records Act request of 2026-12-04 (records tracker id `fmfcd-herbicide`). The District's counsel sent the first production on 2026-12-23 with a one-page cover letter.
- Raw files are held outside git and are not committed, because the forms carry contractor names, signatures and free-text comments. `fmfcd-herbicide-file-manifest.csv` lists both PDFs with page counts and SHA-256.
- Status: **loaded in part (2026-12-24).** 154 of the 217 counted records are placed at basin centroids and loaded; see Load below.

## What the production is

One scanned PDF of 237 pages. Every page is an image, so each page was rendered and read by OCR (tesseract) and then read from the page image, because the handwriting does not OCR reliably.

| Pages | Document type |
|---|---|
| 233 pages | District "Pesticide Use Report" forms, filled in by hand by contractors. Two layouts: 121 on the facilities form and 112 on the rural-forms layout that also has agreement and work order numbers. Each form gives contractor, facility, treatment type, dates of application, acreage or treatment boundary, application method, chemicals used and quantity of chemicals used. |
| 3 pages (41, 54, 62) | "Aquatic Pesticides Permit Applicator Log" forms |
| 1 page (40) | Basin acreage table "2025 Undeveloped Basin Vegetation Spraying", attached to the page 39 report |

All reports are vegetation control. No EPA registration numbers are written on any form.

Pages 226-237 are second copies of pages 214-225 (same facility, work order, dates, acreage and products).

## Files

| File | Content |
|---|---|
| `fmfcd-herbicide-page-transcription.psv` | One line per page, as read from the page image ('|' separated). Input to the normalizer. Contractor names, signatures, and the comments, BMP and weather lines are not transcribed. |
| `fmfcd-herbicide-applications.csv` | 236 rows, one per report or applicator-log page: facility as written, facility code, dates, acres, method, products and quantities as written, work order or file number, agreement number, flags, confidence |
| `fmfcd-herbicide-area-parts.csv` | 403 rows, one per acreage part written on a form (boom / hand, aquatic / non-aquatic / terrestrial, mix) |
| `fmfcd-herbicide-products.csv` | 803 rows, one per product listed on a form, with the amount or rate as written and its basis |
| `fmfcd-herbicide-basin-table.csv` | 27 rows from the page 40 table (basin code and acres) |
| `fmfcd-herbicide-file-manifest.csv` | Source PDFs |
| `normalize_summary.json` | Counts and sums |

Regenerate from the repo root:

    python3 data/incoming/2026-12/normalize_fmfcd.py

## Records and date range

- 236 report rows. `record_status`:
  - **record**: 217
  - **duplicate copy**: 12 (pages 226-237)
  - **possible duplicate**: 5. Page 41 (aquatic log, 21.89 acres) matches page 39. Pages 211, 212 and 213 repeat the facility, work order and acreage of pages 200, 197 and 198. Page 193 repeats page 185 (same facility, work order, acreage and date). These are kept as rows and left out of the counts below.
  - **no application**: 2. Pages 54 and 62 are aquatic logs for a dry water body, with area, volume and mix all 0.
- Application dates on the 217 counted records run from **2020-03-09 to 2026-07-02**. 6 counted records have no date written (pages 32, 36, 76, 80, 82, 83); the date is left blank.
- Counted records by start year: 2020: 29; 2021: 25; 2022: 50; 2023: 21; 2024: 27; 2025: 34; 2026: 25; no date: 6.
- The request asked for 2020-present. The production has records for every year 2020-2026, but it is not known whether it holds every report for those years.

## Acres

- Counted records: **1,711.19 acres** as written, summing the acreage parts on each form. With the 5 possible duplicates it is 1,749.99 acres.
- Page 11 has no acreage written.
- On pages 177, 178 and 182 one area is written as "worth" (for example "100.4 worth") instead of acres. Those parts are kept as written and not counted as acres.
- Where a form splits acreage by boom and hand, or by aquatic and non-aquatic, the parts are summed for `acres_total`; the parts are in the area-parts file.
- Page 40 table: Unit B lists 13 basins adding to 12.77 acres, matching its printed total. Unit A lists 14 basins adding to 10.97 acres, but its printed total is 9.12. The values are kept as printed and the mismatch is not resolved. The table total printed for both units is 21.89 acres, which matches page 39.

## Products and active ingredients

Products listed on the counted records (number of records):

| Product as written | Records | Active ingredient |
|---|---|---|
| Glyphosate (product name as written) | 133 | glyphosate |
| Triclopyr (product name as written) | 121 | triclopyr |
| Milestone | 77 | aminopyralid |
| Esplanade 200 SC | 70 | indaziflam |
| AquaMaster (aquatic glyphosate) | 68 | glyphosate |
| Garlon 3A (aquatic triclopyr) | 50 | triclopyr |
| Roundup / Roundup Custom | 14 | glyphosate |
| Method | 11 | aminocyclopyrachlor |
| Methylated seed oil (MSO) | 61 | adjuvant |
| Activator 90 | 56 | adjuvant |
| No Foam A | 47 | adjuvant |
| Nonylphenol surfactant | 17 | adjuvant |
| Dyne-Amic | 11 | adjuvant |
| Dye | 1 | adjuvant |

The active ingredient for a trade name is the ingredient on that product's label; it is not written on the forms. "Aquatic glyphosate" and "aquatic triclopyr" are recorded as AquaMaster and Garlon 3A only when the form says aquatic; otherwise the generic name is kept as written.

## Amounts

Most forms write **mix rates** (for example "Milestone 7 oz/acre", "Activator 90 2 qts/100 gal water"), not the amount used. `amount_basis` in the products file says which:
- `rate per acre` or `rate per 100 gal water`: a rate as written.
- `as written (total or rate not stated)`: an amount with a unit but no basis written. Some of these are clearly totals (for example gallons on pages 7, 39 and 75-96), others look like rates with "/acre" left off (for example pages 51-65). They are not reclassified.
- `combined total for the herbicides, not split by product`: pages 140-151 give one amount for glyphosate and triclopyr together. It is not split.
- blank: no amount written for that product.

Because rates and totals are mixed and units differ, no single total of product used is given. The amounts as written are in the products file. Where the unit is written as "g" (pages 7, 126, 127, 130, 136) it is kept as "g (as written)".

## Confidence

**Medium.** The forms are handwritten scans. Each page was read from the page image and the transcription was checked against the images, but handwriting leaves some readings uncertain; those are flagged in `flags`. Illegible or blank fields are left blank.

## Not produced yet, per the cover letter

The cover letter says this is the District's first production of responsive, non-exempt records, that some records may be subject to exemptions, and that "additional records, as needed, will be made available on a rolling basis as they are identified and reviewed." It gives no list of withheld records and no dates for later productions. The District's December 14, 2026 letter said it anticipated a cost estimate once the volume was known; no cost estimate is in this production.

## Privacy

Facility codes and facility names only. Contractor, applicator, staff and signatory names, signatures, and the free-text comments, BMP and weather lines are not included. On pages 220 and 221 (and their copies 232 and 233) the facility line carried a qualifier that could be a personal name; only the facility code FCC is kept.


## Load (2026-12-24)

154 of the 217 counted records were placed and loaded into `public.applications`. The other 63 counted records are not loaded because their facility could not be matched to a location with confidence.

### Facility locations

`fmfcd-facility-locations.csv` is the crosswalk from each facility code (or facility as written, where no single code is given) to a location. It lists facility codes, basin acres and coordinates only.

- **Source:** the District's public ArcGIS feature service "FMFCD Layers" (Fresno Metropolitan Flood Control District storm drainage facilities), https://services.arcgis.com/Z7HrzLV55ji5SaOw/ArcGIS/rest/services/FMFCD_Layers/FeatureServer, layer 11 "FMFCD Basins" (181 basin polygons, field `BASIN`), read 2026-12-24.
- **Match rule:** the facility code equals `BASIN` exactly and the layer has one polygon for that code. The point is the polygon's area-weighted centroid, checked to fall inside the polygon. No match was made from similar names.
- **Matched:** 18 codes, 154 counted records (71.0% of 217): BDR 22, FCR 19, PCB 18, PEB 18, FCB 17, RCR 17, RCB 16, BY 12, DS 4, ADB 3, and DI, EK, DG, AK, AH2, EG, DN, DH1 with 1 each.
- **Not matched:** 63 counted records.
  - HCC 10, BDD 6, LDC 3, BPEB 1: the code is not in the basin layer or the other FMFCD layers checked.
  - ADC 7, BDC 7, PCC 7, FCC 3: channel codes. They appear only as a storm-drain drainage-area code (`DA`) on the Pipe layer, which describes the drainage area, not the channel, so they were not used. ADC 1-2, PCC 1-2 and PCC 1-3 (1 each) add a segment label and have no exact code.
  - ADB/BX 8, ADB/BY 1: combined codes for two facilities, not a single basin code.
  - 7 records name several basins, a drain or weir, or no facility code (pages 26, 39, 65, 66, 84, 85, 170).
- Other sources checked: the District's 2024 Location Map and 2016 District Services Plan (no basin code locations), ArcGIS Online search for FMFCD layers, Fresno County GIS and City of Fresno GIS (no FMFCD basin layer found).

### Rows loaded

`fmfcd-applications-rows.csv` holds the 154 loaded rows in the `public.applications` column layout.

- One row per form (report page). `app_id` = `fmfcd:<source page>`, `source` = `cpra-fmfcd`, `region` = `san-joaquin-valley`, `county` = `Fresno`, `owner` = `Fresno Metropolitan Flood Control District`, `status` = `completed`, `activity` = `vegetation control`, `pulled` = 2026-12-23 (production received).
- `date` = start date as written; `year` from it. 4 loaded records have no date written (pages 36, 76, 82, 83) and are stored with no year, so they are not on the map.
- `lat`, `lon` = basin centroid from the crosswalk. `loc_quality` = `approx-basin-centroid`: the point stands for the basin, not the sprayed spot. Some basins are large (BDR is 3,881 acres).
- `acres` = `acres_total` as written. `amount` and `unit` are empty: most forms write mix rates, not amounts used, and units differ, so no pounds were derived.
- `product` = products as written on the form. `active_ingredient` = the herbicide active ingredients listed for that form in the products file, joined with "; " in the order written. The active ingredient comes from each product's label, as recorded in the products file.
- `method` = method as written (for example "hand & boom", "boom 175"). These fall in the "other" bucket of `map_agg.meth`; blank methods fall in "unknown".
- `land_type` is empty (not stated on the forms).

**Dedupe:** no `fmfcd:` app_id or `cpra-fmfcd` row was in `public.applications` before the load. No owner named as a flood control or metropolitan district was found in `public.applications` or in `public.operator_names`, so no overlap with reported PUR rows was identified.

**Inserted:** 154 rows, `on conflict (app_id) do nothing`, one statement inside one guarded transaction. 150 are dated 2020-2026 and placed, in 18 map cells, one per basin. None of the 18 cells existed before.

**Map rebuild:** the live `map_agg` reads from `public._map_next_stage`. The 18 cells were computed from `public.applications` with the same expressions as `supabase/map_aggregate.sql` and added to `_map_next_stage` in the same transaction. `map_agg` was then refreshed concurrently once. `juris_agg` and `app_samples` were refreshed once each (not concurrently, because neither has a plain unique index). The District is not among Fresno's top owners in `juris_agg`, and `app_samples` ranks by amount, which is empty for these rows, so neither view shows a visible change.

| | before | after |
|---|---|---|
| `map_totals` mapped applications | 20,011,289 | 20,011,439 (+150) |
| `map_totals` cells | 43,676 | 43,694 (+18) |
| `map_totals` lb | 951,953,986 | 951,953,986 (0) |
| Fresno County mapped rows in `map_agg` | 1,888,019 | 1,888,169 (+150) |
| Fresno County cells in `map_agg` | 2,727 | 2,745 (+18) |

`CELLS_KEY` in `index.html` was bumped from `v24-angeles-nf-facts` to `v25-fmfcd`. County summary, operator coverage and the ingest log were updated.
