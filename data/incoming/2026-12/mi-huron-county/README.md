# Huron County, Michigan: contractor application forms for county buildings and grounds, 2026

Tracker id `mi-huron-county-herbicide`. Released by Huron County and retrieved 2026-12-30.
Prepared for the December 30 daily batch. **Not loaded. No database writes have been made.**

The release is one 4-page scan of contractor application forms from Lee's Premium Greens for County Buildings and Grounds.
The county said other departments were forwarded their parts, so more records may follow.
The forms were transcribed by eye. Applicator names and certification numbers are printed on the forms and are not stored here.

| Page | Date | Location as written | Service checked | Product | Total applied |
|---|---|---|---|---|---|
| 1 | 2026-04-15 | 250 E Huron Ave | Applied Crabgrass Control and Fertilizer | Barricade (prodiamine), EPA 9198-163 | 62 lbs |
| 2 | 2026-05-26 | blank | Applied Weed Control and Fertilizer | Escalade 2 (2,4-D, dicamba, fluroxypyr), EPA 228-442 | 10 gal |
| 3 | 2026-05-12 | 250 E Huron Ave | Applied Weed Control and Fertilizer | 4 Speed XT (2,4-D, fluroxypyr, triclopyr, dicamba), EPA 228-590 | 6 gal |
| 4 | 2026-07-30 | 250 E Huron | Applied Grub Control | Mineiro 2F (imidacloprid), EPA 91234-137 | 6 gal |

- 4 rows, one per form. 3 are herbicide applications. Page 4 is a grub insecticide and is labeled as an insecticide application.
- Amounts and units are as handwritten in "Total applied". The forms do not say whether the gallons are product or diluted mix. No pounds are derived, and amounts are not summed.
- 3 rows are mapped at one approximate point (43.802056, -82.997918): pages 1, 3 and 4. Approximate point: 250 E Huron Ave is the Huron County Building in Bad Axe, Michigan, according to Huron County (https://www.co.huron.mi.us/departments). The form gives no town; the town is taken from the county release and the county address. Coordinates are the U.S. Census Bureau address-range geocode for 250 E Huron Ave, Bad Axe, MI 48413, not the exact treated area.
- Page 2 is unmapped because its location is blank. The county's other forms are not used to infer where that application happened.
- Page 2 is dated after page 3. The dates are kept as written.
- A read-only check of the database on 2026-12-30 found no earlier Huron County records.

## Files

| File | What |
|---|---|
| `huron-county-mi-2026-applications.csv` | 4 application rows |
| `normalize_mi_huron_county.py` | writes the CSV, the pending SQL and `normalize_summary.json` from the transcription in the script |
| `mi_huron_county_pending_insert.sql` | pending insert into `staging.sources` and `staging.state_records`, guarded against running twice, with a count check. Not run |

The ingest log entry for this source is dated 2026-12-30. Its staging source id is filled in after the load.
