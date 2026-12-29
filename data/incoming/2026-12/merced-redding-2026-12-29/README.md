# City of Merced PRR-2026-1043 and City of Redding PRR-2026-802

Prepared 2026-12-29. Prepared application rows are held in private staging and are not in `public.applications`. The statewide centroid repair is paused, so this batch does not write `public.applications`, does not change existing rows, does not refresh `map_agg`, `juris_agg` or `app_samples`, and does not change `CELLS_KEY`.

Tracker ids: `city-of-merced-pca` and `city-of-redding-pca`. Both stay `delivered`, because the new Redding rows are staged and not yet on the site. No ingest log entry was added.

Raw releases are not committed. They include street addresses, staff and applicator names, contact details and license numbers.

## City of Merced

| File | What it is |
|---|---|
| Two AS400 park work-order workbooks | Same 6,219 rows, 2020-01-13 to 2026-12-18. Mostly investigations, playground and irrigation work. Weed and pesticide mentions are complaints or statements that pesticides were not applied. Not application records. |
| AS400 tree pesticide work orders | 24,549 rows. 81 rows are task PEST, 71 unique requests, request dates 2020-02-04 to 2023-05-10. These are street-tree treatment requests, often asking for Merit. No product quantity. |
| Tyler pesticide work orders, redacted scan | 228 assembled rows, creation dates 2023-05-15 to 2026-11-09. 218 are pesticide application, pest control or pest abatement. 185 of those 218 are work complete. No product quantity. |
| Allied Weed Control file | Services agreement dated July 2026, not an application invoice. Exhibit B is a fee schedule. |
| IPM 2023 | City of Merced Integrated Pest Management Policy, Appendix A of the Pyrethroid Management Plan, April 25, 2023. |

The pesticide work orders have no product amounts, so they cannot be matched line by line to City of Merced PUR quantities. City of Merced permit suffix 2401189 has 520 PUR rows for 2020-2025, mostly Ranger Pro, Dimension 2EW, Gallery 75, Magnify, Finale and Cheetah, plus 18 Merit 75 WSP rows. The tree requests and Tyler rows are street-tree pesticide work and may be the daily detail behind those monthly Merit totals, but that cannot be shown from the released fields. They were not prepared as new application rows. Street addresses were not stored or published.

No earlier non-PUR Merced application load was found. Merced has PUR and one USDA Forest Service facts row.

Allied Weed Control permit suffix 2410735 is a small PUR set of fumigants and one herbicide. The released agreement has no application lines, so there is nothing to dedupe against the work orders.

Stored outside `public.applications`:

- `staging.ipm_policies`: Merced IPM policy summary.
- `staging.contract_costs`: annual not-to-exceed $122,163, total contract not-to-exceed $244,326, and Exhibit B printed grand total $122,163. These are reference costs, not applications. Account lines were not stored. One Exhibit B line is handwritten over a printed amount, and the readable lines do not sum exactly to the printed grand total.

## City of Redding

Yearly archives for 2020-2026 contain monthly MSPUR reports for City of Redding Parks Dept., permit 4500005, plus PCA recommendations, product labels and handwritten parks spray logs.

Monthly reports cover January 2020 through November 2026, with no August 2023 monthly file in the release. April 2023 page 2 and `04.2023(2)` are the same document, WEB233725131, and were counted once. July 2023 has two different submitted documents, WEB233766471 with 12 lines and WEB233768414 with 3 lines. Together they match the 15 PUR lines for July 2023.

Overlap:

- 2020-2025 monthly lines match CDPR PUR for permit 4500005, including draft 2020 reports that have no quantities but the same products as the PUR month.
- `09.2020.pdf` is printed report month 9/2020, document WEB203227073. Its quantities match September 2020 PUR, including Vastlan 87.5 OZ.
- August 2022 source WEB223601383 has one Merit line and one Ranger Pro line. PUR has two identical Merit rows and two identical Ranger Pro rows with the same pounds. The source lines match one copy of each. They are not new use.
- March-November 2026 parks monthly lines match the earlier `cpra-redding-reu` load, including the June late submittal. `08.2026.pdf` is printed September 2026, document WEB264379792, already loaded. `09.2026.pdf` is document WEB264393563, already loaded.
- January and February 2026 are not in PUR, which ends in 2025 for this permit, and are not in `cpra-redding-reu`, `cpra-shasta-ag`, `cpra-shasta-ag-dpw` or `cpra-shasta-redding-spray`.

New prepared rows: 19 monthly lines.

| Month | Document | Lines | Reported applications |
|---|---|---:|---:|
| January 2026 | WEB264261090 | 13 | 98 |
| February 2026 | WEB264276457 | 6 | 14 |

Pounds are the sum of every active ingredient, using pounds-per-unit rates from matching earlier Redding parks PUR lines for the same registration and unit. Those PUR amounts are the statewide all-ingredient pounds. 14 lines have pounds, totaling 172.729420 lb. Five lines have no pounds: Aloft LC G 25 LB, because no earlier parks PUR line gives an all-ingredient rate and the recommendation text does not give a usable pair of ingredient percents; and four adjuvant lines, Brandt No Foam A and Premium MSO, which follow the adjuvant rule of no ingredient and no amount. Reported quantities are kept in `product_qty` and `product_unit`.

None of the 19 rows has a location. They are monthly summaries, stored with `loc_quality = unmapped-countywide` and no coordinates.

The handwritten parks spray logs for 2021, 2022, 2024, 2025 and 2026 are daily park records with park names, products, amounts and applicator names. They are location detail for the monthly reports, not additional applications. They were not fully transcribed and were not staged as application rows.

PCA recommendation spreadsheets and recommendation PDFs are planned use. 96 planned-use rows are in `staging.planned_use`, status `planned_use_not_confirmed_application`, with no coordinates. Product labels are reference only.

The Redding IPM policy statement is in `staging.ipm_policies`.

The monthly reports list license N/A and name the parks department as operator, not a contractor. No contractor rows were added to `staging.contractor_use`.

## Where the prepared rows are

`staging.prepared_ca_applications` holds the 19 Redding rows. Row level security is on, and anon and authenticated have no grants.

- `stage_prepared_rows.sql` creates that table and inserts the 19 rows. It is safe to rerun.
- `prepared-application-rows.csv` is the same 19 rows, including reported quantity.
- `insert_prepared_applications.sql` copies those rows into `public.applications` after the repair. It inserts only missing `app_id` values and does not refresh map aggregates.

## After the repair

1. Confirm the statewide centroid repair is finished.
2. Run `insert_prepared_applications.sql`.
3. Confirm 19 rows with `source = 'cpra-city-of-redding-pca'`.
4. Refresh map aggregates only as part of the normal post-repair rebuild.
5. Then mark `city-of-redding-pca` ingested if those rows are on the site.

## Privacy

No private individuals, staff or applicator names, contacts, home addresses, free text, raw files or license numbers are in this folder.
