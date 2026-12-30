# Newaygo County Road Commission, Michigan: brush control bid, invoices and contractor records

Tracker id `mi-newaygo-county-road-commission-herbicide`. Released by the Newaygo County Road Commission and retrieved 2026-12-30.
Prepared for the December 30 daily batch. **Not loaded. No database writes have been made.**

## What was released

| File | What it is |
|---|---|
| `Brush Control Spraying .pdf` | 9 scanned pages: the 2026 notice to bidders, roadside brush control specifications, a blank bid form (estimated 75,000 gallons) and blank daily report forms. Planned work only; no application rows |
| `DOC412.pdf` | 7 scanned pages: contractor invoices 2572 (2020), 2833 (2021), 3013 (2022), 3285 (2023), 3407 (2024), 3658 (2025) and 3942 (2026) |
| `application record from Daltons.zip` | 29 contractor workbooks of weekly herbicide application records for 2020, 2021, 2022, 2023, 2025 and 2026 |

## Daily records

Each workbook covers one week. Later workbooks in the same week repeat the earlier days of that week.

**Deduplication rule.** A day entry is one calendar date. Entries for the same date in different workbooks are the same day
when their gallons and location text agree. The filled copy is kept and the other copies are dropped. A blank copy of a date,
printed on the weekly form before that day was filled in, is not a record. If two filled copies of one date had disagreed,
both would have been kept and flagged; none did.

| Count | Value |
|---|---|
| Workbooks | 29 |
| Dated day slots on the weekly forms | 141 |
| Filled day entries (gallons or a note written) | 84 |
| Distinct filled days | 47 |
| Repeated day entries dropped | 37 |
| Spray days loaded as rows | 35 |
| Days recorded as no spray, no work or travel, kept separately | 12 |

Spray days by year: 2020: 8, 2021: 7, 2022: 3, 2023: 6, 2025: 4, 2026: 7. There are no 2024 records in this release.

- One row is one spray day. A day that names several townships stays one row.
- Gallons are the **total diluted spray mixture**, not the amount of herbicide product. The road commission confirmed this on 2026-12-30 for the August 30 and 31, 2020 entries (9,000 and 8,000 gallons), which were the days we asked about. All 29 workbooks use the same form, with the same "gallons applied" column and product rates given per 100 gallons of water, so the other days are read the same way.
- **No pounds are derived from these gallons, and no gallon or pound totals are computed or published.**
- The products listed on each workbook are the products on hand for that week. They are not tied to a day, so the chemical field is blank.
- All rows are unmapped. The records name townships or the county, or refer to color-coded maps that were not released.
- Crew names and certification numbers are not stored.
- A read-only check of the database on 2026-12-30 found no earlier Newaygo County Road Commission records.

## Odd numbers

- 2023-09-06 records 200 gallons, much less than the other days. It is kept as recorded.
- 2022-08-26 writes "3/700 gal" for Home township. It is kept as written.
- 2022-08-27 writes "Mornoe" for Monroe township. It is kept as written.

## Contract costs

`contract-costs.csv` has the seven invoice totals, added to `data/reference/contract_costs.json` by `build_contract_costs.py`:

| Invoice | Date | Year | Amount |
|---|---|---|---|
| 2572 | 2020-09-08 | 2020 | $78,600.00 |
| 2833 | 2021-09-09 | 2021 | $73,982.25 |
| 3013 | 2022-08-29 | 2022 | $42,837.00 |
| 3285 | 2023-08-11 | 2023 | $35,643.00 |
| 3407 | 2024-08-29 | 2024 | $24,089.00 |
| 3658 | 2025-09-22 | 2025 | $24,961.00 |
| 3942 | 2026-09-17 | 2026 | $18,834.00 |

The bid form is blank and its estimated quantity is planned work, so it is not a cost figure.

## Files

| File | What |
|---|---|
| `newaygo-crc-brush-control-daily-records.csv` | 35 spray-day rows |
| `newaygo-crc-no-spray-days.csv` | 12 days recorded as no spray, no work or travel; not loaded |
| `newaygo-crc-repeated-day-entries.csv` | the 37 repeated day entries that were dropped |
| `normalize_mi_newaygo_crc.py` | reads the unzipped workbooks and writes the CSVs, the pending SQL and `normalize_summary.json` |
| `mi_newaygo_crc_pending_insert.sql` | pending insert into `staging.sources` and `staging.state_records`, guarded against running twice, with a count check. Not run |
| `contract-costs.csv` | seven invoice totals |

The ingest log entry for this source is dated 2026-12-30. Its staging source id is filled in after the load.
