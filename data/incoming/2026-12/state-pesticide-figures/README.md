# State-published pesticide figures for eight herbicides

These are figures published by state agencies, newer than the 2019 USGS county estimates used on the chemical maps. They are limited to atrazine, glyphosate, 2,4-D, paraquat, dicamba, glufosinate, triclopyr, and simazine, including salt and ester forms named by the source.

They are labeled by kind: sales, reported use, or survey. They are not spray or application totals. They were not loaded into the application records, and no map aggregates were rebuilt.

Files:

- `state_pesticide_figures.csv`: one row per published figure.
- `reconciliation.csv`: sums checked against printed statewide totals where those totals exist.
- `build_figures.py`: rebuild script. It expects the source extracts beside it in a `sources` folder. The CSV is the staged result.
- `../../../state_pesticide_figures.json`: the same rows in a compact column format for a later display change. `source` and `note` are indexes into the `sources` and `notes` lists.

## What was already held

The chemical maps use USGS county estimates of farm use through 2019, and California reported use. None of the state sales, survey, or restricted-use summaries below were already stored as chemical figures. Hawaii's page shows 2025 restricted-use totals for all active ingredients by county, not these eight chemicals. New York sales and use summaries had not been staged.

## Columns

- `kind`: `sales`, `reported_use`, or `survey`.
- `basis`: `active ingredient` or `product`.
- `value_status`: `reported`, `publishable_estimate`, `not_publishable`, `less_than_0.01_lb`, `suspect`, `suspect_county_label`, `does_not_match_later_statewide_revision`, or `not_comparable_across_years`.
- `include_in_chemical_total`: `yes` means the row may be added to other `yes` rows for the same state, kind, year, and geography, as pounds of active ingredient as reported, not acid equivalent. `no` means leave the row out of that total.
- Blank amount means the value was not published. It is not zero.

Salt and ester forms are kept under the name the source printed. They are not converted to acid equivalent.

Summing rule: forms of the same chemical may be summed within the same state, kind, year, and geography, as pounds of active ingredient as reported, not acid equivalent. Do not add a source grouping to its parts when both are present. Maryland "All Glyphosate" and "All 2;4-D" are groupings; the separate forms of those two chemicals are not listed beside them, so the grouping is the figure for that chemical. Do not sum statewide rows with county rows. Do not sum rows from different kinds. Leave rows with `include_in_chemical_total` = `no` out of chemical totals. That includes product quantities, mixtures, values below the reporting precision, withheld values, suspect values, Minnesota FORMULATING sales, and the Vermont 2021 county rows that do not match the later statewide revision.

County outlier rule, applied to every state: a county row is flagged when its amount is at least 5,000 pounds and at least 10 times the median of the same state, kind, county, ingredient name, treatment type, and unit in the other available years. A county row that appears in only one year is not flagged by this rule. Flagged rows are marked suspect and kept out of totals. Statewide rows are not screened by this rule, because a statewide change from year to year can be a real change in sales or use. The Maryland 2020 second Caroline block stays out of totals because of the county label, not because of this rule.

## Hawaii

Reported use from the Hawaii Department of Agriculture restricted-use pesticide reports, 2020-2025, by county: Hawaii, Honolulu, Kauai, and Maui.

The eight chemicals appear only as atrazine, paraquat dichloride, and simazine, plus Acuron, a mixture that contains atrazine. Glyphosate, 2,4-D, dicamba, glufosinate, and triclopyr are not listed in these reports.

2020-2022 report product quantities, in gallons or pounds of product. 2023-2025 report pounds of active ingredient. Product quantities were not converted to active ingredient. Paraquat dichloride was not converted to paraquat ion. Acuron product amounts are kept and not added to atrazine.

52 county rows. The reports do not print totals for these chemicals.

## Minnesota

Sales, statewide, 2020-2025, from the Minnesota Department of Agriculture pesticide sales database. Pounds of active ingredient in products reported sold. Not by county.

221 rows by year, chemical, and product type. Product-type rows sum to the summary by chemical. The 2022 triclopyr sum differs from the summary by 0.02 pound, which is rounding.

A printed 0.00 means sales less than one hundredth of a pound, not a confirmed zero. Those rows are kept and left out of totals.

Salt and ester names that appear are kept separate: dimethylamine salt of dicamba, isopropylamine and potassium salts of glyphosate, and the isooctyl ester of 2,4-D. Glufosinate-P-ammonium is kept separate from glufosinate-ammonium. Under the summing rule, those forms may be added within the same year and product type only as pounds of active ingredient as reported.

FORMULATING is sales for manufacturing other pesticide products, not sales for end use. Those pounds can be counted again when the finished product is sold. The 17 FORMULATING rows are kept and left out of totals.

## New Jersey

Survey, statewide, 2021, from the New Jersey Department of Environmental Protection private-applicator agricultural pesticide use survey. Pounds of active ingredient. Response rate 73 percent.

9 rows: 2,4-D 23,644; atrazine 47,356; dicamba 5,885; glufosinate-ammonium 9,948; glyphosate 167,674; Gramoxone 3,799; simazine 6,439; triclopyr 252, printed as Tripclopyr; paraquat 7,108.

Gramoxone is printed separately from paraquat. Table 1 reports pounds of active ingredient, and the active ingredient in Gramoxone is paraquat, so the 3,799 pounds are included with paraquat. The printed name is kept. The amount is not converted between paraquat dichloride and paraquat ion. The county table in the survey is for all pesticides, not by chemical, so county totals were not split among chemicals.

The survey prints 1,007,251 pounds of active ingredient for all pesticides and 469,157 pounds for herbicides.

## New York

Sales to private applicators, and commercial applicator applications, by county and active ingredient, 2020-2022, from the archived Cornell Pesticide Sales and Use Reporting yearly downloads. Pounds of active ingredient.

- Sales: 2,187 rows, including 11 rows whose county is printed as unreported, invalid, or irregular.
- Reported use: 3,128 rows, including 48 unassigned county rows.

County rows sum to the statewide files for each target ingredient.

County labels printed as Unreported County, Invalid County, or Irregular County are kept unassigned.

Salt and ester forms are kept separate. 2,4-DB and dichlorprop forms are not included.

A name search of the 2020-2022 ingredient files found three names that do not contain the chemical name used in the first pass. They are now included:

- GLYCINE, N-(PHOSPHONOMETHYL)- POTASSIUM SALT, the potassium salt of glyphosate.
- GLYCINE, N-(PHOSPHONOMETHYL)-, DIAMMONIUM SALT, the diammonium salt of glyphosate.
- D, CHOLINE SALT, ingredient code 051505, the EPA code for 2,4-D choline salt.

Other searched names were not missed forms of these eight chemicals. PYRIDINECARBOXYLIC ACID, 3,6-DICHLORO-, POTASSIUM SALT is clopyralid. Dicamba choline salt is listed separately and was not present in the county files. 2,4-DB and dichlorprop forms are not included.

GLYPHOSATE, DIMETHYLAMMONIUM SALT is present in 2020 and 2021 and is absent from the 2022 source files. That absence is in the source, not a missed name. The potassium salt is present in 2022, but much smaller: about 3,739 pounds sold and 117 pounds applied, against hundreds of thousands of pounds in 2020 and 2021.

After adding the missed forms, glyphosate pounds, county and unassigned rows together, are:

- Sales: 2020 1,381,118; 2021 1,188,396; 2022 450,565.
- Reported use: 2020 735,540; 2021 800,353; 2022 227,179.

The 2023 and 2024 top-ten rows named Glyphosate use ingredient code 417300, the same code as plain GLYPHOSATE in 2020-2022. Those plain-glyphosate amounts are 681,048 and 716,396 pounds sold, and 448,041 and 521,794 pounds applied, against about 21,000 to 72,000 pounds of plain glyphosate in 2020-2022. County files for 2023 and 2024 were not available, so it cannot be checked whether salt forms were reported under code 417300. The four 2023-2024 Glyphosate rows are marked not comparable across years. Do not compare the New York glyphosate series across 2022-2024.

County outlier rule flags, all kept out of totals:

- Oswego County, 2021, reported use, triclopyr choline, 138,564 pounds, against 648 pounds in 2020.
- Monroe County, 2022, reported use, butoxyethyl 2,4-dichlorophenoxyacetate, 96,206 pounds, against 305 pounds in 2020 and 555 pounds in 2021.
- Monroe County, 2022, reported use, butoxyethyl triclopyr, 46,207 pounds.
- Oswego County, 2021, reported use, glyphosate isopropylammonium, 43,422 pounds.
- Dutchess County, 2020, reported use, 2-ethylhexyl ester of 2,4-D, 11,926 pounds.
- Orleans County, 2021, sales, dicamba, 8,862 pounds.
- Columbia County, 2021, sales, potassium salt of glyphosate, 8,177 pounds.
- Dutchess County, 2021, sales, potassium salt of glyphosate, 7,042 pounds.
- Westchester County, 2020, reported use, triethylamine triclopyr, 6,778 pounds.
- Chemung County, 2021, reported use, triisopropanolamine 2,4-D, 6,073 pounds.
- Oneida County, 2020, sales, 2-ethylhexyl ester of 2,4-D, 5,940 pounds.
- Prince George's County, Maryland, 2022, survey, All 2;4-D, 10,166 pounds.

2023 and 2024 county-by-ingredient files were not available. The live reporting site did not respond, and the archived 2023 and 2024 yearly downloads were not available. The DEC annual reports for 2023 and 2024 give statewide top-ten lists only. Twelve statewide rows from those lists are included for glyphosate, the isopropylamine salt of glyphosate, and atrazine, split between sales and commercial applications. A chemical missing from a top-ten list is not zero.

## Vermont

Reported use, 2020-2024, pounds of active ingredient, from the Vermont Agency of Agriculture, Food and Markets. Certified commercial, non-commercial, and government applicators. The statewide lists exclude biocide and disinfectant active ingredients.

- Statewide revised lists: 46 rows.
- County rows by treatment type: 1,163 rows, plus 5 rows printed as _Not Specified. Those 5 rows have geography unassigned.

County rows sum to the statewide lists, within rounding, except for three 2021 ingredients. The 2021 county report does not match the later revised statewide list for 2,4-D, glyphosate, and triclopyr. Those 146 county rows are kept and left out of totals. The revised statewide rows are the statewide figures.

Named forms kept separate include dicamba acid, sodium salt of dicamba, diglycolamine salt, diglycolamine salt of 3,6-dichloro-o-anisic acid, and triclopyr butoxyethyl ester. 2,4-DP is dichlorprop and is not included.

The bare name diglycolamine salt appears in the 2022 statewide list, 994.52 pounds, and in the 2022 county report. The same lists also print Diglycolamine salt of 3,6-dichloro-o-anisic acid, 10.2 pounds. The bare name does not name the acid. It is treated as the dicamba salt because that is the diglycolamine salt Vermont reports in the other years, and because the 2022 list places the bare name beside the full dicamba salt name. That identification is inferred, not printed.

The ten-year summary is charts only and was not used. A 2025 usage report was not listed.

## Maryland

Survey estimates, 2020, 2022, and 2024, pounds of active ingredient, from the Maryland field office of USDA NASS with the Maryland Department of Agriculture. Combined use of farm operators, certified private applicators, commercial businesses, and public agencies.

- Statewide: 47 rows, including forms listed as reported but not publishable.
- County: 229 rows from the top 10 publishable pesticides by county.

Not-publishable rows are missing, not zero. The letter beside those names is the pesticide type. County lists are top 10 only, so a chemical missing from a county list is not zero.

"All Glyphosate" and "All 2;4-D" are source groupings. Dicamba salts and triclopyr esters are kept separate. Plain triclopyr is on the not-publishable list in each of these years.

Some continuation headings in the 2024 county tables say 2022. The values differ from the 2022 publication and are treated as 2024.

In the 2020 county table, Caroline County is printed twice with different values. Carroll County is missing from the alphabetical sequence, and the second Caroline block sits where Carroll would fall. The second block is kept as printed, marked suspect, and left out of totals.

## Massachusetts

Not loaded. The 2022 product report is 385 pages and gives product amounts in mixed units, including gallons, pounds, fluid ounces, and quarts, by product and site, not active-ingredient totals and not by county. Turning those product amounts into the eight chemicals would need label concentrations and liquid densities that the reports do not give. The 2023, 2024, and 2025 product reports could not be downloaded in full. The saved page extracts stop partway through the tables.

## Display

The chemical maps do not read this file. Showing these figures needs a separate change. A later display should:

- Read `data/state_pesticide_figures.json`.
- Show `kind` beside each figure, and never add sales, surveys, or these reported-use figures into spray totals.
- Keep `basis` visible, and not add product quantities to active-ingredient quantities.
- Sum forms only within the same state, kind, year, and geography, as pounds of active ingredient as reported, not acid equivalent.
- Do not add a source grouping to its parts.
- Do not sum statewide rows with county rows.
- Treat blank amounts, `not_publishable`, and `less_than_0.01_lb` as missing, not zero.
- Leave rows with `include_in_chemical_total` = `no` out of any chemical total.
- Not treat a missing county in a top-ten list as zero.
