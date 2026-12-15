# Coachella Valley Water District (CVWD): spray records release, triage and machine-readable parts

Released by CVWD (request 26-692), received 2026-12-14 and 2026-12-15. 113 PDFs, 102 unique by content, 2,118 pages. Prepared, **not loaded**: no ingest, no CELLS_KEY change, no database writes.

Almost all of it is scans of handwritten spray sheets with no text layer. Those are **not transcribed** here; the effort to do so is estimated in `../cvwd-triage.md`.

| File | Rows | What |
|---|---|---|
| `cvwd-document-inventory.csv` | 113 | every delivered file: group, period, pages, text layer yes/no, byte-identical duplicate of which file |
| `cvwd-page-types.csv` | 1,811 | page type for each page of the unique scanned files, from keyword matching on sampled OCR (no page text kept) |
| `cvwd-label-products.csv` | 6 | product labels with a text layer: product, registrant, registration number as printed, stated active ingredient |
| `cvwd-program-procurement.csv` | 8 | gallons procured per year (2021, 2022, 2024; 2023 "N/A") from the scanned 2026 Pesticide Safety Program |
| `normalize_summary.json` | | counts |

## Confidence

- Inventory, page counts, duplicates and label registration numbers: **high** (read from the files and their text layers).
- Periods taken from file names: **high** for the month, **not checked** against the handwritten dates inside. Five undated scan files carry a period read by eye from the first sheet's handwritten date only (2025-03, -05, -06, -07, -08): **medium**; one more (1 page) is undated.
- Page types: **medium**. About 33 pages (some upside down) did not match any keyword on an upright OCR pass and are listed as "other".
- Procurement table: **high** for the printed numbers (typed text, checked against the page image). These are purchases the program calls "historical procurement", **not applications**. "Alligare" is how the program writes it; item 6 of its product list is Ecomazapyr 2 SL made by Alligare, so that is the presumed product (medium).

## What is not in the repo, on purpose

Handwritten applicator signatures and operator names, the program's approver and administrator names, manufacturer and emergency phone numbers and addresses on the labels, truck and work-order numbers, and the raw PDFs.

## Overlaps inside the release

Eleven files are byte-identical copies (see `duplicate_of_doc_no`). Beyond that, page-image similarity (not byte identity) shows two bundle files that largely repeat other files: the April-June 2024 bundle (81 pages = 39 + 28 + 14 pages of the separate April, May and June 2024 files) and the January-March 2024 bundle (41 pages = 17 + 24 pages of the separate January and March files). Confidence medium. The fiscal-year 2024 compilation also looks similar to several 2024 monthly files; that overlap is unresolved.

## Reproduce

`python data/incoming/2026-12/normalize_cvwd.py <raw folder> [--classify [--cache <dir>]]` (needs poppler; `--classify` also needs tesseract and takes about 10 minutes).

## Load (pending IO recovery)

None for this PR. If Lead picks transcription groups, those become new CSVs with their own normalizer and a roster-less, section-less county-level or named-channel load plan; see the triage doc for why most of these cannot be placed on the map yet.
