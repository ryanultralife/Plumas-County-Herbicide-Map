# Mariposa County: non-ag monthly summary report, January 2026

Released by Mariposa County (request 26-1697), received 2026-12-14. One 2-page monthly report ("MSPUR Non-Ag, Non-Prod Ag") accepted by DPR on 2026-02-09.

Prepared, **not loaded**.

| File | Rows | What |
|---|---|---|
| `mariposa-monthly-summary-2026-01.csv` | 16 | product lines for 2026-01, 95 applications (sum of lines equals the reported total) |

## What it is

Filed by a pest-control business with no permit number (N/A) and commodity 40 (rights of way). It does not say which customer or road the work was for, so it cannot be tied to a public works agency or a place: **county-level only, confidence medium** that it is public rights-of-way use. Quantities are in quarts and ounces as reported; pounds are not derived.

## Privacy

Dropped: the business address, phone and license number. The business name is kept as in other monthly summaries.

## Reproduce

`python data/incoming/2026-12/normalize_mariposa_pw.py <raw folder>` (needs poppler's pdftotext).

## Load (pending IO recovery)

None: no permit number, so no roster; no site, so no map rows.
