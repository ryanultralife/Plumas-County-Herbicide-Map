#!/usr/bin/env python3
"""
Generate California Public Records Act (CPRA) request letters to county
Agricultural Commissioners asking for the permit/operator-ID -> permittee NAME
crosswalk. This is the only public source of operator names: CDPR does not collect
or publish them (see memory/applicator-ids). Responses get ingested into the
public.operator_names table via build/ingest_operator_names.py, after which real
names appear automatically in the map popups + Data & Trends + Source Data.

Since 2026-12-29 the county letters also ask, as one added item, for existing
pesticide and herbicide water-testing results the office holds (see
records-requests/guidance/request-wording.md, addition 9).

Usage:  python build/gen_records_requests.py
Writes: records-requests/letters/<rank>-<county>.md  (one per priority county)

        Existing county letters are preserved and never overwritten, so regeneration
        does not change letters that were already sent or other existing letters.

        python build/gen_records_requests.py --pca-template
Writes: records-requests/templates/city-county-public-property-pca.md
        A separate template for CPRA requests to cities and counties about
        pesticide use on the agency's own property. It adds written pest control
        adviser (PCA) recommendations (DPR CAC letter 26-16, 09/15/2026) to the
        application logs and IPM policy, and asks for existing pesticide and
        herbicide water-testing results the agency holds. Running it never rewrites the county
        letters above.
"""
import os
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT  = os.path.join(ROOT, "records-requests", "letters")
DATE = "June 26, 2026"
SENDER = "spraymapca@gmail.com"
# Verified county Agricultural Commissioner contacts (researched + verified 2026-06-26,
# mostly against the CDFA statewide commissioner directory). county -> {email, method, source}
CONTACTS = {
 "Monterey":      {"email":"agcomm@co.monterey.ca.us",   "method":"Email, or county NextRequest portal https://countyofmontereyca.nextrequest.com/", "source":"CDFA commissioner directory + countyofmonterey.gov"},
 "Fresno":        {"email":"fresnoag@fresnocountyca.gov", "method":"Email, or NextRequest portal https://fresnocountyca.nextrequest.com/",            "source":"CDFA directory + fresnocountyca.gov"},
 "Tulare":        {"email":"aginfo@tularecounty.ca.gov",  "method":"Email, or NextRequest portal https://countyoftulareca.nextrequest.com/",          "source":"CDFA directory"},
 "Kern":          {"email":"agcomm@kerncounty.com",       "method":"Email, or NextRequest portal https://kerncountyca.nextrequest.com/",              "source":"kernred.co.kern.ca.us + CDFA directory"},
 "San Joaquin":   {"email":"stocktonag2@sjgov.org",       "method":"Email (no online portal)",                                                        "source":"sjgov.org AgComm contact page"},
 "Santa Barbara": {"email":None,                          "method":"No AgComm email published — submit via county Public Records Center portal https://santabarbaracountyca.govqa.us/ and route to the Agricultural Commissioner", "source":"countyofsb.org records page"},
 "Stanislaus":    {"email":"agcom50@stancounty.com",      "method":"Email or mail (office records form on stanag.org; no third-party portal)",        "source":"stanag.org public-information-records page"},
 "Merced":        {"email":"agdeptemail@co.merced.ca.us", "method":"Email (no online portal)",                                                        "source":"CDFA directory + countyofmerced.com"},
 "Ventura":       {"email":"webmaster@venturacounty.gov", "method":"Primary: NextRequest portal https://ventura.nextrequest.com/ directed to the Agricultural Commissioner; general email as fallback", "source":"venturacounty.gov Clerk of the Board records page"},
 "Riverside":     {"email":"agdept@rivco.org",            "method":"Email, or county NextRequest portal https://riversidecountyca.nextrequest.com/",   "source":"CDFA directory + rivcoawm.org"},
 "Madera":        {"email":"MaderaPUE@maderacounty.com",  "method":"Email the Pesticide Use Enforcement division (no portal). Please re-confirm — county site blocks automated checks", "source":"maderacounty.com PUE pages + CalAgPermits"},
 "Imperial":      {"email":"pue@co.imperial.ca.us",       "method":"Email the Pesticide Use Enforcement division (general office: agcom@co.imperial.ca.us)", "source":"agcom.imperialcounty.org PUE page"},
 "Plumas":        {"email":"[Agricultural Commissioner]", "method":"Email the Agricultural Commissioner directly (no online portal)", "source":"plumascounty.us Pesticide Use Records page"},
}

# CDPR county codes (leading 2 digits of every operator/permit ID)
CC = {"Monterey":"27","Fresno":"10","Tulare":"54","Kern":"15","San Joaquin":"39",
      "Santa Barbara":"42","Stanislaus":"50","Merced":"24","Ventura":"56",
      "Riverside":"33","Madera":"20","Imperial":"13","Plumas":"32"}
# priority order (by mapped applications 2020-2026); Plumas added as the home county
PRIORITY = [("Monterey",1774025),("Fresno",984830),("Tulare",858909),("Kern",595559),
            ("San Joaquin",525789),("Santa Barbara",493682),("Stanislaus",410267),
            ("Merced",329492),("Ventura",323902),("Riverside",283601),("Madera",281595),
            ("Imperial",265655),("Plumas",None)]

LETTER = """# Public Records Act request — {county} County Agricultural Commissioner

**To:** {county} County Agricultural Commissioner / Sealer of Weights & Measures
**Send to:** {recipient}

**From:** SprayMap California — public pesticide-transparency project <{sender}>
**Date:** {date}
**Re:** California Public Records Act request — pesticide permit holder names

Dear Commissioner,

Under the California Public Records Act (Gov. Code § 7920.000 *et seq.*), I request
copies of the following public records held by your office:

1. The current roster of **Operator Identification Numbers / Restricted Materials
   Permit numbers** issued by {county} County (county code **{code}**), together with
   the **permittee / operator name** (business or individual) and mailing city/ZIP
   for each, for permits active at any time during **2020–2026**.

2. If maintained as such, your **"Permits, Sites, and Commodities"** export (or the
   equivalent CalAgPermits report) covering the same period.

3. Existing **pesticide and herbicide water-testing results** your office holds,
   including surface water, stormwater, groundwater, drinking water and sediment
   samples and monitoring tied to aquatic applications, with the sample date, site
   location or coordinates, analyte, result, units, detection limit and medium for
   each result, as a spreadsheet or database export.

The purpose of item 1 is to attach real operator names to California Pesticide Use Report
records, which CDPR publishes only as coded permit numbers. For item 1 we are not requesting
any confidential application-site detail beyond what is already public in the PUR —
only the operator-ID → name correspondence. If some of the results in item 3 are already public online, for example in the Water Quality Portal or CEDEN, a link to them is sufficient for those results.

**Preferred format:** a machine-readable file (CSV or Excel). For item 1, a column of operator/
permit IDs and a column of names is sufficient.

**Fee waiver / costs:** This request serves the public interest in government
transparency; please waive duplication fees if possible. If costs will exceed $25,
please contact me first with an estimate.

Please let me know within the 10-business-day statutory period (Gov. Code § 7922.535) whether
the records exist and when they will be produced. If any portion is withheld, please
cite the specific exemption.

Thank you,

SprayMap California
*Reply to: {sender}*

---
*Generated by build/gen_records_requests.py. {county} = {n} mapped applications, 2020–2026.*
"""

README = """# Records requests — getting real operator names

California's public Pesticide Use Reports identify the operator only by a coded
**Operator Identification Number / permit number** (leading 2 digits = county code).
CDPR does **not** collect or publish operator names — by their own statement, names
are held only by the **County Agricultural Commissioner**. So real names can only be
obtained per county, via a Public Records Act (CPRA) request. (See
`memory/applicator-ids` for the full decode + research.)

## Workflow
1. **Generate letters:** `python build/gen_records_requests.py` → `letters/*.md`
   (one per priority county, ordered by spray volume; Plumas included as home county).
   Existing letters are preserved, including letters already sent.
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
"""

# ---------------------------------------------------------------------------
# City/county requests about pesticide use on the agency's own property,
# including written pest control adviser (PCA) recommendations.
# Source: DPR County Agricultural Commissioner letter 26-16 (09/15/2026),
# https://www.cdpr.ca.gov/cac-letter/public-agency-agricultural-use-pest-control-decisions-and-pest-control-adviser-recommendations/
# ---------------------------------------------------------------------------
TEMPLATE_DIR = os.path.join(ROOT, "records-requests", "templates")

PCA_LETTER = """# CPRA request template: pesticide use on a city or county's own property (with PCA recommendations)

Use this template for a new California Public Records Act request to a city or
county department about pesticide use on property the agency owns or maintains
(parks, greenbelts, canals, rights-of-way and similar sites). Fill in the
bracketed fields. Where an earlier request already covers an item, leave that
item out rather than ask twice, and renumber the rest.

When an agency has already received a request for its application records, send
a follow-up in that request's thread that asks only for item {pca_no} (and for
item 3 if the earlier request did not ask for the IPM policy).

Background for item {pca_no}: DPR County Agricultural Commissioner letter 26-16
(September 15, 2026) explains that a public agency employee's instructions or
advice for agricultural-use pest control on public property is a
"recommendation" as defined in Food and Agricultural Code (FAC) section 11411.
FAC section 12003 and 3 CCR section 6556 require recommendations to be written
and set their minimum contents. Under FAC section 12004, the adviser must keep a
copy of the written recommendation for one year, so ask soon. If a pest control
business is given the decision-making, the business's decision maker must be a
licensed adviser and put the advice in writing. Where the pesticide needs an
agricultural-use restricted material permit, 3 CCR section 6632 requires the
business to have a copy of the written recommendation, or a work order with the
elements required of a recommendation. The letter is about agricultural-use
pest control decisions; ask for the records without asserting that every
application needed a recommendation.

--- template body ---

Dear {agency} records staff,

We run spraymapca.org, a public, noncommercial map of California's reported pesticide use and of the water testing done near it. We are building out {area} so residents can see the pesticide use and the water monitoring in their area in one place.

Under the California Public Records Act (Gov. Code section 7920.000 et seq.), please provide the following records held by {agency} concerning pesticide application by {agency_short} crews or contractors on property owned or maintained by {agency_short}, including parks, greenbelts, medians, canals, drainage channels and road rights-of-way, for {period}:
   1. Pesticide application records or spray logs: date, location (park, street, canal, right-of-way or other site, with limits or address where recorded), product name and EPA registration number, amount applied, area or length treated, target pest, application method, and the applicator ({agency_short} crew or contractor);
   2. The monthly pesticide use reports submitted to the county agricultural commissioner for these applications, for the same period;
   3. The agency's integrated pest management (IPM) policy, plan or program description covering pesticide use on its property, and any annual IPM or pesticide use reports prepared under it;
   4. Contracts, task orders or work orders for pesticide application on agency property;
   5. Existing pesticide and herbicide water-testing results held by {agency_short}, including surface water, stormwater, groundwater, drinking water and sediment samples and monitoring tied to aquatic applications, with the sample date, site location or coordinates, analyte, result, units, detection limit and medium for each result, as a spreadsheet or database export;
   {pca_no}. Written pest control adviser (PCA) recommendations for pesticide use on property owned or maintained by {agency_short}, including recommendations prepared by agency staff and recommendations prepared by a contractor or pest control business, and contractor or agency work orders that contain the elements of a written recommendation, together with the name and license number of the licensed adviser shown on each record. DPR County Agricultural Commissioner letter 26-16 (September 15, 2026) explains that public-agency agricultural-use pest control decisions are PCA recommendations, which must be written (Food and Agricultural Code section 12003; 3 CCR section 6556), and that the adviser keeps a copy for one year (Food and Agricultural Code section 12004). Please provide these records for the period the agency is required to retain them and, in any case, for the past year to the present (from {past_year_start} to the present).
If no pesticide was applied, or no such records exist, for a given area or period, a short statement saying so fully answers that part. CSV or Excel files, or scans or PDFs of recommendations and logs, are preferred.

This request serves the public interest in transparency and is not for commercial use. Please advise of any direct-cost fees before they exceed $25. Under Gov. Code section 7922.535, please let us know within 10 business days whether disclosable records exist and when they will be produced.

Thank you,
SprayMap California
spraymapca@gmail.com · spraymapca.org

--- end template body ---

*Generated by build/gen_records_requests.py --pca-template. The signature above is
for portal text; Gmail adds the signature itself, so leave it out of Gmail drafts.*
"""


def write_pca_template(past_year_start="[date one year ago]"):
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    fn = os.path.join(TEMPLATE_DIR, "city-county-public-property-pca.md")
    body = PCA_LETTER.replace("{pca_no}", "6").replace("{past_year_start}", past_year_start)
    open(fn, "w", encoding="utf-8").write(body)
    print(f"Wrote {fn}")

def main():
    if "--pca-template" in sys.argv[1:]:
        start = sys.argv[sys.argv.index("--pca-start") + 1] if "--pca-start" in sys.argv else "[date one year ago]"
        write_pca_template(start)
        return
    os.makedirs(OUT, exist_ok=True)
    written = 0
    skipped = 0
    for i, (county, n) in enumerate(PRIORITY, 1):
        fn = os.path.join(OUT, f"{i:02d}-{county.lower().replace(' ','-')}.md")
        if os.path.exists(fn):
            skipped += 1
            continue
        c = CONTACTS.get(county, {})
        rec = c.get("email") or "(no public email found — confirm via the county Ag Commissioner site)"
        if c.get("method"): rec += f"  ·  records method: {c['method']}"
        if c.get("source"): rec += f"  ·  source: {c['source']}"
        body = LETTER.format(county=county, code=CC[county], date=DATE, sender=SENDER,
                             recipient=rec, n=(f"{n:,}" if n else "the project's home county"))
        with open(fn, "x", encoding="utf-8") as f:
            f.write(body)
        written += 1
    readme = os.path.join(ROOT, "records-requests", "README.md")
    if not os.path.exists(readme):
        with open(readme, "x", encoding="utf-8") as f:
            f.write(README)
    print(f"Wrote {written} letters to {OUT}; preserved {skipped} existing letters")

if __name__ == "__main__":
    main()
