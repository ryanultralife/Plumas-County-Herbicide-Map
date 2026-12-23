# Tahoe City Public Utility District: glyphosate water sampling results

Released by the Tahoe City Public Utility District on 2026-12-22 by email, in reply to the source-water monitoring request (tracker row `tcpud-source-water`). The email attached two PDFs: a 2-page table of glyphosate results (`Glyphosate Results.pdf`) and a 28-page scanned 2018 monitoring-waiver packet covering SOC, VOC, IOC, asbestos and cyanide, which lists waivers rather than sample results.

Loaded on 2026-12-22 into `data/water_monitoring.json` as the `tahoe_city_pud` entry (17 results, all ND), in the same shape as the `chester_pud` entry. Water-monitoring results, not application records. The site page does not yet read this entry.

| File | Rows | What |
|---|---:|---|
| `tcpud-glyphosate-results-2024-2026.csv` | 17 | one row per glyphosate sample: location, water system, public water system code, collection date, result, reporting level, method, analysis date |

## Findings

- 17 glyphosate samples collected 2024-02-22 to 2026-09-17 at wells, springs and intakes of Tahoe City Main, Alpine Peaks, Timberland, Tahoe Swiss Village, Madden Creek, McKinney/Quail, Tahoe Cedars and Rubicon water systems.
- All 17 results are ND (not detected). Reporting levels are 25 ug/L (EPA 547, 2024 samples), 6 ug/L (EPA 548) or 6.0 ug/L (EPA 547/548, 2026 samples).

## Notes

- The PDF lays the sample list and the result list out as two pages; rows were paired in printed order (17 and 17). Each pair's analysis date falls after its collection date, which supports the pairing.
- ND means not detected at the reporting level, not a measured zero.
- No personal names, addresses or contact details are in the extracted CSV.
