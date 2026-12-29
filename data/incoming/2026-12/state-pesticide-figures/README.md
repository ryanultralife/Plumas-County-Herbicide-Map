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
- `value_status`: `reported`, `publishable_estimate`, `not_publishable`, `less_than_0.01_lb`, `suspect`, `suspect_county_label`, `does_not_match_later_statewide_revision`, or `archive_disagrees_with_dec_report`.
- `include_in_chemical_total`: `yes` means the row may be added to other `yes` rows for the same state, kind, year, and geography, as pounds of active ingredient as reported, not acid equivalent. `no` means leave the row out of that total.
- Blank amount means the value was not published. It is not zero.

Salt and ester forms are kept under the name the source printed. They are not converted to acid equivalent.

Summing rule: forms of the same chemical may be summed within the same state, kind, year, and geography, as pounds of active ingredient as reported, not acid equivalent. Do not add a source grouping to its parts when both are present. Maryland "All Glyphosate" and "All 2;4-D" are groupings; the separate forms of those two chemicals are not listed beside them, so the grouping is the figure for that chemical. Do not sum statewide rows with county rows. Do not sum rows from different kinds. Leave rows with `include_in_chemical_total` = `no` out of chemical totals. That includes product quantities, mixtures, values below the reporting precision, withheld values, suspect values, Minnesota FORMULATING sales, the Vermont 2021 county rows that do not match the later statewide revision, and the archived New York 2022 county rows.

County outlier rule, applied to every state: forms of the same chemical are summed for each county, kind, and year, so a switch between forms is not flagged. That county chemical total is flagged when it is at least 5,000 pounds and at least 10 times the median of the same county, kind, and chemical in the other available years. The contributing rows are flagged, marked suspect, and kept out of totals. A county chemical total that appears in only one year is not flagged by this rule. Statewide rows are not screened by this rule. New York 2022 county rows are not used in this comparison, because those archived files disagree with the DEC 2022 annual report. The Maryland 2020 second Caroline block stays out of totals because of the county label, not because of this rule. New York amounts are rounded to 2 decimal places.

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

Sales to private applicators, and commercial applicator applications, by county and active ingredient, 2020-2021, from the archived Cornell Pesticide Sales and Use Reporting yearly downloads. Pounds of active ingredient. New York amounts are rounded to 2 decimal places.

Ingredients are matched by EPA PC code, not by the printed name.

- 030001, printed as Dichloropheoxyacetic acid, is 2,4-D acid and is included.
- 030010, printed as D, ALKANOLAMINE SALT, is in the 2,4-D code range and is included. The printed name is truncated.
- 051505, printed as D, CHOLINE SALT, is 2,4-D choline salt.
- 103607 and 103613 are the diammonium and potassium salts of glyphosate, printed under glycine names.
- 030090 is pyraflufen-ethyl and is not included. 2,4-DB and dichlorprop codes are not included.
- 030006 is BLAD and is not included.

The archived 2022 county files disagree materially with the DEC 2022 annual report (https://dec.ny.gov/sites/default/files/2023-12/prl2022.pdf). In the archive, 2022 glyphosate sales under code 417300 are 40,767 pounds, against 681,638 pounds in DEC Table 8. Archived 2022 commercial applications of code 417300 are 20,905 pounds, against 383,540 pounds in DEC Table 6. Products 524-549, 524-659, and 62719-649 are absent from the 2022 sales product file. The archived 2022 statewide active-ingredient totals are also lower than the report: sales 5,669,417 pounds against 6,362,728, and commercial applications 7,709,662 pounds against 10,233,452. All 1,716 archived 2022 New York county and unassigned rows are kept and left out of totals.

The DEC 2022 statewide top-ten rows are used instead, the same way as 2023 and 2024:

- Sales: Glyphosate 681,638; isopropylamine salt of glyphosate 469,190; atrazine 453,518.
- Reported use: Glyphosate 383,540; isopropylamine salt of glyphosate 234,453; atrazine 390,712.

A chemical missing from a top-ten list is not zero.

The 2023 and 2024 rows named Glyphosate use ingredient code 417300. Individual glyphosate forms shifted between codes across years, so a single form is not compared by itself. The annual glyphosate total sums the forms that are listed. Those rows are annual totals and are not marked as not comparable.

County outlier rule flags on the summed chemical, all kept out of totals:

- Oswego County, 2021, reported use, triclopyr, county total 140,794.88 pounds, against 725.09 pounds in 2020.
- Oswego County, 2021, reported use, glyphosate, county total 46,201.34 pounds, against 3,680.41 pounds in 2020.
- Jefferson County, 2021, reported use, triclopyr, county total 10,473.39 pounds, against 110.32 pounds in 2020.
- Prince George's County, Maryland, 2022, survey, 2,4-D, 10,166 pounds.
- Windham County, Vermont, 2024, reported use, triclopyr, county total 5,968.81 pounds.

2023 and 2024 county-by-ingredient files were not available. The live reporting site did not respond, and the archived 2023 and 2024 yearly downloads were not available. The DEC annual reports for 2023 and 2024 give statewide top-ten lists only. Twelve statewide rows from those lists are included for glyphosate, the isopropylamine salt of glyphosate, and atrazine, split between sales and commercial applications.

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

## Later review of flagged county outliers

Oswego County, 2021, reported use of glyphosate is left out again. The product file is computed from the same reports as the ingredient file, so it does not independently confirm the amount. No independent 2021 source for a large aquatic or right-of-way treatment in that county was found.

Jefferson County, 2021, reported use of triclopyr is left out again, for the same reason. No independent 2021 source for a large aquatic or right-of-way treatment in that county was found.

Windham County, Vermont, 2024, reported use of triclopyr is restored. The county report places 5,920 pounds in Highway & Railway. That treatment type was already 2,464 pounds in Windham County in 2023, and statewide triclopyr rose in 2023 and 2024.

Prince George's County, Maryland, 2022, survey, All 2;4-D, 10,166 pounds, stays withheld. The 2020 and 2024 county lists do publish All 2;4-D for this county, at 207 and 1,119 pounds, so the baseline years are not missing from a top-ten list. The survey does not give a treatment type or product that explains the 2022 amount.

Oswego County, 2021, reported use of triclopyr stays withheld. That question was already asked.

Display files are generated by `build_display_files.py` from this CSV into `data/state_figures/`.
