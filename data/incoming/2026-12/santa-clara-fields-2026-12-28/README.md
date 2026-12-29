# Santa Clara permitted-site links, 2022 and 2024

Existing PUR applications in Santa Clara County are linked to the county's permitted-site boundaries. Application rows, coordinates, `map_agg` and `map_totals` are unchanged, and `CELLS_KEY` is not bumped.

## Why a side table

The map groups applications into cells meant to stand for survey sections. For these rows the stored section points are the approximate `comtrs_centroid` positions, 1.4 to 11.5 km (median 5.3 km) from the CDPR section centres. Moving only the matched 2022 and 2024 rows onto fields would add about 560 field cells beside the 189 cells these rows now share with the other years and the unmatched rows. The map popup also describes every PUR dot as a section centre. So the link is stored beside the applications and the fields are drawn as a separate layer.

## Matching

- Only exact permit + site + year matches are used. Site ids are compared as written, without stripping leading zeros. Permit numbers differ only by letter case, as in the existing permit lookup. No match relied on loose site matching.
- Each join row has one `app_id` (`pur:{year}:{use_no}`). Every matched row was checked against the CDPR udc record and the database row. Grower id, date, commodity code, year, county and acres agree, and the stored amount is one of that record's pounds figures.
- Matches on permit and year alone are not used.

| Year | Exact matches | Linked | Fields | Skipped: far from reported section | Skipped: grower id for another year |
|---|---|---|---|---|---|
| 2022 | 23,892 | 21,956 | 397 | 1,921 | 15 |
| 2024 | 28,378 | 24,649 | 412 | 3,725 | 4 |
| Total | 52,270 | 46,605 | 809 | 5,646 | 19 |

- A row is skipped when the boundary is more than one mile from the reported section in the CDPR Santa Clara PLSS layer. Many of these boundaries sit in a different township than the section they are labelled with.
- A row is also skipped when its CDPR grower id carries the following year's digits.
- The latest permit version for each year is used. All parts of a site stay together in one feature.

## Outputs

- `data/field_boundaries/santa_clara_fields.geojson`: permitted site boundaries, labelled as not treated acres. Ids are opaque. No permit numbers, site ids, names or addresses are included. Outlines are simplified to about 2 m.
- `staging.santa_clara_fields` and `staging.santa_clara_field_links`: private side tables with row level security on and no public access. See `santa_clara_fields.sql`.
- `summary.json`: counts by year.

**Confidence: moderate.** The application-to-site match is exact, but a boundary is the permitted site, not the area that was treated.

## Reproduce

`build_santa_clara_fields.py` needs shapely, pyproj and pyshp. The PUR join files, the CDPR udc files and the CDPR PLSS shapefile are kept outside the repository. Row-level links are written outside the repository and loaded to the staging tables only.
