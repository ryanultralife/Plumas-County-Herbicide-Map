# Ingest log draft

Append this entry with build/log_ingest.py after the 112 public rows are loaded, using the day they go live on the site.
It matches the December 29, 2026 entry for the 92 March 2026 Metrolink rows.
The 480 staging rows are excluded: 478 from 2022-2025 and 2 from the 2024 sheet with a suspected date error.

```json
{
  "date": "the day the public rows are loaded",
  "counties": [
    "Los Angeles",
    "Orange",
    "San Bernardino",
    "Riverside",
    "Ventura"
  ],
  "kind": "applications",
  "source": "Metrolink right-of-way herbicide use record (Quality Sprayers, Inc.)",
  "summary": "112 April, October and November 2026 use rows with 2,813.79 lb of active ingredient, loaded as cpra-metrolink. The contractor calculated the amounts from mix volume. All are unmapped countywide rows, so the map totals are unchanged. They will be replaced when 2026 CDPR PUR arrives.",
  "rows": 112,
  "request_id": "metrolink-row-herbicide"
}
```
