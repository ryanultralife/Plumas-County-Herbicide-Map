# North Tahoe Public Utility District: raw source-water monitoring results, 2023 and 2026

**Monitoring results, not applications.** Prepared, **not loaded** (`loaded: false`). Nothing here goes into `public.applications`, `staging.*`, `map_agg` or spray totals, and `CELLS_KEY` is unchanged.

Released by the North Tahoe Public Utility District on 2026-12-23 (3:44-3:52 PM PT, by email) in reply to the source-water monitoring request (tracker row `ntpud-source-water`).

## Request items

The request (sent 2026-12-01) asked, for 2018-01-01 to the present, for:

1. Raw or source-water monitoring results (Lake Tahoe intakes, wells, springs) for any herbicide or other pesticide analyte, with the sampling location. **Released:** three zip archives, one each for Carnelian Well, Park Well and the Tahoe Main Lake Intake.
2. Sections of the most recent watershed sanitary survey or source-water assessment that address pesticide or herbicide use. **Released:** the TWSA Watershed Control Program Annual Report 2025 (357 pages), sent as a shared link.
3. Notices of herbicide applications on land or water draining to the intakes or wells, and correspondence about testing for them. **No records:** the District said it has none.

## Verdict: monitoring, not applications

Every data file is a drinking-water laboratory report (Title 22 chemical / SOC panels) for a raw source sample, or the regional TWSA annual report. None of them records a pesticide application: there is no application date-place-product-amount record, no use report and no treatment log. The TWSA report discusses the Tahoe Keys aquatic weed Control Methods Test in narrative form only. It gives summary acreages for that project (21.1 acres of lagoons where pesticides were used in 2022, of which 14.4 acres were treated with endothall or triclopyr), but no application records, and it says the herbicides were not detected in Lake Tahoe or at the monitoring site closest to Lake Tahoe. Those figures are narrative context, not rows, and are not transcribed here.

**Confidence: high** that the release is monitoring only, and high on the transcribed values. The 2026 reports have a text layer. The 2023 reports are scans; their values were read by OCR and then checked against rendered page images. ND means not detected at or above the reporting limit, not a measured zero.

## Files in the release (raw files not committed)

| Released file | Pages | What it contains |
|---|---:|---|
| `Carnelian Well.zip` | | 2023 annual state report (111 pp.) with the Carnelian 2023 lab packages, three component lab PDFs whose pages repeat that report, a 1-page alachlor sheet, and the 2026 lab report `GII1053` (50 pp.) |
| `Park Well 2.zip` | | 2023 annual state report (101 pp.), two component lab PDFs that repeat it, a 1-page alachlor sheet, and the 2026 lab report `GII0821` (43 pp.) |
| `Tahoe Main Lake Intake 3.zip` | | 2023 annual state report (100 pp.), one component lab PDF that repeats it, a 1-page organohalide sheet, the 2026 `SOC's.pdf` (20 pp.), and a 2-page copy of our own request |
| `20251212_PW_TWSA_WCP_AnnualReport2025.pdf` | 357 | TWSA Watershed Control Program Annual Report 2025: turbidity and coliform summaries, potentially contaminating sources, consumer confidence reports (including the NTPUD 2024 report), weather and creek data. Narrative mention of the Tahoe Keys herbicide test; no NTPUD pesticide sample results |

17 PDFs in total, plus the 3 zip archives. Page-text comparison found that the component 2023 lab PDFs repeat pages of the annual state reports, so each result was transcribed once from the annual state report. `north-tahoe-pud-file-manifest.csv` lists SHA-256, size and pages for every released file. The raw files are held outside git (about 113 MB including the zip archives, and the lab reports carry sampler and analyst initials and names, and laboratory addresses and phone numbers).

## Output files

| File | Rows | What |
|---|---:|---|
| `north-tahoe-pud-monitoring-results-2023-2026.csv` | 175 | one row per pesticide/herbicide analyte result: site, water system, source ID, lab sample, sample date, analyte, class, result, reporting limit, units, method, laboratory, source file and page |
| `north-tahoe-pud-dioxin-tcdd-2023-2026.csv` | 5 | 2,3,7,8-TCDD (dioxin, EPA 1613B, pg/L), kept apart because it is not a pesticide |
| `north-tahoe-pud-file-manifest.csv` | 20 | released files with SHA-256, size, pages and role |
| `normalize_north_tahoe_pud.py` | | writes the CSVs from the transcribed values; pass the folder holding the released files to also write the manifest |
| `normalize_summary.json` | | counts and classification |

## Sites

System and source names only:

| Site | Water system | Source ID | Samples |
|---|---|---|---|
| Carnelian Woods Well (raw) | Carnelian Woods | CA3110023_001 | 2023-10-12, 2023-10-31, 2023-12-20, 2026-09-22 |
| Regional Park Well (raw) | Tahoe Main | CA3110001_005 | 2023-10-11, 2023-12-20, 2026-09-16 |
| National Ave intake (raw), Tahoe Main Lake Intake | Tahoe Main | CA3110001_003 | 2023-10-25, 2026-09-29 |

The 2026 Carnelian sample is labelled "001_Well 01" (source CA3110023_001), and the 2026 intake sample "003 National Ave".

## Results

- **175 pesticide/herbicide analyte results, 9 samples, 3 sites, 0 detections.** Every result is ND.
- By class: 90 herbicide, 6 pentachlorophenol (wood preservative / herbicide), 57 insecticide (organochlorine and carbamate), 10 soil fumigant (EDB, DBCP), 5 hexachlorobenzene, 5 hexachlorocyclopentadiene, 2 3,5-dichlorobenzoic acid.
- Sample dates run from 2023-10-11 to 2026-09-29. The request asked for 2018 to present, but the release has results only from 2023 and 2026 (the routine Title 22 SOC sampling rounds).
- Rows per sample: Park Well 2023-10-11: 28; Park Well 2023-12-20: 3; Park Well 2026-09-16: 28; Carnelian 2023-10-12: 26; Carnelian 2023-10-31: 11; Carnelian 2023-12-20: 2; Carnelian 2026-09-22: 35; National Ave 2023-10-25: 28; National Ave 2026-09-29: 14.
- **Herbicides tested:** 2,4-D, 2,4-DB, 2,4,5-T, 2,4,5-TP (Silvex), acifluorfen, alachlor, atrazine, bentazon, dalapon, DCPA, dicamba, dichloroprop, dinoseb, diquat, endothall, glyphosate, molinate, picloram, simazine, thiobencarb, pentachlorophenol. Not every herbicide was run at every site: the 2026 National Ave sample covered only the chlorinated acid herbicides (EPA 515.4, 14 analytes).
- **Glyphosate:** ND in all 5 samples (reporting limit 5.0 ug/L in 2023; 25 ug/L in 2026).
- **Dioxin (2,3,7,8-TCDD):** 5 results, none detected. The 2023 reports print "DL= <value>" and the 2026 reports "ND < <value>"; both are copied as printed. No dioxin result was released for the National Ave 2026 sample.

## Notes and limits

- Laboratories: McCampbell Analytical and North Coast Laboratories (2023), BSK Associates and Weck Laboratories (2026), Ceres Analytical Laboratory (dioxin). Reporting limits differ by laboratory and year and are copied as printed.
- QC, blank, spike and surrogate rows, PCBs/Aroclors, phthalates, VOCs, metals and general chemistry are not transcribed.
- Only samples from raw sources are in the release; no treated or distribution samples with pesticide results were included.
- No results were found for 2018-2022 or for 2024-2025.

## Privacy

The committed files hold system, well and intake names only. Sampler, analyst and laboratory staff names and initials, addresses, phone numbers and the District's mailing address in the raw reports are not copied.

## Tracker

`data/records_requests.json` row `ntpud-source-water` was already `delivered` (received 2026-12-23). This PR adds a note that the release was normalized as monitoring results and not loaded.
