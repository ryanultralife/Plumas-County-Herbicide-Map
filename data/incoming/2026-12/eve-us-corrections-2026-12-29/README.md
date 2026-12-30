# December 29 evening corrections

## Adams County, Colorado

Source email wording, from the county reply:

- October 7: "oct 7 should read as 48 oz 2-4-d at 48 acre, whetstone 5 oz an acre, started with 50 gallons, ended with 45 gallons spot sprayed an 1/2 acre."
- October 8: "oct 8 should read 48oz an acre 2-4-d ,whetstone at 5oz an acre started with 35 gallons in tank, ended with -0- gallons sprayed 3.5 acres."
- The product entered as Other: "other should list as ad spray 90 surfactant."

October 7 is recorded as the county wrote it, "48 oz 2-4-D at 48 acre", not rewritten as ounces per acre. The October 7 row is `adamsco_survey_04`, the row with start level 50, end level 45 and AmtMixUsed 0.5. Acres stay 0.5. The other October 7 row, `adamsco_survey_05`, was not the row asked about and was not changed.

October 8 is `adamsco_survey_06`. Acres stay 3.5.

October 14, `adamsco_survey_07`, is now labeled AD Spray 90 surfactant. The earlier shapefile new-chemical field said Imidacloprid. That recorded value is kept in the row properties.

## Arizona source 193 acreage screen

The South Dakota rule is: reported acres accomplished are at least 10, and at least 5 times the site units, unless GIS acres support the reported acres (reported acres divided by GIS acres is under 3).

Applied to Arizona source 193, four rows meet that rule:

| Object id | Year | Name | Reported acres | Site units | GIS acres | Forest |
|---|---:|---|---:|---:|---:|---|
| 7847585 | 2009 | ADOT HWY 377 HERBICIDE SPRAY | 19 | 0.1 | 0 | 01 |
| 7860327 | 2009 | ADOT HWY 277 HERBICIDE SPRAY | 14 | 0.1 | 0 | 01 |
| 3368933 | 2011 | DOLL BABY TRAILHEAD | 100 | 7 | 6.955 | 12 |
| 1473797 | 2012 | WINDY HILL REC SITE | 42 | 5.6 | 5.6 | 12 |

Three other rows have reported acres at least 5 times the site units, but GIS acres support the reported acres, so they stay: 3642077, 7750286 and 7750377.

The four candidate rows are listed in `az-acreage-mismatch-candidates.csv`. They are still in source 193. The database removal did not run, so the staged CSV and the Arizona page and map were left unchanged.
