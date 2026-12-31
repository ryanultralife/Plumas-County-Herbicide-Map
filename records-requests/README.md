# Records requests — getting real operator names

California's public Pesticide Use Reports identify the operator only by a coded
**Operator Identification Number / permit number** (leading 2 digits = county code).
CDPR does **not** collect or publish operator names — by their own statement, names
are held only by the **County Agricultural Commissioner**. So real names can only be
obtained per county, via a Public Records Act (CPRA) request. (See
`memory/applicator-ids` for the full decode + research.)

## Workflow
1. **Generate letters:** `python build/gen_records_requests.py` → `letters/*.md`
   (one per priority county, ordered by spray volume; Plumas included as home county).
   Existing letters and this README are preserved, including letters already sent.
2. **Send** each letter. The recipient (verified county Ag Commissioner email or
   records portal) and the sender (spraymapca@gmail.com) are already filled in.
   Counties with no published AgComm email (e.g. Santa Barbara) use a public-records
   portal — submit there and route the request to the Agricultural Commissioner.
   Madera's address should be re-confirmed (its county site blocks automated checks).
3. **When a county replies** with a permit-ID → name file, normalize it to a CSV with
   at least `operator_id,name` (optionally `entity_type,county`) and ingest:
   `DBURL=... python build/ingest_operator_names.py path/to/county.csv --county "Fresno" --source "cac-fresno-2026"`
4. Names then appear automatically everywhere the site shows applicators (the
   frontend loads `public.operator_names` and `applicatorInfo()` prefers a real name).

## Priority counties (by mapped applications, 2020–2026)
Monterey, Fresno, Tulare, Kern, San Joaquin, Santa Barbara, Stanislaus, Merced,
Ventura, Riverside, Madera, Imperial — plus Plumas (home county).

## Notes
- The operator ID decodes as: [reporting county 2][permit year 2][home county 2][permit 5] + optional permit-type letter (R = restricted-materials).
- We only ask for the operator-ID → name correspondence, not confidential site detail.

## Fee pins (`data/fee_requests.json`)
Agencies that answered one of our requests by asking for a fee get a square `$` pin at their home town on the
California map, their state page and `/states/`, with a short note on why their records aren't on the map.
- **Add one** when the agency's own reply (email or the portal we filed in) states a fee, a rate, or that the cost will be over $25 for our request. Not from a website, a fee schedule or a law alone, and not while an estimate is still being worked out.
- **Remove it** when the records arrive, or the agency waives or drops the fee. If only part of the records carry a fee, say which part.
- **Partial release:** if other records from the same request were loaded but the fee still holds back the part named in `records`, keep the pin, set `"partial_release": true` on it and say in `followup` what was released.
- `request_id` is the tracker id in `data/records_requests.json`; keep the tracker status in step. `requested` is the tracker's `sent` date and `quoted` is the date of the reply.
- `note` is one neutral sentence ending "so they aren't on the map." No staff names, no quotes from mail, no motive.
- `lat`/`lon` is the agency's home town (GeoNames), never a spray site.
- Check with `node --test js/fee-pins.test.mjs`.

## Quoted fees list (data/records_fees.json)

`data/records_fees.json` is the list shown beside the records requests on every state page, including California.
It does not need coordinates or add map pins. Record only the agency, the amount and the date of the agency's quote,
with a committed source or the date of the agency email. Leave out entries whose amount or date is unknown.
Use neutral wording and no staff names or contact details. Update or remove an entry when those records arrive or
the fee is paid or withdrawn. Check with `node --test js/records-fees.test.mjs`.

## Request wording and referrals

Before preparing records requests, see `records-requests/guidance/request-wording.md` for wording to add where it fits, keeping each request broad, and `records-requests/guidance/who-holds-what.csv` for what agencies said they hold or whom they referred us to.

## Water-testing results in records requests (2026-12-29)

Since December 29, 2026, records requests also ask, as one added item, for existing pesticide and herbicide water-testing results the agency holds: surface water, stormwater, groundwater, drinking water and sediment samples, and monitoring tied to aquatic or forestry applications, with the sample date, site location or coordinates, analyte, result, units, detection limit and medium, as a spreadsheet or database export. The county letters in records-requests/letters and the templates in records-requests/templates and Records_Request_Templates.md include this item. Where results are already public, for example in the Water Quality Portal, CEDEN or state drinking-water data, download them instead of requesting them. See addition 9 in records-requests/guidance/request-wording.md. Water-test results are mapped on the water-test layer and are not counted in spray totals.
