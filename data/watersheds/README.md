# Watersheds, drinking-water sources, and timberland trends

These files are precomputed so the public pages do not scan the live applications table.

## Watershed pesticide totals

California totals for 2020–2024 come from the official CDPR Pesticide Use Report archives:

https://files.cdpr.ca.gov/pub/outgoing/pur_archives/

2025 comes from the statewide CDPR Pesticide Use Report released on a public records request. That year is not yet in the published annual archive. The raw extract is not stored in this repository.

Each record is placed by its survey section at CDPR’s official section centroid. The live map database is not used for these totals, because most stored California coordinates are still approximate.

Pounds are the sum of active-ingredient pounds for every reported chemical. Product weight is not used as the pesticide amount. Adjuvant products are left out of pesticide pounds. Their product pounds are kept separately on the timberland table.

A survey section is about one square mile and can cross a watershed line. The whole section is assigned to the USGS Watershed Boundary Dataset unit that contains the official section centroid. A section is flagged as straddling when sample points about 800 metres from the centroid fall in more than one HUC12.

Records with no survey section, no CDPR centroid, or a centroid outside the watershed layer are reported as unplaced. County-level-only records are left out of watershed totals.

Oregon mapped records have application counts and acres, not pounds. They are listed separately. Other states do not have a comparable statewide pound census on this site. Only California has comparable pound data here. These rankings are not a national census.

Shareable views:

- Watershed map: `/?tab=map&layer=watersheds&huc=180102091006`
- California ranking: `/?tab=data&view=watersheds`
- Region ranking: `/?tab=data&view=watersheds&region=1802`
- Rankings file: `data/watersheds/rankings.json`

The rankings file lists the California HUC8 top 10 for 2025, two ways: herbicides only, and all pesticides. It also keeps the 2024 HUC8 top 10, a HUC4 herbicide ranking, and the top HUC8 and HUC10 watersheds inside each region. Herbicide class follows the ranking herbicide list in `scripts/herbicide_rank.py`, which is fuller than the map colour rule. Sulfur is classed as a fungicide and petroleum/mineral oils as adjuvants, so those high-pound groups do not drive the herbicide ranking. Salts and esters of the same active ingredient are combined in the top-chemicals column. Each ranked watershed includes name, HUC, main county, pounds, application count, top three chemicals and a deep link.

## Held-out timberland records

Timberland records are held out when the treated area is at least 1 acre, the chemical amount is at least 50 lb, and the chemical’s pounds per acre are more than 50 times that chemical’s median timberland rate for 2020–2025. No corrected amount is guessed. Held-out pounds are removed from timberland and watershed totals and listed in `data/timberland/flagged_records.json`.

The flagged file lists 53 timberland chemical lines. `coverage.json` counts 48 held-out timberland lines because 5 of those 2024 Placer records have no survey section, so they were never placed in a watershed total. Their pounds are still listed in the flagged file and kept out of the timberland table.

A separate rule holds out a non-timberland herbicide record when the treated area is at least 1 acre, the chemical amount is at least 10,000 lb, the rate is at least 100 lb/acre, and the rate is more than 500 times the median rate for that herbicide on the same site code. In 2020–2024 that rule holds out one 2024 Kern County cherry record. It is listed in the same flagged file and is not part of the timberland line counts.

## Timber harvest plans

CAL FIRE timber harvest plan boundaries come from the public Timber Harvesting Plans view. Each plan lists plan number, units, timber owner, status, approval date, and acres. Private co-owners are classified separately. A company name does not keep a private individual's name. Family companies, family land trusts, and similar small family entities are grouped as Private landowners. These are plan areas, not confirmed spraying.

The map loads `data/timber_harvest/index.json` and then only the county plan files in view, from `data/timber_harvest/plans/`, once the map is zoomed in. Below zoom 8 the layer asks the visitor to zoom in. A plan deep link opens that plan, and later pans load neighboring counties without moving the map back. Opening a plan loads that county's use file from `data/timber_harvest/use/`.

Clicking a plan shows timberland pesticide use reported in the survey sections the plan overlaps, from the approval date or Jan 1, 2020, whichever is later, through 2025. Sections are BLM PLSS polygons. A section is kept when the overlap is at least 1 acre or 1 percent of the plan, whichever is smaller, and the largest overlap is always kept. Use is placed with the CDPR survey-section code, and the same timberland outlier hold-out is applied. The popup lists the reporting operators with the same public labels as the timberland table. An operator is marked as matching the plan owner only when the normalized names match. Other operators are not labeled as a different company. Use reports carry no plan number and are located only to about a square mile, so this is overlap, not proof that an application happened inside the unit. The same record can appear under several nearby plans. Plans approved before 2020 say that the data starts in 2020.

Deep link: `/?tab=map&layer=timber-harvest&plan=1-25-00105-HUM`

## Drinking-water sources

The water-test maps can show an optional overlay of published source information:

- California public water system service areas from the State Water Board system-area boundary layer, joined to Drinking Water Watch primary source type (surface water or groundwater).
- EPA public water system service areas for other states that already have a water-test map, joined to EPA ECHO primary source type.
- USDA Forest Service Forests to Faucets 2.0 importance ranking for surface drinking water, joined to California HUC12 units.

Exact intake locations are not public and are not shown. Private intakes, contact names, phones and emails are omitted. The overlay can be viewed across California, including the North Coast, even where no water-test sites are mapped yet.

The Nature Conservancy 2012 California source-watershed layer was not included. The public map item has an empty license field, so redistribution terms are not clear.

Deep link for the California overlay: `/?tab=map&layer=drinking-water`

## Timberland trends

`data/timberland/trends.csv` is annual California timberland pesticide use from PUR site code 30000, Forest, timberland. Company names come from the operator names the site already publishes. Private individuals, couples, family trusts, and care-of personal names are grouped as Private landowners. Operators with no published name are Unknown. Forest Service district labels are merged as USDA Forest Service. Each ingredient’s pounds are listed under that ingredient.

Deep link, for example Humboldt: `/?tab=data&view=timber&county=Humboldt`

## Limits

- Section assignment is not a field-level location.
- Straddling sections are counted entirely in the centroid watershed.
- 2025 California PUR is a records-request release, not yet the published annual archive.
- Only California has comparable statewide pound data on this site.
- Service-area boundaries can be unverified or, in the EPA national file, modelled.
- Forests to Faucets is a national screening rank, not a local intake map.

Rebuild, with the PUR archives and the 2025 compact extract outside the repository:

```
python3 scripts/fetch_wbd.py --out data/raw/wbd
SPRAYMAP_PUR_DIR=data/raw/pur SPRAYMAP_WBD_DIR=data/raw/wbd SPRAYMAP_PUR2025_DIR=data/raw/pur2025 python3 scripts/build_watersheds.py
python3 scripts/build_drinking_water_sources.py
```
