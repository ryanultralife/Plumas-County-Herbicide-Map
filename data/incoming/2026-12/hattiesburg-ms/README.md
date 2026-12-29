# City of Hattiesburg (MS) public-records release: ditch and waterway herbicide spray maps 1-5, contracts and routes

- Source: City of Hattiesburg, Mississippi, City Clerk's Office, response to a public-records request (received 2026-12-23). 23 files.
- Raw files are held outside git and are not committed. Several are scans that show applicator license holders' names and addresses, insurance contacts, signatures, staff names and phone numbers. `hattiesburg-ms-documents.csv` lists every file with its SHA-256 and role. Two pairs of files are byte-identical duplicates (specifications "(1) (2) (3)" and "(1) (2) (4)"; notice to bidders "(1) (6)" and "(1) (7)").
- Mississippi is outside California, so the rows go to the 50-state staging layer (`staging.sources`, `staging.state_records`) only. Nothing was loaded to `public.*`.

## What the release is

| Group | Files | Content |
|---|---|---|
| Ditch Herbicide Spray Map 1-5 | 5 PDFs, 11x17, created 2020-11-24 | City maps of the ditches and waterways designated for herbicide spraying ("Herbicide Spray Areas" legend, light-cyan areas), with "N linear feet" labels. No product, rate or application date is printed. |
| Specifications | 3 DOCX (2 identical) | Bid specifications: the vendor sprays vegetative herbicides and aquatic brush control products bank to bank in and around city ditches and relief waterway rights-of-way, at least three times a year. Section 3.01 says maps 1-5 show the locations. One version runs January 1 to December 31, 2021; the ChemPro proposal copy runs April 1, 2023 to March 31, 2024. |
| ChemPro Services contracts | DOCX, executed agreement scan, proposal scan (23 pages), insurance, licenses, routes | Professional services agreement with ChemPro Services, Inc., effective 2020-02-18, labor and equipment only, three applications a year, February 18, 2020 to February 17, 2021. The City supplies the chemicals. |
| Fagan Tree and Spraying Services | executed agreement, 3 pages | Labor-only contract for ballfields, turf and ornamentals, with a price list of named sites (parks, City Hall, Hwy 49 medians and beds, school beds, ditches). Council memo dated January 3, 2023. No products, dates or coordinates. |
| Bid notices and council memos | notices to bidders, HVM bid sheet, 4 council cover sheets | Procurement documents. Council memos: ChemPro agreement (February 18, 2020), Hardy Vegetation Management bid accepted (January 19, 2021), Fagan agreement (January 3, 2023), ditch and waterway spraying specifications approved for advertisement (February 6, 2024). |

No application logs, product names, rates or quantities are in the release.

## Ditch spray areas

`hattiesburg-ms-ditch-spray-areas.csv`: 21 designated spray areas.

- The spray areas are the light-cyan polygons in the PDF vector drawing. They were polygonized and closed with a 6 pt morphological closing, giving 23 pieces on the five sheets (pieces under 300 pt^2 dropped).
- Each sheet was georeferenced with a similarity transform fitted to its printed street-name labels, matched to Census TIGER/Line 2024 road centerlines for Forrest and Lamar counties (NAD83 / UTM zone 16N). Median label-to-road distance: map 1 16 m, map 2 14 m, map 3 16 m, map 4 20 m, map 5 16 m. The transform parameters are in `hattiesburg-ms-map-georef-fits.json`.
- Pieces that overlap across neighbouring sheets (more than 30% of the smaller piece) were merged: map 2 with map 3 (5160 and 9,984 linear feet labels), and map 3 with map 4 (4,628 and 5,315 linear feet labels). One small unlabelled piece on map 5 was joined to the nearest area on that sheet (about 47 m away). 23 pieces became 21 areas.
- `lat`/`lon` is the representative point of the area polygon. The simplified polygon (WGS84, 6 decimals) is in `geometry_geojson`.
- `acres` is the polygon area of the drawn spray corridor (bank to bank), 648.57 acres in total. It is not a treated acreage reported by an applicator.
- 17 areas are in Forrest County and 4 in Lamar County (Census county polygons).
- `label_texts` lists the printed "N linear feet" labels assigned to each area (nearest area on the same sheet). Labels are repeated along long ditches and on neighbouring sheets, so the lengths are not summed. All 38 labels are listed in `hattiesburg-ms-ditch-spray-labels.csv`.

These are locations the City designated for ditch and waterway herbicide spraying. They are **not records of applications**. `year` is stored null.

## Staging

| staging source | id | rows | geolocated |
|---|---|---|---|
| `ms_hattiesburg_ditch_spray_areas` | 138 | 21 | 21 |

- MS staging before: 1,999 rows (MSARNG Camp Shelby cogongrass 1,983; DOI fuels chemical 16). After: 2,020 rows.
- The Mississippi state page and `states/maps/ms.png` are updated to show the 21 areas, labelled as designated spray areas, not application records.

## Other documents

- **Fagan contract sites**: named sites only (for example Tatum park ballfields, City Hall, Town Square Park, Hwy 49 medians, San Antonio Ditch, Timberton Ditch). No coordinates, products or dates, so they are not turned into rows.
- **Routes** (`ChemPro Services Spray Contract Routes.pdf`, 5 pages): transcribed; see the route atlas section below.
- Licenses, insurance, fleet lists and the W-9 in the ChemPro proposal are not data and are not reproduced.

## Route atlas

`ChemPro Services Spray Contract Routes.pdf` has five scanned DeLorme Street Atlas pages: one city overview and four detail pages. The routes are blue lines drawn on the maps, and the notes are printed labels with leader lines. There is no handwriting, product, rate, date or acreage on these pages.

- Each page was aligned to Census TIGER/Line road centerlines at the printed map scale, and the blue lines were compared with the 21 staged areas. The alignment is coarse (control-point residuals of about 20-70 m), so each match was checked by eye.
- `hattiesburg-ms-route-area-coverage.csv`: 18 of the 21 staged areas carry a route line. Areas 01, 12 and 17 do not. Areas 06, 13, 15 and 21 are only partly covered by the route.
- `hattiesburg-ms-route-notes.csv`: the six distinct route notes, stored as fixed instruction codes and linked to the staged area they point to. Five of them are repeated on the overview page and are counted once. Coordinates are approximate (about 100 m).
- `hattiesburg-ms-route-unmatched-marks.csv`: one short blue mark south of US Hwy 98 between University Pl and Lakewood Dr, about 1.3 km from the nearest staged area. It has no label, date or size, so it is listed but not staged.
- No new staging rows. The routes repeat the staged areas, and adding them again would count the same places twice. The Mississippi page and map are unchanged.
- Pages 22 and 23 of the ChemPro proposal are copies of Ditch Herbicide Spray Maps 1 and 2.

## Questions for the source

Tracker id: hattiesburg-ms-city-herbicide.

1. The ChemPro route atlas (pages 1 and 4) has a short blue route mark on the south side of US Hwy 98 between University Pl and Lakewood Dr. It is not on Ditch Herbicide Spray Maps 1-5. Was this a spraying location?
2. Three areas on Ditch Herbicide Spray Maps 1-5 have no route line on the ChemPro route atlas: the 422 linear foot area northeast of US Hwy 49 at Rawls Springs Loop (map 1), the corridor along I-59 (map 2) and the area near Helveston Rd (map 4). Were these left off the route on purpose?

## Confidence

- Area outlines: medium. They are digitized from the city's own vector drawings, and the georeferencing fits the street labels to within about 14-20 m median, but the outlines follow the drawn corridors, not surveyed ditch banks.
- Labels: high (native PDF text).
- Route atlas: high for the note wording, medium for the match of each route line to a staged area.
- Document descriptions: high for text documents, medium for scans (OCR).

## Withheld

Applicator license holders' names, license numbers and addresses; insurance producer contact names, phones and emails; signatures; city staff and official names; phone numbers and mailing addresses. Contractor company names (ChemPro Services, Inc., Fagan Tree and Spraying Services, Hardy Vegetation Management) are kept.

## Files

- `hattiesburg-ms-ditch-spray-areas.csv`: 21 areas, staging column order plus sheet, label and geometry columns.
- `hattiesburg-ms-ditch-spray-labels.csv`: 38 printed length labels and the area each was assigned to.
- `hattiesburg-ms-documents.csv`: the 23 released files.
- `build_hattiesburg_ms_routes.py`: writes `hattiesburg-ms-route-area-coverage.csv`, `hattiesburg-ms-route-notes.csv` and `hattiesburg-ms-route-unmatched-marks.csv`.
- `hattiesburg-ms-map-georef-fits.json`: georeferencing transforms per sheet.
- `normalize_summary.json`: counts and checks.
- `../normalize_hattiesburg_ms.py`: builds the CSVs from the raw folder, the TIGER road folders, the TIGER county shapefile and the fits file.

Usage (from the repo root, raw files kept outside the repo):

    python3 data/incoming/2026-12/normalize_hattiesburg_ms.py <raw release folder> --out data/incoming/2026-12/hattiesburg-ms --tiger <tl_2024_28035_roads folder> <tl_2024_28073_roads folder> --county <tl_2023_us_county.shp> --fits data/incoming/2026-12/hattiesburg-ms/hattiesburg-ms-map-georef-fits.json
