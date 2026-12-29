# Brown County, MN spray records (2026-12-29)

Tracker id: mn-brown-county-weed-program-herbicide.

Brown County released three scanned PDFs:

| File | Pages | Contents |
|---|---:|---|
| Brown Co Application Records_2025.pdf | 15 | L & M Road Services Inc. herbicide application records for county drainage ditches, 2025-06-16 to 2025-06-27 |
| Mound Creek Park_App Record.pdf | 1 | L & M Road Services Inc. record for Mound Creek County Park, 2025-09-15 |
| 6.9.26 Mound Creek Spray Records.pdf | 1 | Handwritten note for two spray days at Mound Creek Park, 2026-06-08 and 2026-06-09 |

## Staged records

Staging source 179, `mn_brown_county_spray_records_2025_2026`, holds 18 unmapped rows: one per ditch form and one per park spray day. Locations are ditch numbers or the park name, so no coordinates are assigned. The Minnesota page is unchanged.

Acres in totals: 365.1 across 17 rows.

## Transcription

Values were read from the page images. Illegible or overwritten values are blank and nothing is estimated. Rows are marked transcribed, with medium confidence.

- Every ditch form checks Vastlan (62719-687) and Freelex (62719-634), each at the printed rate of 32 oz./acre, spot sprayed with a hand wand or boomless nozzles.
- Form acres are the sum of the ditch acres written on that form. The 40 ditch entries are in `brown-mn-ditches.csv`.
- Weather readings are in `brown-mn-weather.csv`, with times as written.
- On 2025-06-18 (page 5) the CD 4 acres are overwritten, so that form's acres are left empty.

## Amounts

Only four ditch forms give an amount. Page 1 gives 432 oz of each product, which matches 32 oz/acre on 13.5 acres. Page 2 gives 4.25 gal of each on 13.5 acres, more than the printed rate would use. Pages 4 and 5 give 7.5 and 6.25 with no unit. Pages 2, 4 and 5 are kept as written and out of totals. No amount is calculated from the rate.

The 2025 park record gives 2 gal Tahoe 3a, 2 gal Freelex and 1 gal surfactant on 8 acres. The 2026 note gives only rates: Grazon NXT 32 oz/A and Fulltec Adjuvant 2 oz/A.

## Overlap

No staged Minnesota source covers Brown County. The Minnesota sources are federal and state programs.

## Questions for the source

1. How much Vastlan and Freelex was applied on the 11 ditch forms with no amount, and what unit applies to the 7.5 and 6.25 on 2025-06-17 and 2025-06-18?
2. On 2025-06-16, is 4.25 gal of each product correct for 13.5 acres of JD 30 R&B?
3. On 2025-06-18, how many acres of CD 4 were treated, and what does the "12 acres" written beside each product mean?
4. Who applied the June 2026 Grazon NXT treatment at Mound Creek Park, and how much product was used?

## Privacy

Applicator names, license numbers, signatures and the contractor's phone and street address are not transcribed.

## Build

`python3 build_brown_mn.py`
