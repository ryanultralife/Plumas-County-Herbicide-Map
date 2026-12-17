# Central Valley Water Board (Region 5) PRA 279: 2021-2022 passive-sampler herbicide results

Delivery of 2026-12-14 from the Board's Forest Activities Program, in response to PRA 279. This folder
covers only the water-sampling part of that delivery. The timber herbicide notices of intent in the same
delivery are planned use, need OCR, and are held (not normalized).

**These are passive-sampler (Chemcatcher) results, not stream water concentrations.** The samplers sat in
the water for about 7 to 14 days and the laboratory analyzed the sampler extract. The values are reported in
ug/L, but they cannot be read as the concentration in the stream, and they are not comparable with grab-sample
results.

| File | Contents |
|---|---|
| `normalize_cvrwqcb_pra279_sampling.py` | Reads the raw delivery (not committed) and writes the CSV and summary below |
| `cvrwqcb-pra279-sampling-results.csv` | 40 rows: 8 samples x 5 analytes, one row per sample and analyte |
| `normalize_summary.json` | Row counts and check results from the last run |

## Samples and events

| Event | Deployed | Retrieved | Lab sampled date | Samples |
|---|---|---|---|---|
| 2021-06 | 2021-06-18 | 2021-06-25 | 2021-06-25 | S1, S2 (field); TBS (trip blank) |
| 2022-03 | 2022-03-30 | 2022-04-13 | 2022-04-13 | S4 (field); TBS (S4), lab id "S3 - TBS Grab" (trip blank) |
| 2022-10 | 2022-10-31 | 2022-11-14 | 2022-11-16 | S5, S8 (field); TBS3 (trip blank) |

Analytes: clopyralid, hexazinone, imazapyr, oxyfluorfen, triclopyr. **Glyphosate was not analyzed** in any
event. The summary workbook notes that the 2021 protocol did not account for glyphosate needing a different
sampling disk.

For the October 2022 event the laboratory reports the sampled date as 2022-11-16, while the field notes and
the summary workbook give the retrieval date as 2022-11-14. Both are kept (`date_retrieved`, `lab_sampled_date`).
The chain-of-custody sheet inside that lab report shows the date range 10/31-11/16.

## Results

| Sample | Type | Hexazinone (ug/L) | All other analytes |
|---|---|---|---|
| S1 (2021-06) | field | 5.3 (E-01) | non-detect |
| S2 (2021-06) | field | 100 (E-01, diluted 10x) | non-detect |
| TBS (2021-06) | trip blank | non-detect | non-detect |
| S4 (2022-03) | field | non-detect | non-detect |
| TBS (S4) (2022-03) | trip blank | non-detect | triclopyr 0.31 (reporting limit 0.25); others non-detect |
| S5 (2022-10) | field | 8.5 (diluted 5x) | non-detect |
| S8 (2022-10) | field | 16 (diluted 10x) | non-detect |
| TBS3 (2022-10) | trip blank | non-detect | non-detect |

Hexazinone was detected in 4 of the 5 field samples. The two 2021 hexazinone detections carry qualifier
E-01, "estimated value above the calibration range". Every other field result is a non-detect.
Reporting limits differ by sample because some extracts were diluted for matrix interference (qualifier
M-04): limits range from 0.02 to 100 ug/L. The March-April 2022 samples carry qualifier O-09, received
after the recommended holding time. Some oxyfluorfen results carry BS-04 (QC recovery outside limits,
sample accepted on the remaining QC).

**Trip-blank flag.** The March-April 2022 trip blank has a triclopyr detection of 0.31 ug/L, just above its
0.25 ug/L reporting limit. It is flagged in the CSV `qc_flag` column. A detection in a trip blank may
indicate contamination for that event. The field sample from the same event (S4) was non-detect for
triclopyr.

## Locations

Only the three 2022 field sites have deployment coordinates in the field notes:

| Sample | Latitude | Longitude |
|---|---|---|
| S4 (2022-03), Stanislaus NF Site #1 | 37.985104 | -120.019679 |
| S5 (2022-10), SPI Site #1 | 38.65796354162666 | -120.66255989411755 |
| S8 (2022-10), SPI Site #2 | 38.653958731780435 | -120.66532793364168 |

15 rows (3 sites x 5 analytes) carry these coordinates, with `location_status` = `coordinates_from_field_notes`.
The 2021 sites S1 and S2 are shown only in photographs in the field report. They are **not** placed from the
photos: the 15 rows for S1, S2 and the 2021 trip blank have blank lat/lon and `location_status` =
`no_location`. Trip blanks are not sites and have no location (10 more rows), so 25 rows are `no_location`.

## Lab matrix label

For both 2022 events, the receiving laboratory's cover sheet labels the matrix "Solid", while the
analyzing laboratory's report labels it "Water" and reports results in ug/L. The 2021 reports say "Water".
The CSV records this in `lab_matrix`.

## Summary workbook vs lab reports

Every result in the Board's summary workbook matches the laboratory reports (checked by the script, which
stops on any mismatch). Differences that are not result mismatches:

- The summary headers give one detection limit per analyte (for example hexazinone 0.20 ug/L). The lab
  reports show higher limits for diluted samples (S2 hexazinone 2.0, S5 0.10, S8 0.20) and lower limits
  for the undiluted October 2022 trip blank. The CSV uses the limit printed for each sample in the lab report.
- The summary calls the March-April 2022 trip blank "TBS (S4)"; the lab report calls it "S3 - TBS Grab".
- The summary gives 2022-11-14 as the retrieval date for the October 2022 event; the lab reports 2022-11-16
  as the sampled date.
- The summary spells some chemical names differently from the lab reports; the CSV uses the lab spelling.

## Confidence

Medium. Values were transcribed by hand from the laboratory report pages and every value was checked by eye
against those pages. The script also confirms each value against the summary workbook, and, for the two lab
reports with a text layer (2021-06 and 2022-10), confirms that each detected value appears in the lab text.
The March-April 2022 lab report is a scan with no text layer, so its values rest on the visual check and the
workbook comparison. Coordinates are copied as written in the field notes; their accuracy is not checked.

## Load

Nothing is loaded. No database change and no map change. The raw delivery, including emails and photos,
is not committed.

Reproduce (from the repo root):
`python data/incoming/2026-12/cvrwqcb-pra279/normalize_cvrwqcb_pra279_sampling.py <delivery folder containing Sampling/>`

---

## Supplemental Delivery — 2026-12-17: Planned Herbicide Use in CFIPs and VMPs/CalVTP

**Status: Not loaded.** All 17 distinct projects represent **planned or proposed** herbicide treatments (zero confirmed applications), and none specify herbicide active ingredients, product names, or application poundages — every notification defers exact chemical prescriptions to a future licensed PCA (RM-30 recommendation) and County Agricultural Commissioner permit / Notice of Intent.

### Source Archives
Four zip files verified against `cvrwqcb-pra279-cfip-vmp-file-manifest.csv` (25 inner files total: 21 PDFs totaling 183 pages [16 text-layer, 5 image-only scans inspected via OCR], 3 DOCXs, 1 MSG; raw files not committed):
- `1_CFIPHerbicide_Files.zip` (15 files, 69 PDF pages) — 7 CFIP projects (`8FG25311`, `8FG25314`, `8GG25314`, `8FG25315`, `8FG25317`, `8FG25318`, `8GT17379`) + 1 TCRCD fuels-reduction folder (`Tenaya-Moc-FRP`).
- `2_CFIPHerbicide_Files.zip` (7 files, 68 PDF pages) — 5 distinct CFIP projects (`8GA23307` [delivered twice as two duplicate 8-page scanned PDFs, deduplicated to 1 row], `8GA23333`, `8GA23358`, `8GA24313`, `8GG22302`) + 1 CVRWQCB comment letter on TCRCD's `Jamestown-Rd-VTP`.
- `3_CFIPHerbicide_Files.zip` (2 files, 27 PDF pages) — 2 CFIP projects (`8GA23332` Young Life, `8GG25311` Yosemite Mountain Ranch, LTD).
- `4_CFIPHerbicide_Files.zip` (1 file, 19 PDF pages) — 1 CFIP project (`8FG26301` Pulaski Forest Products LLC).

### Summary & Mappability
- **17 distinct projects** across 7 California counties: Tuolumne (5), Yuba (4), El Dorado (2), Nevada (2), Placer (2), Calaveras (1), Mariposa (1).
- **15 mappable** (6 with explicit lat/lon + PLSS; 9 with PLSS section only), **2 non-mappable** (`Tenaya-Moc-FRP` has topo maps only with no coordinates/PLSS in text; `Jamestown-Rd-VTP` is a comment letter with no location or acreage).
- **Planned herbicide acreage**: **691.4 acres** explicitly specified for herbicide practices across 13 projects (plus up to **124.7 acres** of combined multi-practice footprints on `8FG25314` [42.7 ac] and `8GA23332` [82 ac], for **816.1 acres** upper-bound planned footprint; `8GA23333` plans 2 entries on 43 ac = 86 cumulative treated acres).
- **Active ingredients**: 0 named herbicide active ingredients or products. Borax (stump fungicide for root rot) is mentioned in 2 files (`8FG25318` planned; `8GA23358` historical 2022–2023).
- **Not loadable to `public.applications`**: These are pre-treatment CEQA/agency notifications without confirmed application dates, chemicals, or poundage. They are retained as a structured planned-treatment reference table (`loaded=false`).

### Privacy & Withheld Data
- **10 private individual / family-trust landowners** are withheld as `Private landowner (withheld)`. Business, nonprofit, and public-agency operators (`Tuolumne County Resource Conservation District`, `Stephen J. Wampler Foundation`, `California Reforestation Inc.`, `Young Life (Woodleaf Camp)`, `Yosemite Mountain Ranch, LTD`, `Pulaski Forest Products LLC`) are retained.
- Agency staff names, RPF/PCA personal names, contact details (emails, phone numbers), street addresses, email headers/signatures from the `.msg` file, and raw archive filenames containing private landowner surnames are excluded from all committed files. Inner files are verified in `../normalize_cvrwqcb_pra279_cfip.py` by SHA-256 prefix.

### Files
- `cvrwqcb-pra279-cfip-vmp-file-manifest.csv` — zip-level SHA-256 manifest (preserved).
- `cvrwqcb-pra279-cfip-vmp-plans.csv` — normalized 17-project table (`loaded=false`).
- `cfip_vmp_normalize_summary.json` — machine-readable summary (`loaded=false`).
- `../normalize_cvrwqcb_pra279_cfip.py` — reproducible normalizer script.
