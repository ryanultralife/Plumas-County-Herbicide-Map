# Watersheds, drinking-water sources, and timberland trends

These files are precomputed so the public pages do not scan the live applications table.

## Watershed pesticide totals

California totals come from the official CDPR Pesticide Use Report archives for 2020–2024:

https://files.cdpr.ca.gov/pub/outgoing/pur_archives/

2025 was requested, but it was not in that official archive when these files were built.

Each record is placed by its COMTRS survey section at CDPR’s official PLSS centroid (`scraper/cdpr_plss_centroids.csv.gz`). The live map database is not used for these totals. Most stored California coordinates are still approximate, and a statewide coordinate repair is paused.

Pounds are the sum of `lbs_chm_used` for every ingredient with `chem_code > 0`. Product weight is not used as the pesticide amount. Adjuvant products, flagged `confid_sw = X` in the PUR product table, are left out of pesticide pounds. Their product pounds are kept separately on the timberland table.

A PLSS section is about one square mile and can cross a watershed line. The whole section is assigned to the USGS Watershed Boundary Dataset unit that contains the official section centroid. A section is flagged as straddling when sample points about 800 metres from the centroid fall in more than one HUC12.

Records with no COMTRS, no CDPR centroid, or a centroid outside the watershed layer are reported as unplaced. County-level-only records, including USGS county estimates, are left out of watershed totals.

Oregon mapped records in the public Oregon aggregate have application counts and acres, not pounds. They are listed separately. Other state pages that only publish county estimates or static maps are not rolled into watershed pound rankings.

Coverage differs a lot between states. National rankings reflect what has been reported and collected.

Shareable views:

- Watershed map: `/?tab=map&layer=watersheds&huc=180102091006`
- California HUC8 ranking: `/?tab=data&view=watersheds`
- Rankings file: `data/watersheds/rankings.json`

The rankings file lists the California HUC8 top 10 for the latest full year, 2024, two ways: herbicides only, and all pesticides. Herbicide class follows the site's `chem_class` rule. Sulfur is classed as a fungicide and petroleum/mineral oils as adjuvants, so those high-pound groups do not drive the herbicide ranking. Each ranked watershed includes name, HUC, main county, pounds, application count, top three chemicals and a deep link.

## Drinking-water sources

The water-test maps can show an optional overlay of published source information:

- California public water system service areas from the State Water Board system-area boundary layer, joined to Drinking Water Watch primary source type (surface water or groundwater).
- EPA public water system service areas for other states that already have a water-test map, joined to EPA ECHO primary source type.
- USDA Forest Service Forests to Faucets 2.0 importance ranking for surface drinking water, joined to California HUC12 units.

Exact intake locations are not public and are not shown. Private intakes, contact names, phones and emails are omitted. The overlay can be viewed across California, including the North Coast, even where no water-test sites are mapped yet.

The Nature Conservancy 2012 California source-watershed layer was not included. The public ArcGIS item has an empty license field, so redistribution terms are not clear.

Deep link for the California overlay: `/?tab=map&layer=drinking-water`

## Timberland trends

`data/timberland/trends.csv` is annual California timberland pesticide use from PUR site code 30000, Forest, timberland. Company names come from the operator names the site already publishes. Unnamed operators, including private individuals whose names are not published, are grouped as Unknown. The summary reports how much of the pound total is unnamed.

Deep link, for example Humboldt: `/?tab=data&view=timber&county=Humboldt`

## Limits

- Section assignment is not a field-level location.
- Straddling sections are counted entirely in the centroid watershed.
- 2025 California PUR is not in the official archive used here.
- Other states do not have a comparable statewide pound census on this site.
- Service-area boundaries can be unverified or, in the EPA national file, modelled.
- Forests to Faucets is a national screening rank, not a local intake map.

Rebuild:

```
python3 scripts/fetch_wbd.py
python3 scripts/build_watersheds.py
python3 scripts/build_drinking_water_sources.py
```
