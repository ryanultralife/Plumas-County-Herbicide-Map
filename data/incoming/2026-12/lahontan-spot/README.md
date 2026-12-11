# Lahontan Water Board (Region 6): SPoT station chemistry schedule, 2018-2025

First batch of the Lahontan Regional Water Quality Control Board's records response, received 2026-12-10
(the Board estimates the rest by 2027-01-15). One workbook, "R6_2018-2025_Data Chemistry_SPoT.xlsx", sheet
"R6 2018-2025 Chemistry": 6 Stream Pollution Trends (SPoT) stations with coordinates, and for each analyte
group the years that group was analyzed.

| File | Rows |
|---|---|
| `lahontan-spot-stations.csv` | 6 stations (code, name, lat, lon as given by the Board) |
| `lahontan-spot-2018-2025-schedule.csv` | 150 station x analyte group x year rows |

Station-years by analyte group: Fipronil 14, Metals 24, Organochlorines 8, PAHs 8, PBDEs 10, PCBs 8, PFAS 10, Pyrethroids 34, TOC 34.

**This is a sampling schedule, not results.** The sheet has no concentrations, units, detection flags or
sample dates, and none of the groups is an herbicide (pyrethroids, organochlorines and fipronil are
insecticides). So it does not change the "is the water tested for these herbicides?" finding. It
fits with `data/water/tahoe_pesticide_monitoring.json`, where CEDEN already holds SPoT sediment results for
634UTRSED, 635MARSED and 635TROSED. The other three stations (631WWKLAR West Walker River, 633WCRSED West
Fork Carson River, 635TRKSD1 lower Truckee River) are not in that file. `build/edt_water.py` reads
drinking-water (SDWIS) results and does not apply to this file.

**Confidence:** station coordinates as given by the Board; years as listed. Nothing estimated.

Not processed: the other file in the same batch, a one-row CSV of cyanotoxin results from a July 2025
harmful-algal-bloom sample at Lake Tahoe (not pesticide data).

Reproduce: `python data/incoming/2026-12/lahontan-spot/normalize_lahontan_spot.py <raw workbook>`. Nothing
is loaded; no `map_agg` change.
