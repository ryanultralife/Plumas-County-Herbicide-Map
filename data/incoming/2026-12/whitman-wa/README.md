# Whitman County Public Works (WA) release, 2026-12-28

- Request row: `wa-whitman-county-weed-program-herbicide` in `data/records_requests.json`.
- Received: 2026-12-28. 13 one-page PDF pesticide application record sheets from 2024. The county said it did no spraying after 2024.
- Raw files are held outside git. Per-file SHA-256 values are in `whitman-wa-2026-12-28-file-inventory.csv`; all 13 matched the release SHA256SUMS.
- Washington is outside California, so these records go to the 50-state staging layer only. Nothing was loaded to `public.*`.

## Staging

| staging source | id | rows |
|---|---|---|
| `wa_whitman_county_public_works_application_records_2024` | 161 | 31 |

- The PDFs are Excel exports with a text layer. Each filled block on a sheet is one application, with date, start and end time, roads, target weeds, products, gallons applied, rate and acres. Empty template blocks were ignored.
- 31 applications, 2024-04-02 to 2024-07-31. 1,390 gallons applied. Acres sprayed sum to 36.633 over 29 applications; two applications on 2024-07-31 leave acres blank.
- Locations are county road names and road numbers as written. No coordinates are in the records, so the rows are not mapped.
- One sheet (2024-05-20) has a further note describing spot spraying, with no date, gallons or acres. It was not staged as a separate application.
- `normalize_whitman_wa.py` writes `wa_whitman_county_public_works_application_records_2024.csv` from the checked transcription.

## Confidence

High: dated application records from the department's own forms, read from the text layer and checked against each sheet.

## Withheld

Applicator name and license number, vehicle license number, and the department's street address and phone number.
