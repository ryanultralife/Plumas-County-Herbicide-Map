# Midday out-of-state releases, 2026-12-29

Data-only load of records received in the December 29 midday inbox sweep. Raw files are held outside git.

## Adams County, CO

Tracker id: `co-adams-county-herbicide`.

Staging source 184, `co_adams_county_parks_spraying_2026`, holds 63 application records for 2026:

- 11 spraying survey records from the shapefile. The all-records PDF is the same 11 records and is not loaded again.
- 1 survey export dated 2026-03-19, from a sprayer session archive.
- 51 sprayer session or snapshot reports that include a spray note.

One archive copy is byte-identical to the other copy of the same session archive and was not loaded. Fifteen weather snapshots have no spray note and are not application records. One April 22 fairground disc-golf job was recorded on two devices four minutes apart; only one copy is staged.

Eight rows have coordinates: six survey lines, placed at the midpoint of the recorded line, the March 19 survey point, and one session coordinate. All eight fall in Adams County. The Colorado page and map now show 2,009 state and local records, up from 1,946.

Two survey rows have tank levels that do not match the recorded mix used: October 7, 2026 (start 50, end 45, mix used 0.5) and October 8, 2026 (start 0, end 5, mix used 35). Their acres are kept as recorded and not used in totals. The October 14, 2026 broadcast row lists Chemical 1 as Other; the new-chemical field says Imidacloprid. Both issues were already asked.

Session acres are filled only when the note states acres sprayed or used. A tank-mix size is not treated as acres sprayed. Staff names, emails and the archive names that contain staff first names are not committed.

## Hancock County, IA

Tracker id: `ia-hancock-county-roadside-herbicide`.

Staging source 185, `ia_hancock_county_contractor_spray_logs_2026`, holds 22 contractor spray-log rows: 4 road brush control rows and 18 secondary-road ditch rows, including the May 20 Bridges row and the July 10 respray. They are township names, not coordinates, so the Iowa page is unchanged.

The logs reconcile the 2026 annual summary in source 180:

- TerraVue is 117.03 pounds on the ditch log, matching the 117.03 listed as gallons on the annual summary.
- MSM60 is 85.2 oz on the brush log, matching the 85.2 listed as gallons on the annual summary. The 12% tank-mix figure was already asked.
- Method 7.99 gallons and Vastlan 42.6 gallons match the annual summary.
- Freeflexx 149.4 gallons matches Freelexx 149.40 gallons.
- Premier 90 is 7.1 gallons on the brush log and 99.6 quarts on the ditch log. The annual summary lists 106.70 gallons.

The ditch log prints Total Gal 4,980. The 16 township gallon figures plus the July 10 respray of 150 add to 4,980. The Bridges 75 gallons are not in that printed total.

The Gal column is kept as spray volume, not as a product quantity. Source 180 is unchanged.

## Forest Preserve District of Will County, IL

Tracker id: `il-will-county-forest-preserve-herbicide`.

The GIS files, herbicide list and response letter match the files loaded in source 178 and the earlier originals, by SHA-256. No new features were added.

The December 29 clarification says the three aquatic glyphosate treatments on July 23, 2025 were three separate polygons, and that the product was diluted to a 5% solution. It does not say whether 6,850 is shared or per polygon. Those three polygons are already in source 26 (`il_fpdwc_prev_8138`, `il_fpdwc_prev_8140`, `il_fpdwc_prev_8142`). Their stored rows were backed up in `staging._undo_will_fpdwc_clarification_20261229` and annotated with the clarification. The amount stays out of totals. The overlap file flags are updated the same way. The Illinois page is unchanged.

## City of Rutland, VT

Tracker id: `vt-rutland-city-herbicide`.

Staging source 186, `vt_rutland_city_knotweed_application_2026`, holds one handwritten application sheet dated 2026-09-16 at the Godnick Adult Center. The product is read as Roundup Cross + weed killer type concentrate, EPA 71995-25. The sheet says 2.5 + 1.8 = 4.3 oz of pesticide and 1.75 gal of dilution with water. It is not geocoded, so the Vermont page is unchanged.

The July 21, 2026 invoice for one unit of 41% glyphosate concentrate, $39.99, is a purchase, not an application. It is in `rutland-vt-purchase-reference.csv` and is not staged. The neighboring street address and applicator details are withheld.

## Jasper County, IL

Tracker id: `il-jasper-county-herbicide`.

The Highway Department said it keeps no application logs. The map highlights guardrail locations and gives approximate application-rate information: 1 pint of 2,4-D per acre, 1 quart of Roundup, and 10 gallons of water, sprayed 6 ft wide along guardrail, and typically 2 applications per year. These are approximate rates and guardrail locations, not dated applications, so nothing was staged. See `jasper-il-guardrail-rate-reference.csv`.

## Calumet County, WI

Tracker id: `wi-calumet-county-highway-herbicide`.

The Highway Department said no dated spray records exist and gave approximate quantities. Staging source 187, `wi_calumet_county_highway_approximate_use_2026`, holds four source-stated approximate summaries, labeled approximate and kept out of totals:

- roughly 300 gallons of Cornerstone mixed product annually, throughout the year as needed;
- about 2,000 gallons of 2,4-D final mix in May 2024;
- about 2,000 gallons of 2,4-D final mix in May 2025;
- roughly 1,000 gallons of water with 24 oz Escort XP, 3 gallons HighNoon, 3 quarts Plateau and 2.5 gallons MSO, sprayed in May 2026.

No estimate was calculated from these figures. They are not mapped, so the Wisconsin page is unchanged.

## Looked at, nothing to load

- City of Sanford, ME (`me-sanford-city-herbicide`): acknowledgement that the City is researching whether records exist.
- TCEQ (`tx-tceq-atrazine-test-results`): PIR 27-124569 confirmation, due 2027-01-13. No test results.
- MWRD Chicago (`il-mwrd-chicago-water-herbicide`): extension letter; response expected by 2027-01-06.
- Jo Daviess County, IL (`il-jodaviess-county-herbicide`): Planning and Development denied the request because that department does not apply herbicides. A forward to other departments was already requested.
- Dallas County, MO (`mo-dallas-county-herbicide`): the reply quotes one sentence of the request and does not say whether records exist. A confirmation was already requested.

## Questions for the source

No new questions. The Adams tank figures and the Other product, the Hancock 12% MSM60 figure, and the Will County 6,850 amount were already asked.
