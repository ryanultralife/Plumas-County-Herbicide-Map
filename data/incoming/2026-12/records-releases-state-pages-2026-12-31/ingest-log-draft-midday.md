# Ingest log drafts for the December 31, 2026 midday releases

Draft only. Do not add these entries to data/ingest_log.json until the data and state pages are live. Use build/log_ingest.py and look up each staging source id by source_key after loading.

- **Calhoun County, IL herbicide spot treatments, 2026**: state IL; county Calhoun; kind **applications**; rows **46**; unit **applications**; link /states/illinois/; request id il-calhoun-county-herbicide.
  - Summary: 46 dated records of herbicide spot treatments by Calhoun County staff, May 20 to October 1, 2026, covering 35 dates. Count as 46 applications. 25 repeated spreadsheet rows are held and not loaded. None are mapped.
- **Calhoun County herbicide product quantities, by year**: state IL; county Calhoun; kind **other**; rows **4**; unit **annual total rows**; link /states/illinois/; request id il-calhoun-county-herbicide.
  - Summary: 4 approximate annual product quantities for Calhoun County, Illinois, in 2026: Crossroad 40 gal, Radar LV 15 Gal, Bullzeye 50 Gal and Tordon RTU 30 gal. These are yearly totals, not individual applications, and none are mapped.

Use the staging source id obtained after loading for each source separately.

- **City of Barre, VT pesticide applications, 2023-2026**: state VT; county Washington; kind **applications**; rows **6**; unit **visits (13 product rows from 6 visits)**; link /states/vermont/; request id vt-barre-city-herbicide.
  - Summary: 13 product rows from 6 visits at Hope Cemetery and City Hall Park in Barre, Vermont, May 19, 2023 to June 6, 2026. Count 6 visits, not 13 applications. All 13 product rows are mapped approximately to the named public place. The oversized values and the areas recorded as 3999996 sqft are kept as recorded and excluded from every total.

Use the staging source id obtained after loading for each source separately.

- **LaSalle County, IL guard rail herbicide spraying, 2020**: state IL; county LaSalle; kind **applications**; rows **13**; unit **daily applications (14 rows, 13 daily applications)**; link /states/illinois/; request id il-lasalle-county-highway-engineer-herbicide.
  - Summary: 14 rows representing 13 daily applications of guard rail herbicide in LaSalle County, Illinois, from June 3 to June 24, 2020: 11 daily handwritten sheets and 3 additional dated groups from the county summary table. The two June 16 rows count as one daily application. Not mapped. The records give daily gallons or spray mix, lengths and rates; no individual product quantities are recorded except as rates. Independent second reading of the scan completed. Page 1 prints Esplanade EPA # as 452-1516; this may be a misprint for 432-1516. The printed number is retained as written. Page 4 (June 3) records 4 gal/ acres. Page 5 (June 4) records GALLONS 225 and names Ru / Hyvar on a separate line beside 7.16 / Acre. Page 6 (June 5) records Hyvar / RU mix, 275 gal. Page 7 (June 9) has an unclear CH 21 E21 length and a CH 21 subtotal of 1865.5; the readable CH 21 E2175 lengths, 475 and 715.5, sum to 1190.5. Subtotal for main daily entries with a clear amount and a written gallon unit: 1,575 gallons, of which 1,125 gallons are explicitly labeled as mix and 450 gallons are labeled only as gallons; page 9 (June 11, 225 with no unit), page 11 (June 16, unclear amount), and the two additional 50-gallon entries are excluded.

Use the staging source id obtained after loading for each source separately.

## Mariposa County, California

No public log entry until the later map rebuild. Draft entries are in ../ca-mariposa-ag-pesticide-use-roster-2026-12-31/ingest-log-draft.json: 60 individual permit use reports (276.80 lb active ingredient) and, separately, 1,012 monthly summaries (2,220.62 lb active ingredient).
