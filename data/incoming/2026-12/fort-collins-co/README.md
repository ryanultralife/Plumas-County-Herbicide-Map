# City of Fort Collins (CO) records release PRR-1033-2026: Streets spray log, CDPS pesticide annual reports 2020-2025 and PDMP v.3

- Source: City of Fort Collins, Colorado, response to records request PRR-1033-2026, released as one zip archive of 13 files (55 MB).
- Archive SHA-256: `8418f1b8eb74b05224f2719bf9cebde8e18cf77d07becb569ba70c4a6f6a1315`
- Tracker row: `fort-collins-city-herbicide` in `data/records_requests.json` (updated separately).
- Received: 2026-12-24
- Raw files are held outside git and are not committed. Per-file SHA-256 values are in `fort-collins-co-file-inventory.csv`; all 13 files matched.
- Colorado is outside California, so the rows go to the 50-state staging layer (`staging.sources`, `staging.state_records`) only. Nothing was loaded to `public.*`, and the root `index.html`, `states/index.html` and `CELLS_KEY` were not changed.

## The 13 files

| file | content |
|---|---|
| Streets Pesticide Applicaiton Log.xlsx (sic) | Streets Department Spray Log. Header plus **one** application row: July 2, 2026, Timberline Recycle Center, Milestone (EPA 62719-519), dilution 1.5 oz/gal, applied 6 oz in 4 gallons, area treated "Native grass/ no -mow management area", target thistle and broadleaf weeds, directed foliar application by backpack sprayer, applicator "City Crew". |
| COG860039 Signed 2020 Pesticide Application Near Water Annual Report .pdf | CDPS annual report for 2020: park ponds (combined), Natural Areas, mosquito control. 15 pages. |
| 2021 Pesticide Applied Near Water Annual Report SIGNED.pdf | 2021: Natural Areas, mosquito control, ponds (combined product table "Pesticide Applications in Ponds 2021" and treated-ponds map). 21 pages. |
| 2022_Application of Pesticides near water_Annual_Rpt SIGNED.pdf | 2022: areas 1 and 2, six park ponds. 25 pages. |
| 2023_Pesticide_Discharge_Annual_Report.pdf | 2023: mosquito control, Natural Areas, nine park ponds, stormwater. 33 pages. |
| City of Fort Collins Storm Water Pesticides Annual Report 2023 - 01112024.pdf | 2023 stormwater area only; same values as area 4 of the full 2023 report. 2 pages. |
| 2024 Pesticides Annual Report Form.pdf | 2024: mosquito control, Natural Areas, nine park ponds, stormwater (stormwater pages have embedded fonts that do not extract as text; read from page images). 37 pages. |
| 2024 Storm water  Pesticides Annual Report Form (002).pdf and ... (002) (1).pdf | Two identical copies of the 2024 stormwater form pages. Area name, size and product names blank; the quantity column shows lb 1.375, lb 5.625 and lb 9.625, matching Escort, Open Sight and Overdrive on the stormwater pages of the full 2024 report. 2 pages each. |
| 2025 Pesticides Annual Report Form .pdf | 2025: mosquito control area only, plus six maps of 2025 mosquito spray areas (July 17 to Aug 28). 12 pages. |
| 2025 Storm water  Pesticides Annual Report Form.VMR..pdf and ... VMR. (1).pdf | Two identical copies of the 2025 stormwater form pages. Area name, size, dates and product names blank; the quantity column shows lb 3, lb 3.1 and lb .4. 2 pages each. |
| Pesticide Discharge Management Plan v.3 complete(1).pdf | Pesticide Discharge Management Plan, version 3 (context only). 70 pages. |

The annual reports are Colorado Discharge Permit System (CDPS) "Annual Report for Discharges from the Application of Pesticides" forms under permit COG860039. Each pest management area section gives the area name, the treatment area size, the applicator company, the application start and end dates, the target pests, and a table of products with EPA registration numbers, quantities (lb or gal) and application methods. They are annual totals per area, not individual applications.

## Normalization

- The Streets log is the only application-level record in the release. The log covers only 2026 and has one row, so the annual reports supply 2020-2025.
- Annual report rows are staged as **one row per pest management area per report year** (39 rows), with the product lines in `raw_props.products`. They are labelled `record_type: annual report summary`.
- Duplicates: the standalone 2023 stormwater report repeats area 4 of the full 2023 report, and the standalone 2024 stormwater form pages match the 2024 stormwater quantities. Neither is staged separately.
- The 2025 stormwater form pages give three quantities with no product names, area or dates. They are catalogued only and not staged.
- Programs are identified from the products and target text: Natural Areas near water (herbicide), citywide mosquito control (larvicide and adulticide products, not herbicides), park ponds (aquatic algaecides and herbicides) and stormwater areas (herbicide).
- **2022 label swap:** in the 2022 report, area 1 is named "City of Fort Collins Natural Areas" with the Natural Areas Department as applicator and size 11.1 acres, but its target text and products (Altosid, BVA2, Vectobac, Aqua Perm-X) are mosquito control. Area 2 is named "City of Fort Collins Parks, Golf Courses, and Cemetaries" with Vector Disease Control International as applicator and size 18,727 acres, but its target text and product (Garlon 3a) are Natural Areas herbicide use. The printed names are kept in `raw_props.area_name_as_printed`; the program is assigned from the products and target text; both rows are marked medium confidence because the size may belong to the other area.

## Staged rows (staging source 155, `co_fort_collins_pesticide_records_prr_1033_2026`)

| year | rows | what |
|---|---:|---|
| 2020 | 3 | ponds (combined, 4.95 ac), Natural Areas (9.04 ac), mosquito control (18,727 ac) |
| 2021 | 3 | Natural Areas (14.06 ac), mosquito control (18,727 ac), ponds (combined, 6.35 ac) |
| 2022 | 8 | mosquito control, Natural Areas, six park ponds |
| 2023 | 12 | mosquito control, Natural Areas (152 ac), nine park ponds, stormwater (57 ac) |
| 2024 | 12 | mosquito control, Natural Areas (50.4 ac), nine park ponds, stormwater (102 ac) |
| 2025 | 1 | mosquito control (18,727 ac) |
| 2026 | 1 | Streets Department spray log entry |
| total | 40 | |

- `acres` is the "Size of Treatment Area" printed on the annual report. Summed over the 39 annual summaries it is 112,800.4 acres, but 112,362 of that is the 18,727-acre citywide mosquito control program area counted once per year (six years), so the sum is not a treated-acreage total. The Streets row has no acreage.
- Product quantities are kept as written, with the lb or gal column they were written in. Two 2023 stormwater continuation lines ("Total Weeder64" 3.50, "Total Aquasweep" 2.00) are on a list headed "Gallons or Pounds" and are kept with that unit note. Harpoon Granular is written in the Gal column in 2022 (40) and 2023 (80) and in the lb column in 2024 (120); kept as written.
- Products include Milestone, Garlon 3a, Rodeo, Glystar Plus, Habitat, aquatic products (Captain XTR, Aquathol K, SeClear, Cutrine, Sonar One, Green Clean Pro, Reward, Clearcast, Stingray, Nautique, Harpoon, Clipper), stormwater herbicides (Copperhead, Tribune, Hardball, Aquasweep, Weeder64, Escort, Open Sight, Overdrive, Quinstar 4L, Vista), adjuvants (Dyne Amic), and mosquito products (Altosid, BVA2 Larviciding Oil, Vectobac G and Gs, Aqua Perm-X UL 30-30). The 2024 Natural Areas page prints Rodeo as EPA 62719-327 (2021 prints 62719-324); kept as printed.
- Location: no coordinates are given, so lat/lon are null for all 40 rows and nothing is drawn on the map. `raw_props.loc_quality` says: Streets row "facility and street name only (street number withheld); not geocoded"; park ponds "named park pond; not geocoded"; Natural Areas "program area, multiple locations; not geocoded"; mosquito control and stormwater "program area, citywide; not geocoded". No city centroid was assigned.
- County: Larimer. `helicopter` is false (all methods are ground methods; truck-mounted ULV for mosquito adulticide).

## Checks

- All 13 raw files matched the SHA-256 values recorded in the transcription.
- The Streets log row read from the workbook matches the transcription (date, product, EPA number, amount, method).
- 135 of 146 product lines were found with the same product name and quantity in the PDF text layers. The 7 lines on the 2024 stormwater pages have no usable text layer and were read from page images. The 4 remaining lines are in the 2021 combined pond table, where product names are split across lines in the text layer; that table was checked against the page image.
- The standalone 2023 stormwater report lists the same products as area 4 of the full 2023 report.

## Confidence

- Streets log row: high (read directly from the workbook).
- Annual summaries: high that the values are as printed on the city reports; they are annual totals per area, not single applications. Medium for the two 2022 rows with swapped labels.

## Staging

| staging source | id | rows | geolocated |
|---|---|---:|---:|
| `co_fort_collins_pesticide_records_prr_1033_2026` | 155 | 40 | 0 |

- CO `staging.state_records` before: 1,932 rows, of which 1,906 are counted on the state page (the 26 Elbert County schedule rows are planned and not counted). After: 1,972 rows, 1,946 counted.
- `staging.us_map_agg` has no `state_records` rows for Colorado (its `state_records` rows are Oregon only), so it was not changed.
- Colorado state page: counted records updated from 1,906 to 1,946. `states/maps/co.png` keeps the existing map image and updates the "State / local public records" count to 1,946, its source line, and the footer sources. No points were added because the new rows have no coordinates. (The map card previously showed 1,633 and did not mention Elbert County.)

## Pesticide Discharge Management Plan v.3 (context only)

The PDMP for permit COG860039, revised September 20, 2023, describes how the city manages pesticide discharges near water. It has sections on Natural Areas pest management and on aquatic weed management in city-owned ponds, and appendices: the city vegetation management guidelines (Sept 2015), the Natural Areas herbicide spill plan (Jan 10, 2023), the mosquito control contractor's PDMP for mosquito management in Fort Collins (revised Sept 19, 2023), and general treatment location maps. It contains no application records and was not staged.

## Files

- `fort-collins-co-transcription.txt`: transcription used by the normalizer.
- `fort-collins-co-file-inventory.csv`: the 13 released files with role, pages and SHA-256.
- `fort-collins-co-streets-log.csv`: the Streets log row (street number withheld).
- `fort-collins-co-annual-report-areas.csv`: one row per pest management area per report year.
- `fort-collins-co-annual-report-products.csv`: product lines per area and year, as written.
- `fort-collins-co-catalogued-not-staged.csv`: duplicate submissions, the 2025 stormwater quantities without product names, maps, and the PDMP.
- `fort-collins-co-staged-rows.csv`: the 40 rows as inserted into `staging.state_records`.
- `normalize_summary.json`: counts and checks.
- `../normalize_fort_collins_co.py`: builds the CSVs.
- `edit_co_map.py`: updates the text on the existing `states/maps/co.png`.

Usage (from the repo root):

    python3 data/incoming/2026-12/normalize_fort_collins_co.py <raw release folder>

## Withheld

City staff, contractor and state contact names, titles, signatures, phone numbers, cell numbers and email addresses on the annual reports and the PDMP; mailing and street addresses of the city, contractors and contacts; the street number of the Streets log location (the facility name and street name are kept); workbook metadata that names a staff account. Applicator company names (Vector Disease Control International, Aquatics Associates, Vegetation Management Resources) and the "City Crew" applicator label are kept.
