# Santa Cruz County pesticide use reports, request 26-1616

County release received 2026-12-30 for tracker `ca-santa-cruz-ag-pesticide-use-roster`.
Nothing was written to the database. No existing California row was changed.

## What the files contain

| File | Lines | Dates in the file |
|---|---:|---|
| Permit use report | 2,350 | Application end dates June 8, 2022 through July 1, 2022 |
| Monthly summary | 506 | All July 2022 |

The permit-use search was set from January 1, 2020 through July 1, 2022, and the monthly-summary search from January 2020 through July 2022. The rows themselves do not cover that span.

## Permit use reports

Matched narrowly to Santa Cruz CDPR PUR 2022 (county 44), permit-use records A and B, on date, section, registration, quantity, unit, treated area, site and permit.

| Result | Lines |
|---|---:|
| Already in state PUR | 2,344 |
| Accepted, not in state PUR, late-filed tests passed | 4 |
| Incomplete drafts, not loaded | 2 |

Of the 2,344 already in state PUR, 2,339 are accepted and 5 are rejected. The rejected lines are not loaded again.

The 4 accepted lines passed the late-filing tests: no line of the document matched, the permit had no CDPR rows that month, the report was filed more than 150 days after the application, and no nearby CDPR rows could be the same use. They total 12.89 lb of active ingredient, all on section centroids. They are prepared for `staging.pending_applications` as `cpra-santa-cruz-ag-late-filed`, batch `santa-cruz-ag-2026-12-30`, hold reason `awaiting_statewide_repair`. They are not added to application totals.

| Sheet row | Date | Product | Pounds AI |
|---|---|---|---:|
| 2265 | 2022-06-26 | Quintec | 1.26 |
| 2266 | 2022-06-26 | Serenade ASO | 0.68 |
| 2269 | 2022-07-01 | Heritage | 0.50 |
| 2309 | 2022-07-01 | Microthiol Special | 10.44 |

Microthiol Special 44420-1-AA is 80 percent sulfur in the CDPR product table. The 5,920 grams convert at that percent. No manufacturing-use product is in this file.

The 2 incomplete drafts are sheet rows 548 and 2315. They stay out of every total.

## Monthly summaries

Monthly summaries are countywide only. They are not points and are not added to application totals.

| Status | Lines |
|---|---:|
| Accepted, with use | 415 |
| Draft | 19 |
| Not yet accepted, zero use | 70 |
| Incomplete | 2 |

406 accepted lines match a July 2022 Santa Cruz CDPR monthly-summary row on registration, quantity and unit. Those 406 CDPR rows are the whole July 2022 rights-of-way and related monthly set for these products.

9 accepted lines match the July 2022 Santa Cruz monthly summaries already loaded from the earlier county release. They are already held.

1 accepted line does not match state PUR or that earlier load: sheet row 293, Advance 375A granular ant bait, 4 ounces, structural pest control. It stays countywide and outside application totals. It is not staged as an application.

Not-yet-accepted, draft and incomplete monthly summaries stay out of every total.

## Coverage against the request

The tracker asks for pesticide and herbicide records for all operators, 2020 to present: use reports other than the monthly summaries already released under #26-1481, monthly summaries from January 1, 2020 through June 30, 2022 and from December 1, 2026 to present, and pest control adviser recommendations.

This release has permit use reports only from June 8, 2022 through July 1, 2022, and monthly summaries only for July 2022. July 2022 monthly summaries were already in the earlier release, which covers July 2022 through November 2026. No pest control adviser recommendations are in the release.

Not in this release: permit use reports from January 1, 2020 through June 7, 2022 and from July 2, 2022 to present; monthly summaries from January 2020 through June 2022 and from December 2026 to present; pest control adviser recommendations.

The county's cover message says earlier records aren't retained and that the state pesticide department keeps the older ones. The remaining gap is July 2, 2022 to the present, which was requested and isn't in the export. That follow-up is written and waiting to be sent.

## SQL

The staging SQL is outside git because it carries owner ids. Expected insert: 4 rows, 12.89 lb.
