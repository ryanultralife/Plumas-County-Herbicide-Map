# Town of West Hartford, Connecticut: annual pesticide product totals, 2020-2025

Prepared for the December 31, 2026 data batch. Nothing has been loaded. The SQL files are not test-run.

## What it is

Six scanned Commercial Applicator Pesticide Use Summary Reports, one for each year from 2020 through 2025, released by the Town of West Hartford Department of Public Works. All 15 pages were checked as images.

**Each of the 47 rows is a yearly total for one product. None is a single application.** Do not count these as 47 applications. The forms do not give individual application dates or the number of applications. Those fields are blank, and the reporting period is January 1 through December 31 of each year.

## Entries and totals

| Year | Pages checked | Yearly product totals | Product pounds (not active-ingredient pounds) | Product gallons | Certification date as written |
| --- | ---: | ---: | ---: | ---: | --- |
| 2020 | 2 | 6 | 5,520 lbs | 7.5 gal | 12/16/20 |
| 2021 | 2 | 8 | 5,540 lbs | 10.4 gal | 12/12/21 |
| 2022 | 2 | 12 | 12,491.34 lbs | 36.17 gal | 12/1/22 |
| 2023 | 3 | 7 | 12,762.57 lbs | 31 gal | 1/29/24 |
| 2024 | 3 | 7 | 2,800 lbs (partial; row 1 excluded) | 27 gal | 1/29/25 |
| 2025 | 3 | 7 | 15,924.91 lbs | 9.75 gal | 1/5/26 |
| All years | 15 | 47 | 55,038.82 lbs (excludes 2024 row 1) | 121.82 gal | |

The forms give each amount under "Total Amount of Pesticide Used Before Diluting" and mark gal or lbs. Each row preserves the product name, amount and unit as written. The CSV also has separate numeric columns, which remove thousands separators for calculation only.

These sums combine different products that use the same unit. Product pounds are **product pounds, not active-ingredient pounds**. Most of that weight comes from products whose names include fertilizer figures, such as 30-0-10. The generic pounds field and all active-ingredient fields are blank; none of these amounts belongs in an active-ingredient total. Percentages appearing within product names remain part of those names.

No form reports a separate active-ingredient quantity, a mix quantity, an application rate or acres. All of those fields are blank.

## Excluded from totals

2024 annual report, page 2, row 1: Country Club product, EPA registration 961-428, is written **10,0150 lbs**. Both readings found the same text. The row remains visible with that amount exactly as written. Its numeric amount fields are blank, and it is excluded from every total. The 2024 product-pound total covers only the other 2024 rows. See question-draft.md; the question has not been sent.

No other row is excluded. All 47 rows are included in the prepared CSV and load SQL.

## Mapped

0 mapped. Latitude and longitude are blank. The reports identify the Town of West Hartford as the reporting organization but give no treated locations. The county field is blank because the forms do not state a county.

## Precedent

Follows New York City Local Law 37 annual totals, 2020-2025 (nyc_ll37_herbicide_agency_product_annual): record_kind is unmapped_annual_total, coordinates are empty, and product gallons and product pounds are stored separately as reported products, not active ingredients. Its state page registration uses kind summary, and its new-data log entry uses kind other with unit annual total rows.

docs/counting-rules.md puts annual totals under log kind other, outside application totals. As with the Nevada annual use summaries, counts_toward_totals is summary. The unusual amount follows Nevada's handling of suspect amounts: retain the written value and exclude it from totals.

## Other notes

- The 2024 and 2025 covers write the years as 24 and 25. These match the years of the supplied reports and are expanded only in the normalized period fields.
- The 2020, 2021 and 2022 reports were certified on December 16, 2020, December 12, 2021 and December 1, 2022, before the end of their stated calendar years. Their amounts are retained as reported and flagged. Certification dates are stored separately and are not application dates.
- The 2022 and 2023 reports give identical amounts for the first two products: 10,072.17 lbs and 1,540.40 lbs. GrubGone! G is 778.77 lbs in both 2022 and 2025. These are separate annual reports, so each year's entry is retained and flagged.
- Cover pages contain reporting and contact information. Certification pages are not separate usage records. The boxes for "no pesticides were applied" and usage reported by another supervisor are unchecked on all six covers.

## Overlap

A read-only check on December 30, 2026 found no West Hartford records for 2020-2025 in staging.state_records, staging.pending_applications or public.applications, and no matching source in staging.sources. The Connecticut record without a county is a 2024 U.S. Army Corps of Engineers hydrilla treatment at Dart Island State Park.

## Second reading

A second reading from enlarged page images was written down before comparing it with the recorded first reading. There was one difference: 2023 annual report, page 2, row 1, product name. The first reading put a space between .067% and .235%; the second reading did not. A closer look confirmed there is no space, and the prepared row has none. Amounts, units, EPA product registration numbers and dates agreed.

## Privacy

Files are identified by year only. Personal names, initials, contacts, addresses, personal license numbers and personal certification marks were left out. EPA numbers retained here identify products only.

## Source integrity

There are six source files, so the single source-level checksum in the load SQL is blank. Each row stores the checksum of its own report.

- 2020 annual report: SHA-256 b1a2c0e9c81fac51eab9c292c4dd48339de6ec1d80ae13b5277ff5f883f51ba9
- 2021 annual report: SHA-256 cae8e87018936c7cadb32bdc577fc92053d327caffcdec7646c9323ee65d5900
- 2022 annual report: SHA-256 1a3b957fac623b65686ae7a29257e721dc371b8344277eed8219e500f6490e82
- 2023 annual report: SHA-256 1a5ecd7dc5f8b1a29e36b2a64003a75b2e729bb7f3f0c5070ecb2f5c9c0ef089
- 2024 annual report: SHA-256 bb9846406f2a088884c19e17d5c686adba5667f52145fab931f7b2c8c2ddadda
- 2025 annual report: SHA-256 9e7f33d5df71ab2e8c8d22ee15306f763508ace8d9cb1b557ebcfb797e7f4564

## Load steps

Pending load for the December 31, 2026 batch. Nothing in this release is loaded or registered yet.

1. Run the pending insert SQL in this folder.
2. Run the registration SQL in ../records-releases-state-pages-2026-12-31/ after all five releases are loaded.
3. Add the entry from ingest-log-draft.md to data/ingest_log.json only after the data and state page are live.

To reverse, run the registration undo SQL first, then the undo SQL in this folder.
