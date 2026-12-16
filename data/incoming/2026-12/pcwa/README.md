# Placer County Water Agency (PCWA): water quality sampling results 2018-2026 and watershed sanitary survey herbicide tables

Delivery retrieved 2026-12-15, in response to the records request of 2026-11-28 for raw and source-water
herbicide monitoring, the pesticide sections of the watershed sanitary surveys, and herbicide application
notices. The delivery has 11 files: ten sampling workbooks, one per system, and one 1,053-page PDF.
The raw files are not committed.

| File | Contents |
|---|---|
| `normalize_pcwa_wq.py` | Reads the raw delivery and writes the CSVs and summary below |
| `pcwa-wq-pesticide-herbicide-results.csv` | 586 rows: pesticide and herbicide results from the ten workbooks |
| `pcwa-wq-all-results.csv` | 8,689 rows: every workbook row, same columns |
| `pcwa-wss-canal-herbicide-application.csv` | 38 rows: Yuba/Bear Rivers WSS 2026 Update, Tables 4-1 to 4-4 (PDF pp728-730) |
| `pcwa-wss-land-pesticide-use.csv` | 210 rows: DPR pesticide-use summaries printed in the two surveys (PDF pp122, 737, 747) |
| `normalize_summary.json` | Row counts, per-analyte counts and check results from the last run |

## Sampling workbooks

Each workbook has one sheet: a title row, then the same 14 columns: Analyte Number, Analyte Name,
Sampling Date, Detected Level, Less Than, RL, Counting Error (+/-), MCL, DLR, Unit, Lab Sample ID, Lab,
ELAP, Method. Nine workbooks are titled "Treated Water Quality Sampling Results". The American River
workbook is titled "American River Raw Water Quality Sampling Results", so it is the only raw-water data
in the delivery (`water_type` = `raw`). The workbooks give no sampling-point name or coordinates beyond
the system, so rows are keyed by system only.

| System | Water type | All rows | Pesticide/herbicide rows | Herbicide rows | All-row dates |
|---|---|---|---|---|---|
| Alta | treated | 1,039 | 65 | 19 | 2018-02-12 to 2026-11-05 |
| American River | raw | 953 | 60 | 20 | 2018-02-13 to 2026-09-29 |
| Applegate | treated | 918 | 58 | 19 | 2018-02-12 to 2026-11-05 |
| Auburn | treated | 861 | 59 | 19 | 2018-05-09 to 2026-08-13 |
| Bowman | treated | 832 | 59 | 19 | 2018-02-14 to 2026-10-05 |
| Colfax | treated | 913 | 59 | 19 | 2018-02-12 to 2026-11-05 |
| Foothill | treated | 847 | 60 | 20 | 2018-02-13 to 2026-10-02 |
| Monte Vista | treated | 907 | 59 | 19 | 2018-02-12 to 2026-08-06 |
| Sunset | treated | 900 | 62 | 19 | 2018-08-14 to 2026-09-29 |
| Weimar | treated | 519 | 45 | 20 | 2018-01-29 to 2026-11-05 |
| **Total** | | **8,689** | **586** | **193** | **2018-01-29 to 2026-11-05** |

No workbook row was excluded. Every row has either a detected level or a "<" flag, never both.

### Columns

`system`, `water_type` (treated/raw, from the sheet title), `source_file`, `source_row` (Excel row),
`analyte_number`, `analyte_name`, `pesticide_group`, `pesticide_basis`, `sampling_date` (ISO),
`detected_level`, `less_than`, `rl`, `counting_error`, `mcl`, `dlr`, `unit`, `result_status`
(detect / non_detect), `lab_sample_id`, `lab`, `elap`, `method`.

Values are copied as delivered. Numbers keep their delivered precision; text such as `.5` in MCL and DLR
stays text. `<` in `less_than` is kept as delivered, and `rl` is the delivered RL. A non-detect means the
analyte was not detected at or above the RL, not that it is absent. In the pesticide/herbicide subset every
non-detect has an RL. Across all analytes, 154 non-detects have no RL (mostly 1,2,3-trichloropropane,
hydroxide, surfactants, carbonate alkalinity and color).

`lab_sample_id` is the laboratory's sample number. `source_file` is the delivered workbook name.

### Pesticide and herbicide subset

The subset holds 32 analytes: 16 herbicides and 16 other pesticides (insecticides, soil
fumigants/nematicides, one fungicide and one pesticide intermediate). `pesticide_group` and
`pesticide_basis` give the class. **All 586 results are non-detects ("<"); there are 0 detections.**

| Analyte | Group | Rows | Detect | Non-detect | RL (ug/L) | Dates |
|---|---|---|---|---|---|---|
| GLYPHOSATE | herbicide | 31 | 0 | 31 | 25 (2019), 5 (2022-2025) | 2019-08-13 to 2025-07-22 |
| DIQUAT | herbicide | 30 | 0 | 30 | 4 (2019, 2022), 0.4 (2024-2025) | 2019-03-11 to 2025-07-22 |
| LASSO (alachlor) | herbicide | 12 | 0 | 12 | 0.2 (EPA 505), 1 (EPA 507) | 2024-08-08 to 2025-07-22 |
| 2,4-D | herbicide | 10 | 0 | 10 | 10 | 2024-08-08 to 2025-07-22 |
| 2,4,5-TP | herbicide | 10 | 0 | 10 | 1 | 2024-08-08 to 2025-07-22 |
| ATRAZINE | herbicide | 10 | 0 | 10 | 0.25 | 2024-08-08 to 2025-07-22 |
| SIMAZINE | herbicide | 10 | 0 | 10 | 0.25 | 2024-08-08 to 2025-07-22 |
| BENTAZON | herbicide | 10 | 0 | 10 | 2 | 2024-08-08 to 2025-07-22 |
| DALAPON | herbicide | 9 | 0 | 9 | 10 | 2024-08-08 to 2025-07-22 |
| DICAMBA | herbicide | 1 | 0 | 1 | 1.5 | 2024-08-14 |
| DINOSEB | herbicide | 10 | 0 | 10 | 2 | 2024-08-08 to 2025-07-22 |
| ENDOTHALL | herbicide | 10 | 0 | 10 | 45 | 2024-08-08 to 2025-07-22 |
| MOLINATE | herbicide | 10 | 0 | 10 | 0.5 | 2024-08-08 to 2025-07-22 |
| THIOBENCARB (BOLERO) | herbicide | 10 | 0 | 10 | 1 | 2024-08-08 to 2025-07-22 |
| PICLORAM | herbicide | 10 | 0 | 10 | 1 | 2024-08-08 to 2025-07-22 |
| PENTACHLOROPHENOL | herbicide (wood preservative) | 10 | 0 | 10 | 0.2 | 2024-08-08 to 2025-07-22 |
| BHC-GAMMA, CHLORDANE, ENDRIN, HEPTACHLOR, HEPTACHLOR EPOXIDE, METHOXYCHLOR, TOXAPHENE | insecticide | 10 each | 0 | 10 each | 0.01 to 0.5 | 2024-08-08 to 2025-07-22 |
| CARBOFURAN, OXAMYL | insecticide | 10 each | 0 | 10 each | 5 | 2024-08-08 to 2025-07-22 |
| 1,2-DIBROMO-3-CHLOROPROPANE, ETHYLENE DIBROMIDE | fumigant/nematicide | 10 each | 0 | 10 each | 0.01, 0.02 | 2024-08-08 to 2025-07-22 |
| 1,3-DICHLOROPROPENE, TRANS-1,3-DICHLOROPROPENE | fumigant/nematicide | 88 each | 0 | 88 each | 0.5 | 2018-08-06 to 2026-08-26 |
| CIS-1,3-DICHLOROPROPENE | fumigant/nematicide | 87 | 0 | 87 | 0.5 | 2018-08-06 to 2026-08-26 |
| HEXACHLOROBENZENE | fungicide | 10 | 0 | 10 | 0.01 | 2024-08-08 to 2025-07-22 |
| HEXACHLOROCYCLOPENTADIENE | pesticide intermediate | 10 | 0 | 10 | 1 or 0.05 | 2024-08-08 to 2025-07-22 |

Herbicide results run from 2019-03-11 to 2025-07-22. The pesticide/herbicide subset runs from 2018-08-06 to
2026-08-26. Each system has 19 or 20 herbicide results: glyphosate and diquat about every three years, and
the synthetic organic chemical panel once, in August 2024 (Sunset in July 2025).

**Not analyzed in any workbook:** triclopyr, aminopyralid and imazapyr. Also absent: hexazinone, clopyralid,
AMPA (glyphosate degradate), sulfometuron-methyl, diuron, oxyfluorfen and bromacil. Several of these
(triclopyr, imazapyr, hexazinone, aminopyralid, clopyralid) appear in the forestry pesticide-use tables of the
surveys in the same delivery.

### All-analytes CSV

`pcwa-wq-all-results.csv` is included. It has 8,689 rows (about 1.7 MB), the same columns, and no personal
data. It keeps the non-pesticide results in context, for example COPPER, FREE: 88 results, 3 detections,
highest 3.24 ug/L. Copper matters because PCWA treats its canals with copper-based aquatic herbicides.
`pesticide_group` is blank for analytes outside the subset.

### Anomalies and notes

- Monte Vista has one DICAMBA result (2024-08-14) and no DALAPON result. The other nine systems each have
  one DALAPON result and no DICAMBA. Both are kept as delivered.
- American River (raw) and Foothill each have two LASSO results on the same date, one by EPA 507 (RL 1) and
  one by EPA 505 (RL 0.2), with different lab sample IDs. Both are kept.
- Glyphosate RL is 25 ug/L in 2019 and 5 ug/L from 2022. Diquat RL is 4 ug/L in 2019 and 2022 and 0.4 ug/L
  in 2024-2025. Both are below the state DLR (25 and 4 ug/L).
- Some RL values are below the DLR (for example atrazine RL 0.25, DLR .5). They are kept as delivered.
- Outside the subset, four pairs of rows share system, analyte, date and lab sample ID but come from
  different labs with different results: arsenic at Applegate, Colfax and Monte Vista, and iron at Monte Vista,
  all on 2020-08-11. In each pair one lab reports a detection and the other a non-detect, except Monte Vista
  arsenic, where both are non-detects. All are kept in the all-analytes CSV.
- Method is blank for older rows. Analyte Number is text for turbidity (0100) and some field or ether
  analytes (C033, C034, C253).
- The Weimar workbook file name is misspelled "Treateed" in the delivery. The sheet title is spelled correctly.
- The treated-water results may overlap the state drinking-water (EDT) extract summarized in
  `data/water/placer.json`. That overlap has not been checked, and nothing is deduplicated.

## PDF (1,053 pages)

- p1: the records request.
- pp2-636: American River Watershed Sanitary Survey 2023 Update (December 2023).
- pp637-1053: Yuba/Bear Rivers Watershed Sanitary Survey 2026 Update (October 2026).

Page numbers below are PDF page numbers; the printed page label is given where useful.

### Extracted: canal aquatic herbicide use, Yuba/Bear WSS 2026 Update, Section 4

`pcwa-wss-canal-herbicide-application.csv`, 38 rows, one per table entry:

- **Table 4-1** (p728, page 4-5): 19 permanent herbicide application points in the PCWA canal system.
  `may_affect_pcwa_wtp` = yes marks the 8 points with footnote 1.
- **Table 4-2** (p728): PCWA herbicide application 2021-2025, 3 products: Algimycin PWF (gal), Cutrine-Plus
  (gal), Harpoon Granular (lbs). All three are copper-based.
- **Table 4-3** (p728): NID herbicide application 2021-2025, 7 products, including the glyphosate products
  Aquamaster, Rodeo and Round Up Custom.
- **Table 4-4 and Table 4-4 Cont'd** (pp729-730, pages 4-6 and 4-7): 9 canal / water treatment plant
  entries, with products, active ingredients and the application note as printed.

A dash ("-") in a year column is kept as "-" in `y2021`..`y2025`. The survey says PCWA used copper-based
herbicides in the study period and NID used copper-based herbicides, a sodium carbonate peroxyhydrate
algaecide and glyphosate-based herbicides (p909). These are annual totals by product. They are not
application events and have no dates or locations.

### Extracted: DPR pesticide-use summaries in the surveys

`pcwa-wss-land-pesticide-use.csv`, 210 rows, one per chemical, land use and year. These are county or
watershed totals from DPR Pesticide Use Reporting, as printed in the surveys. They are not PCWA data:

- American River WSS 2023, Table 4-10 (p122, page 4-34): forested lands, pounds, 2017-2021, 16 chemicals.
  Blank cells are kept blank.
- Yuba/Bear WSS 2026, Table 4-7 (p737, page 4-14): pastureland and rangeland in Nevada County, pounds,
  2019-2023, 9 chemicals, plus the printed "Total Annual Pounds" row.
- Yuba/Bear WSS 2026, Table 4-11 (p747, page 4-24): forest lands in Nevada County, pounds, 2019-2023,
  7 chemicals. Dashes are kept as printed; `pounds` is blank for blanks and dashes.

### Not extracted: PCWA aquatic pesticide monitoring reports, American River WSS 2023 appendix

PDF pp574-636 hold PCWA's annual reports under the Statewide General NPDES Permit for aquatic pesticide
discharges (Order 2013-0002-DWQ). They include cover letters (2019, 2020, 2021), 2019 and 2020 monitoring
data summaries (Freeman, Antelope and Shockley canals; dissolved copper), and field monitoring sheets plus
dissolved-copper sample tables for the Shirland and Shirland Stub canals for 2022, 2023, 2024, 2025 and
2026. Pages 584-586 are images with no text layer. The sheets are forms, not tables: each event has
background, event and post-event samples, with site coordinates, the product's laboratory result (dissolved
copper) and signature lines naming applicators and supervisors. Some table rows carry placeholder dates
(12/30/1899) and one date is mistyped (7/29/20025). These pages were **not transcribed**, because a
reliable extraction would need page-by-page checking of form layouts and scanned pages, and the forms
carry staff names. They are described here only.

The surveys also state that there were no detects of glyphosate in the raw and treated water of the
American River water supply (American River WSS, p147) and no detects of glyphosate in the Yuba/Bear
River water supply (Yuba/Bear WSS, p742), and "No detects of any applied chemicals at the WTPs"
(Yuba/Bear WSS executive summary, p665).

## Confidence

- Workbook results: **high**. Every value in both CSVs was compared back to the source cell (0 mismatches).
- Canal herbicide tables and DPR use tables: **high**. They were transcribed from the page images, and the
  script checks each row against the PDF text when pdftotext is available; any mismatch stops the run.
- Locations: none. The workbooks have no sampling-point field, and the application points in Table 4-1 are
  names only.

## Load

Nothing is loaded. No database change and no map change. These are water-quality results, not pesticide
use records, so they are not meant for the applications table. Any later use on the site would be a
separate change.

Reproduce (from the repo root):
`python data/incoming/2026-12/pcwa/normalize_pcwa_wq.py <delivery folder with the 10 xlsx and the PDF>`
