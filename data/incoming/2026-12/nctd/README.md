# NCTD (North County Transit District), PRR 2026-3267: contractor pesticide use at NCTD sites, 2022-2026

Not loaded. Nothing here is in the database.

## What it is

The release is a 141-page PDF of one contractor's monthly chemical usage logs for several customers
(San Diego airport, Solar Turbines, Signature Flight and others) plus the contract 24006 file set.
Only the rows for NCTD sites are taken. The other customers' rows are out of scope.

| File | Rows | What it is |
|---|---|---|
| nctd-station-use-lines-2023-2026.csv | 211 | One row per NCTD site line: 196 lines from 33 handwritten DPR-PML-060 monthly summary reports (Jun 2023 - Nov 2026) and 15 lines from 3 handwritten "Record of Pesticide Use" sheets (Oct 2023, Nov 2023, Jan 2024). Product is Ranger Pro on every line. |
| nctd-santa-fe-station-log-2022-2026.csv | 57 | The "Santa Fe NTCD Station" line (site code C-634, later C-681) of the typed monthly usage logs, Sep 2022 - Nov 2026. Split by date and product where a line lists two dates. |
| nctd-appendix-g-spray-zones.csv | 15 | Contract 24006 Appendix G: no-spray and limited-spray zones on the Coaster corridor, by mile post. |
| nctd-appendix-h-estimated-acreage.csv | 49 | Contract 24006 Appendix H: weed spray estimated acreage, mile-post segments for on-track and off-track areas of the Sprinter and Coaster subdivisions, plus two yards. |
| normalize_summary.json | | Counts, per-report checks and SHA-256 of the source files. |

The scanned sheets have no text layer. Their values are transcribed in the normalizer, and every row
keeps its PDF page number.

## Amounts and units

Amounts are fluid ounces of product as written. The DPR sheets circle "OZ". Pounds of active
ingredient are not derived. The areas on the NCTD sheets are square feet, although the handwritten
sheets head that column "Acres Treated". On the DPR sheets, column B holds the site name where the
form expects the registration number, so no registration number is given.

The DPR lines mostly follow 8 oz and 4,000 sq ft per application. Exceptions are flagged in flags.

## Dates

The DPR reports and handwritten sheets give only the month and year of use (date_precision = month).
The Santa Fe station lines give a day.

## Checks and anomalies

- DPR header "total number of applications" differs from the sum of the lines on 2 of 33 reports:
  Apr 2024 (page 43, header 14, lines 16) and Dec 2024 (page 68, header 14, lines 16).
- Jul 2023 (page 19): Oceanside transit 24 oz for 4 applications and Escondido transit 8 oz for 2.
  Jul 2025 (page 85): Rancho del Oro 24 oz for 2 applications. These do not follow 8 oz per application.
- Apr 2024 (page 43): Escondido transit center 24 oz, 3 applications, 11,000 sq ft.
- Feb 2024 (page 37) lists O.T.C. twice and Sep 2026 (page 127) lists Escondido transit center twice.
  Both are kept as written.
- No station sheet is in the PDF for Aug 2023, Sep 2023, Dec 2023, Jan 2025, Feb 2025 or Apr 2025.
- Santa Fe station: Oct 2022, Nov 2022, Feb 2023 and Nov 2024 are listed with 0 (no use reported).
- The Jul 2023 typed log (page 20) is headed 6/30/2023, but its lines carry July dates.
- The Apr 2026 typed log (page 114) lists the Santa Fe line with date 3/21.
- The Sep 2026 typed log (page 130) lists the Santa Fe line with date 8/16 and 8 oz, the same as the
  Aug 2026 line. It is kept and flagged as a possible repeat.
- The Oct 2026 typed log appears twice (pages 132-133 and 134-138). The second copy's Santa Fe line
  (page 137) is excluded.
- There is no typed log for Jan 2025, Feb 2025 or Jun 2026 in the PDF.

## Mappability

The rows name stations, transit centers and operation yards, but carry no coordinates, mile posts or
section. 200 of the 211 station lines have a normalized site name. The other 11 are kept as written
because the name is generic or unclear: Administration Building, Berry creek station, Coast Highway,
College station, and the Sprinter operation / operations / station lines. Site names can be matched
to public station locations later; no coordinates are added here. Appendices G and H give mile posts
only, with no coordinates.

## Confidence

- Santa Fe station log: high (typed log, text layer, checked against the page images).
- Station use lines: medium (handwritten scans, transcribed by eye).
- Appendices G and H: high (native docx and xlsx tables).

## Not included

Appendix F (approved pesticides, herbicides and adjuvants list) is a 2015 preliminary draft, headed
"Appendix E" on the page. Its table cells wrap over several lines and could not be extracted cleanly,
so it is left out rather than published with mixed cells. The contract, amendments, option letter and
appendices A-E are not used.

## Privacy

Applicator names, "report prepared by" signatures, license numbers, phone numbers and the
contractor's address are not in any output. Raw files are not committed.

## Reproduce

python data/incoming/2026-12/normalize_nctd.py <raw folder>

Needs pdftotext (poppler-utils) and openpyxl.

## Load (pending IO recovery)

No application rows are prepared for applications, and no operator roster is written, so no map_agg
rebuild or CELLS_KEY bump follows. Any later use needs a decision on how station-level rows without
coordinates are shown.
