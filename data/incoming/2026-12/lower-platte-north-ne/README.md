# Lower Platte North NRD (NE) release, 2026-12-28

- Request row: `ne-lower-platte-north-nrd-herbicide` in `data/records_requests.json`.
- Received: 2026-12-28. One 11-page scanned PDF, "Request for Herbicide Use Records".
- Raw file is held outside git. SHA-256 is in `lower-platte-north-ne-2026-12-28-file-inventory.csv`; it matched the release SHA256SUMS.
- Nebraska is outside California, so these records go to the 50-state staging layer only. Nothing was loaded to `public.*`.

## What the release is

- Pages 1-8: "Dam Maintenance Items", a maintenance log for NRD dams and structures, updated 12/21/26. It notes spraying in free text, usually by year only (for example "Cut & sprayed trees '26"), with no product amounts and few dates.
- Pages 9-10: two contractor invoices for drone phragmites applications on September 10, 2026, at Clear Creek 22-A and Clear Creek Dam 22-A, Saunders County.
- Page 11: a map of the Rawhide Diversion Channel.

## Staging

| staging source | id | rows |
|---|---|---|
| `ne_lower_platte_north_nrd_drone_applications_2026` | 160 | 2 |

- Job 3406183: September 10, 2026, 16 acres, Polaris 6.0 gal and Accero (adjuvant) 1.125 gal, field center 41.179348, -96.415554.
- Job 3406225: September 10, 2026, 13 acres, Polaris 4.875 gal and Accero (adjuvant) 0.9141 gal, field center 41.185231, -96.420152.
- The PDF has no text layer. The invoices were read by OCR and checked against the page images.
- `normalize_lower_platte_north_ne.py` writes `ne_lower_platte_north_nrd_drone_applications_2026.csv`.

## Catalogued, not staged

The dam maintenance log (pages 1-8) is free-text maintenance notes, not application records: most entries give only a year, and none give amounts. It was not turned into rows. The map on page 11 has no application data.

## Confidence

High for the two invoices: dated, located applications with product, rate, quantity and acres.

## Withheld

Applicator name, field names on the invoices, contractor and NRD phone numbers and addresses, prices, and names of private landowners and contacts in the maintenance notes. The maintenance notes also include lock combinations, which are not copied.
