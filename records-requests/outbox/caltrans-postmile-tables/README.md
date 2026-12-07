# Caltrans postmile tables (county, state route, postmile range)

Prepared 2026-12-07. One CSV per Caltrans records request filed 2026-12-04 (tracker rows `caltrans-*` in `data/records_requests.json`), listing every state highway route in each county the request names, with its begin and end postmile in that county. They exist so a clarification reply can be sent the same day if an agency asks for locations as county / route / postmile range, as Caltrans District 4 did on 2026-12-07 for R056712-120426. Nothing has been drafted or sent for the other districts. The District 4 reply draft is in `records-requests/outbox/2026-12-07-caltrans-d4-clarification/`.

Not included: `caltrans-d2` (Plumas / Lassen, September request) and `caltrans-d3` (Lake Tahoe basin, refused).

## Source

Caltrans GIS, State Highway Network Postmiles (SHN_Postmiles, layer 0, 5,238 segment records). The layer is Caltrans' linear referencing network for the State Highway System, so every value here is a Caltrans postmile and none is computed or estimated.

- Service: https://caltrans-gis.dot.ca.gov/arcgis/rest/services/CHhighway/SHN_Postmiles/FeatureServer/0
- Same data published at: https://data.ca.gov/@caltrans/state-highway-network-postmiles (the open data page says the geometry is based on the extraction from TSN on 10 October 2022; the page showed last updated 2026-12-06)
- Retrieved: 2026-12-07 (all records, attributes only, no geometry)
- Fields used: County, District, Route, RteSuffix, RouteType, PMPrefix, PMSuffix, bPM, ePM, AlignCode
- Caltrans Postmile Query Tool, for spot checks or for an agency that wants to verify a value: https://postmile.dot.ca.gov/PMQT/PostmileQueryTool.html

## Method

1. Each source record is one highway segment for one carriageway (left, right or an independent alignment) with the same county, route, postmile prefix and postmile suffix.
2. Records were kept where District equals the request's district and County is one of the request's counties. Kern is split between District 6 and District 9, so `caltrans-d6` and `caltrans-d9` each take only their own part of Kern.
3. Left and right carriageway records of the same postmile route were merged into one interval (they carry the same postmile range), and touching intervals (gap of 0.0015 mile or less) were joined. Segments separated by a bigger gap, or that carry a different postmile prefix, stay separate.
4. `pm_begin` and `pm_end` are the lowest begin and highest end postmile of the route's main-line segments in the county, shown as Caltrans gives them (with prefix or suffix). `segments` lists each main-line segment, so disjoint pieces, realigned pieces and gaps can be seen. `independent_alignment_segments` lists segments with an L or R postmile suffix (independent alignments); they are left out of `pm_begin` and `pm_end` unless the route has nothing else in the county.

## Reading the values

- Postmile prefixes are Caltrans' own codes and appear as given (R, T, L, M, N, D, S, H, C, G). The layer stores equations only through the prefix, not as separate rows.
- A prefix on one end only (for example `R0.000` to `8.036`) means the route changes prefix partway through the county; `segments` shows each piece.
- Route labels: `I-` Interstate, `US-` U.S. route, `SR-` state route. A trailing S or U is the route suffix in the Caltrans data (for example I-880S).
- Postmiles reset to 0 at each county line, so a range only makes sense together with its county.

## Row counts

`Route entries` is the number of CSV rows (one per county and route). `Segments` is the number of distinct postmile segments behind them.

| Tracker row | Counties | Route entries | Segments |
|---|---|---|---|
| caltrans-d1 | Humboldt | 11 | 77 |
| caltrans-d1-delnorte-mendocino-lake | Del Norte, Mendocino, Lake | 19 | 135 |
| caltrans-d2-north-valley | Siskiyou, Modoc, Shasta, Trinity, Tehama | 28 | 184 |
| caltrans-d3-valley-sierra | Butte, Colusa, El Dorado, Glenn, Nevada, Placer, Sacramento, Sierra, Sutter, Yolo, Yuba | 68 | 317 |
| caltrans-d4 | Alameda, Contra Costa, Marin, Napa, San Francisco, San Mateo, Santa Clara, Solano, Sonoma | 88 | 388 |
| caltrans-d5 | Monterey, San Luis Obispo, Santa Barbara, Santa Cruz, San Benito | 41 | 239 |
| caltrans-d6 | Fresno, Kern (District 6 part) | 29 | 150 |
| caltrans-d6-tulare-kings-madera | Tulare, Kings, Madera | 25 | 98 |
| caltrans-d7 | Los Angeles, Ventura | 50 | 210 |
| caltrans-d8 | San Bernardino, Riverside | 43 | 206 |
| caltrans-d9 | Kern (District 9 part, eastern Kern) | 5 | 31 |
| caltrans-d9-inyo-mono | Inyo, Mono | 19 | 79 |
| caltrans-d10 | Stanislaus | 9 | 40 |
| caltrans-d10-sj-merced-foothills | San Joaquin, Merced, Alpine, Amador, Calaveras, Mariposa, Tuolumne | 41 | 225 |
| caltrans-d11 | San Diego, Imperial | 29 | 198 |
| caltrans-d12 | Orange | 17 | 76 |

## Not found and caveats

- Every county named in every request has at least one route in the layer, so no county came back empty and no value is marked not found.
- These tables list the full network for the named counties and are not narrowed to any area an agency may say it treats.
- If an agency's own tool shows a different begin or end postmile for a route, use the agency's value.
