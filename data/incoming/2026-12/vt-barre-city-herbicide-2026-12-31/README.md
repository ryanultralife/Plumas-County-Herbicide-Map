# City of Barre, Vermont: 13 product rows from 6 visits, 2023-2026

Prepared for the December 31, 2026 data batch. Nothing has been loaded. The SQL files are not test-run.

## What it is

One ZIP archive containing 7 digitally generated PDFs, 13 pages in all. Six are TruGreen work orders for Hope Cemetery (2023 and 2026). One is a job history from S & D Landscapes LLC for City Hall Park (2025).

## Rows

13 product rows from 6 visits, in vt_barre_city_pesticide_applications_2023_2026.csv:

- 2023: 8 product rows, 3 visits (May 19, July 3, September 1)
- 2025: 3 product rows, 2 visits (June 30, July 14)
- 2026: 2 product rows, 1 visit (June 6)

Count the 6 distinct application_id values: these are 13 product rows from 6 visits, not 13 applications.

| Date | File and page | Place | Product | Amount | Unit | In amount totals |
|---|---|---|---|---|---|---|
| 2023-05-19 | TruGreen Work Order - 05.19.2023.pdf, p. 1 | HOPE CEMETERY BARRE | BARRICADE 4FL (PRODIAMINE) | 60.5986 | FLOZ | yes |
| 2023-05-19 | TruGreen Work Order - 05.19.2023.pdf, p. 1 | HOPE CEMETERY BARRE | ESCALADE 2 (2,4-D,FLUROXYPYR,DICAMBA) | 151.5188 | FLOZ | yes |
| 2023-07-03 | TruGreen Work Order - 07.03.2023 - Lawn.pdf, p. 1 | HOPE CEMETERY BARRE | MERIT 2F (IMIDACLOPRID) | 2352.9229 | FLOZ | no |
| 2023-07-03 | TruGreen Work Order - 07.03.2023 - Lawn.pdf, p. 1 | HOPE CEMETERY BARRE | VISTA XRT (FLUROXYPYR) | 734.5275 | FLOZ | no |
| 2023-09-01 | TruGreen Work Order - 09.01.2023.pdf, p. 1 | HOPE CEMETERY BARRE | 19-0-2 0.069 TALSTAR (TCS) (NITROGEN,POTASSIUM,BIFENTHRIN) | 13319.9867 | LB | no |
| 2023-09-01 | TruGreen Work Order - 09.01.2023.pdf, p. 1 | HOPE CEMETERY BARRE | DISMISS (SULFENTRAZONE) | 3.6740 | FLOZ | yes |
| 2023-09-01 | TruGreen Work Order - 09.01.2023.pdf, p. 1 | HOPE CEMETERY BARRE | DRIVE XLR8 (QUINCLORAC) | 57.9993 | FLOZ | yes |
| 2023-09-01 | TruGreen Work Order - 09.01.2023.pdf, p. 2 | HOPE CEMETERY BARRE | VISTA XRT (FLUROXYPYR) | 7.3453 | FLOZ | yes |
| 2025-06-30 | Barre City hall park 2025.pdf, p. 1 | City Hall Park | Award Turf Fertilizer CAD208 32-0-5 90% Duration, .15% Dimension, .058% Acelepryn NAS 50# [Bag] | 1.8732782369146006 | 50# [Bag] | yes |
| 2025-06-30 | Barre City hall park 2025.pdf, p. 2 | City Hall Park | Loveland Chaser 2 Amine (oz) | 22 | oz | yes |
| 2025-07-14 | Barre City hall park 2025.pdf, p. 2 | City Hall Park | Loveland Chaser 2 Amine (oz) | 1 | oz | no |
| 2026-06-06 | TruGreen Work Order - 06.06.2026.pdf, p. 1 | HOPE CEMETERY BARRE | 32-0-5 ACELEPRYN .058% DIMENSION 0.19 90%SRN (NITROGEN,POTASH,CHLORANTRANILIPROLE,DITHIOPYR) | 6540.0000 | LB | yes |
| 2026-06-06 | TruGreen Work Order - 06.06.2026.pdf, p. 1 | HOPE CEMETERY BARRE | ESCALADE 2 (2,4-D,FLUROXYPYR,DICAMBA) | 100.0942 | FLOZ | yes |

## Amounts and totals

Amounts and units are kept as written. No pounds were calculated. Product pounds are not active-ingredient pounds.

Safe amounts are the per-product amounts marked yes above. Across different products they are 381.2302 FLOZ, 22 oz, 6540.0000 LB of product, and 1.8732782369146006 in the package description "50# [Bag]". These combine different products only within the same written unit; FLOZ and oz are not combined.

Spray mix volumes are separate from product amounts and belong to a whole spray service: May 19, 2023, 82.50 GAL; July 3, 2023, 2000.00 GAL (excluded from totals); September 1, 2023, 20.00 GAL; June 6, 2026, 54.50 GAL. Safe mix total: 157.00 GAL, counting each service once.

## Mapped

13 rows mapped, all approximately: 10 to Hope Cemetery and 3 to City Hall Park, Barre. Points are public reference locations for the named places, not exact spray points or treated areas. The cemetery coordinates are from its Wikipedia entry; the park coordinates are from a public park listing.

## Unclear and odd values

No value is illegible.

- TruGreen Work Order - 07.03.2023 - Lawn.pdf, page 1: property area "9680000 sqft"; broadleaf weed and grub control "2000.00 GAL", "3999996" sqft. Merit 2F "2352.9229 FLOZ"; Vista XRT "734.5275 FLOZ".
- TruGreen Work Order - 09.01.2023.pdf, page 1: property area "9680000 sqft"; Talstar "13319.9867 LB", "3999996" sqft. The service total is printed as "13319.99 LB".
- Hope Cemetery is published as 65 acres, which is smaller than 3999996 sqft. The three product amounts above and the July 3 mix are kept in the CSV and excluded from amount totals.
- TruGreen Work Order - 06.06.2026.pdf, page 1: property area "1090000 sqft", compared with "165000 sqft" on May 19, 2023. This is less than the published cemetery size, and the amounts are retained.
- Barre City hall park 2025.pdf, page 2, July 14, 2025: Loveland Chaser 2 Amine (oz), Inv.Qty "1", compared with "22" on June 30, 2025. Excluded from amount totals.
- Barre City hall park 2025.pdf, page 1, June 30, 2025: the Award Turf Fertilizer quantity is printed across three lines as 1.87327, 8236914 and 6006. It is stored as 1.8732782369146006. The unit column keeps "50# [Bag]".

The oversized values are preserved as recorded and flagged: 2000.00 GAL, 2352.9229 FLOZ, 734.5275 FLOZ and 13319.9867 LB, together with 3999996 sqft and the property area 9680000 sqft. On the three product rows with 3999996 sqft, amount_in_totals and mix_in_totals are false. No acres were calculated from 3999996 sqft; the acres fields are empty, and no area from this release is included in any total.

## Not counted

- TruGreen Work Order - 07.03.2023 - Grub.pdf, page 1: says the grub treatment was applied during the same visit as the regular lawn care application and refers to that invoice for materials. It lists no products. Not counted separately from the July 3 lawn work order.
- TruGreen Work Order - 08.24.2023.pdf: aeration and overseeding only.
- Plain 19-0-5 fertilizer on May 19 and July 3, 2023, and Anuvia fertilizer on July 14 and October 2, 2025. The October 2 entry records Anuvia as 75 [bag], an unusually large inventory quantity; it is not a pesticide row.
- City Hall Park on May 27, 2025: the task name mentions weed and grub control, but only a generic fertilization line is recorded. No pesticide product is listed.
- City Hall Park aeration and overseeding on May 27 and September 10, 2025.
- Prices, account numbers, names, license numbers, contact details and street addresses.

## Overlap

A read-only database check on December 30, 2026 found only Vermont right-of-way herbicide permits for Barre city and Barre town in staging.state_records. Those are permits for railroad and utility corridors, not dated applications at these two places. No matching Barre application was found in public.applications or staging.pending_applications.

## Second reading

All 7 files are typed digital PDFs with embedded text. No scanned or handwritten page was used, so no second reading is needed.

## Held

No completed pesticide row is held out of the CSV. Four product amounts are held out of amount totals, as described above.

## Question for the source

For the TruGreen work orders at Hope Cemetery, what are the correct treated areas in the SQFT column? The July 3, 2023 lawn work order and the September 1, 2023 Talstar entry record 3999996 sqft, and the property area is recorded as 9680000 sqft.
