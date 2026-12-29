# St. Tammany Parish, LA structural pest control service reports (2026-12-29)

Tracker id: la-st-tammany-parish-herbicide.

77 Orkin service reports for seven St. Tammany Parish Government facilities, 2026-02-04 to 2026-12-21. Each facility has 11 monthly visits. The reports cover structural pest control at buildings. They include no roadside, park or drainage herbicide work.

## Staged records

Staging source 181, `la_st_tammany_parish_structural_pest_control_2026`, holds 77 unmapped rows, one per service report, covering 79 product lines. The Louisiana page is unchanged.

| Product | Active ingredient | Lines |
|---|---|---:|
| Alpine WSG Insecticide | Dinotefuran | 52 |
| Patrol | Lambda-cyhalothrin | 20 |
| Phantom Termiticide-Insecticide | Chlorfenapyr | 5 |
| Intice Thiquid Ant Bait | Sodium tetraborate decahydrate | 1 |
| Intice 10 Perimeter Bait | Orthoboric acid | 1 |

The 77 spray lines give the volume of diluted spray mix, so those quantities are kept as written and out of totals. The two bait lines are product amounts.

## Precedent

Los Alamos County, NM structural pest control invoices were not staged because they named no product or amount. These reports do, so they are staged. The same privacy handling applies: facility names only.

## Reference, outside totals

`st-tammany-la-service-reports.csv` lists each visit and its service charge, $6,435.00 in all.

## Overlap

No staged Louisiana source covers St. Tammany Parish. No facility has two reports on the same day.

## Privacy

Customer and contact names, street addresses, phone numbers, emails, account and program numbers, technician and supervisor names, license numbers, signatures, photos and free-text comments are dropped.

## Build

`python3 normalize_st_tammany_la.py INTAKE_DIR`
