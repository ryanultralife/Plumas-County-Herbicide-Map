# Records sweep, 2026-12-24 afternoon

Prepared, not sent and not posted. Nothing in this folder has been sent or submitted.

## New requests: California cities wave 5

16 new California Public Records Act requests to incorporated California cities not previously in `data/records_requests.json`, taken from the largest by 2020 census population downward, continuing past the cities prepared or deferred by earlier runs. 3 use email and are saved as unsent Gmail drafts in the spraymapca mailbox with the Records Requests label; 13 use the city's own records portal and have portal-ready text with field values.

Each request is one consolidated CPRA request for the whole city: public works and streets, parks and recreation, water and utilities, and any golf courses operated by the city. It uses `records-requests/templates/city-county-public-property-pca.md`. Items 1-4 cover January 1, 2020 to the present; item 5 (written pest control adviser recommendations) covers the past year, December 24, 2025 to the present.

Duplicate check: none of these cities appears in `data/records_requests.json` or in the records-requests letter and outbox files, apart from "not prepared" notes in earlier batch READMEs. The spraymapca Drafts list and Sent folder were searched for the candidate city names and for the email and portal domains; no earlier request to any of these cities was found. Every email domain has MX records (checked 2026-12-24 via DNS-over-HTTPS).

The portal texts say the portal's own form requirements were not inspected in this run. If submitting requires creating an account, agreeing to terms, a signature, ID, payment or a prove-you're-human check, stop and note it.

| File | Municipality | County | Channel | Status | Tracker row |
|---|---|---|---|---|---|
| 01-city-of-santa-maria-pca-portal.txt | City of Santa Maria | Santa Barbara | GovQA portal https://santamariaca.mycusthelp.com/WEBAPP/_rs/SupportHome.aspx | Portal text, not submitted | city-of-santa-maria-pca |
| 02-city-of-tracy-pca-portal.txt | City of Tracy | San Joaquin | NextRequest portal https://cityoftracy.nextrequest.com/ | Portal text, not submitted | city-of-tracy-pca |
| 03-city-of-hemet-pca-portal.txt | City of Hemet | Riverside | GovQA portal https://hemetca.govqa.us/WEBAPP/_rs/supporthome.aspx | Portal text, not submitted | city-of-hemet-pca |
| 04-city-of-lakewood-pca.txt | City of Lakewood | Los Angeles | Email, City Clerk's Office (CityClerk@lakewoodca.gov) | Unsent Gmail draft r7398081259134689330 | city-of-lakewood-pca |
| 05-city-of-mountain-view-pca-portal.txt | City of Mountain View | Santa Clara | NextRequest portal https://cityofmountainviewca.nextrequest.com/ | Portal text, not submitted | city-of-mountain-view-pca |
| 06-city-of-tustin-pca-portal.txt | City of Tustin | Orange | NextRequest portal https://tustinca.nextrequest.com/ | Portal text, not submitted | city-of-tustin-pca |
| 07-city-of-pleasanton-pca-portal.txt | City of Pleasanton | Alameda | GovQA portal https://pleasantonca.mycusthelp.com/WEBAPP/_rs/supporthome.aspx | Portal text, not submitted | city-of-pleasanton-pca |
| 08-city-of-dublin-pca-portal.txt | City of Dublin | Alameda | NextRequest portal https://cityofdublinca.nextrequest.com/ | Portal text, not submitted | city-of-dublin-pca |
| 09-city-of-baldwin-park-pca-portal.txt | City of Baldwin Park | Los Angeles | NextRequest portal https://cityofbaldwinparkca.nextrequest.com/ | Portal text, not submitted | city-of-baldwin-park-pca |
| 10-city-of-palo-alto-pca.txt | City of Palo Alto | Santa Clara | Email, City Clerk's Office (City.Clerk@PaloAlto.gov) | Unsent Gmail draft r-2338786745530410199 | city-of-palo-alto-pca |
| 11-city-of-san-clemente-pca-portal.txt | City of San Clemente | Orange | JustFOIA portal https://sanclementeca.justfoia.com/Forms/Launch/d705cbd6-1396-49b7-939e-8d86c5a87deb | Portal text, not submitted | city-of-san-clemente-pca |
| 12-city-of-brentwood-pca-portal.txt | City of Brentwood | Contra Costa | NextRequest portal https://cityofbrentwood-ca.nextrequest.com/ | Portal text, not submitted | city-of-brentwood-pca |
| 13-city-of-montebello-pca-portal.txt | City of Montebello | Los Angeles | NextRequest portal https://cityofmontebelloca.nextrequest.com/ | Portal text, not submitted | city-of-montebello-pca |
| 14-city-of-porterville-pca-portal.txt | City of Porterville | Tulare | NextRequest portal https://portervilleca.nextrequest.com/ | Portal text, not submitted | city-of-porterville-pca |
| 15-city-of-pico-rivera-pca.txt | City of Pico Rivera | Los Angeles | Email, City Clerk's Office (cityclerk@pico-rivera.org) | Unsent Gmail draft r7023599030012819325 | city-of-pico-rivera-pca |
| 16-city-of-encinitas-pca-portal.txt | City of Encinitas | San Diego | GovQA portal https://encinitasca.mycusthelp.com/WEBAPP/_rs/SupportHome.aspx | Portal text, not submitted | city-of-encinitas-pca |

### Not prepared this run

No tracker rows were added for these cities.

| Municipality | Reason |
|---|---|
| Santa Clarita | Retried. The City Clerk page (https://santaclarita.gov/city-clerk/) links "Request for Public Records" to the Resident Service Center (the City service request system). That page shows Sign in and Account Info options, so whether a request can be submitted without an account was not confirmed. No records email is published. |
| Sunnyvale | Retried. The City Clerk page (https://www.sunnyvale.ca.gov/your-government/city-clerk) offers online requests through the MySunnyvale request form or in person. The online request page loaded only in part, so its requirements (account or sign-in) were not confirmed. The City Clerk email is listed as a contact, not as a records submission route. |
| Antioch | Retried. The City's Public Records Act Requests page (https://www.antiochca.gov/1077/Public-Records-Act-Requests) points to NextRequest, but the NextRequest portal (https://antioch.nextrequest.com/) says it is used by the Police Department only and directs other departments to the City Clerk by mail or phone. No City Clerk records email was confirmed. |
| Costa Mesa | Retried. The City's online form (https://www.costamesaca.gov/government/departments-and-divisions/city-clerk/make-a-public-records-request/online-public-records-request) is a two-page form whose first page asks for name, mailing address, email and telephone; the second page was not visible, so its requirements were not confirmed. The City says requests may be made by email, but no records email address was found. |
| West Covina | The City Clerk page offers a printed form or the Public Records Act Requests online form (https://www.westcovina.gov/183/Public-Records-Act-Requests); the online form includes a reCAPTCHA check. The clerk office email is listed as a contact, not as a records submission route. |
| El Monte | The Available Documents page lists a Public Record Request Form (PDF); an email route for records requests was not confirmed. |
| Inglewood | The Requests for Public Records page says requests may be made in person or with a request form by mail or fax. The only clerk email listed is a named staff address. |
| Daly City | The Forms page links the Public Information Request Form on a SeamlessDocs (Neumo) form platform; the form's requirements were not confirmed. |
| Vacaville | The City's Public Records page could not be read in this run (the site refused automated access), so the "Submit a request" destination was not confirmed. |
| Mission Viejo | Records requests go through an online Public Records Request Form; its requirements were not confirmed, and no records email was found. |
| Hawthorne | The City Clerk page links an online fillable Public Records Request form; the form did not load for checking, and the clerk email is listed as a contact. |
| Alhambra | The City Clerk page says to complete a Public Information Request Form at the City Clerk's office; no email or online route was confirmed. |
| Bellflower | The Obtain Public Records page says to complete the Public Records Act Request Form (PDF) and submit it using the contact information on the form; an email route was not confirmed. |
| Rocklin | The Public Records Request page could not be read in this run (the site refused automated access); a search excerpt says requests may be made online, by email or in person, but the channel was not confirmed. |
| Lake Elsinore | The Public Records Request page links an online form (JustFOIA forms) whose page includes login, signature and captcha elements; requirements were not confirmed. |
| Eastvale | The Public Records Requests and Document Portal page returned "page not found"; the channel was not confirmed. |
| Yorba Linda | The Documents and Public Records page says emailed requests go to a named staff address; no office-level records email or portal was found. |
| Lynwood | Only a PDF request form was found; an email or online route was not confirmed. |
| Diamond Bar | The Public Records Request page links an online form that includes signature and captcha elements. |

Other cities further down the list by population (Monterey Park, Gardena, Cupertino, National City, West Sacramento, Paramount, Novato and smaller cities) were not prepared in this run because 16 requests were reached; several have city portals linked from their records pages and can be checked in a later run.

## Follow-ups and thank-yous

No follow-up or thank-you was drafted in this run. The December 24 second follow-ups were prepared in the morning run, and requests sent December 16-18 reach 10 days on December 26-28. The TWSA second follow-up is already an unsent draft. No new delivery was found in the tracker since the morning run. No bounce dated December 24 was found in the tracker.

Requester mailing address or phone, if a portal asks, is supplied separately: requester details given. Agencies are named at office level.
