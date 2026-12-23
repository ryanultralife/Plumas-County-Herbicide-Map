# California cities CPRA wave 3 (2026-12-23)

Prepared 2026-12-23. Nothing in this folder has been sent or submitted.

## Scope

Wave 3 prepares 24 new California Public Records Act (Gov. Code § 7920.000 et seq., § 7922.535) requests to incorporated California cities and towns not previously in `data/records_requests.json`, taken from the largest by population (Wikipedia, List of municipalities in California, 2020 census counts) downward. 11 use email and are saved as unsent Gmail drafts in the spraymapca mailbox with the Records Requests label; 13 use the city's own portal and have portal-ready text with field values.

Each request is one consolidated CPRA request for the whole city or town: public works and streets, parks and recreation, water and utilities, and any golf courses operated by the city or town. It uses `records-requests/templates/city-county-public-property-pca.md` and asks for application records or spray logs, monthly pesticide use reports to the county agricultural commissioner, the IPM policy, contracts, and written pest control adviser (PCA) recommendations (DPR CAC letter 26-16).

Duplicate check: none of these cities or towns appears in `data/records_requests.json`. Drafts were checked with the drafts list. Every email domain has MX records (checked 2026-12-23 via DNS-over-HTTPS).

## Batch

| File | Municipality | County | Channel | Status | Tracker row |
|---|---|---|---|---|---|
| 01-city-of-victorville-pca.txt | City of Victorville | San Bernardino | Email to City Clerk (Public Records) | Unsent Gmail draft | city-of-victorville-pca |
| 02-city-of-clovis-pca.txt | City of Clovis | Fresno | Email to City Clerk | Unsent Gmail draft | city-of-clovis-pca |
| 03-city-of-burbank-pca.txt | City of Burbank | Los Angeles | Email to City Clerk's Office | Unsent Gmail draft | city-of-burbank-pca |
| 04-city-of-el-cajon-pca.txt | City of El Cajon | San Diego | Email to City Clerk's Office | Unsent Gmail draft | city-of-el-cajon-pca |
| 05-city-of-redlands-pca.txt | City of Redlands | San Bernardino | Email to City Clerk | Unsent Gmail draft | city-of-redlands-pca |
| 06-city-of-san-ramon-pca.txt | City of San Ramon | Contra Costa | Email to City Clerk | Unsent Gmail draft | city-of-san-ramon-pca |
| 07-city-of-pittsburg-pca.txt | City of Pittsburg | Contra Costa | Email to City Clerk's Office | Unsent Gmail draft | city-of-pittsburg-pca |
| 08-town-of-los-gatos-pca.txt | Town of Los Gatos | Santa Clara | Email to Town Clerk | Unsent Gmail draft | town-of-los-gatos-pca |
| 09-city-of-ceres-pca.txt | City of Ceres | Stanislaus | Email to Records | Unsent Gmail draft | city-of-ceres-pca |
| 10-city-of-whittier-pca.txt | City of Whittier | Los Angeles | Email to City Clerk Department | Unsent Gmail draft | city-of-whittier-pca |
| 11-city-of-san-bruno-pca.txt | City of San Bruno | San Mateo | Email to City Clerk's Office | Unsent Gmail draft | city-of-san-bruno-pca |
| 12-city-of-palmdale-pca-portal.txt | City of Palmdale | Los Angeles | JustFOIA portal https://palmdaleca.justfoia.com/publicportal/home/newrequest | Portal text, not submitted | city-of-palmdale-pca |
| 13-city-of-hayward-pca-portal.txt | City of Hayward | Alameda | GovQA portal https://city-haywardca.govqa.us/WEBAPP/_rs/SupportHome.aspx | Portal text, not submitted | city-of-hayward-pca |
| 14-city-of-fullerton-pca-portal.txt | City of Fullerton | Orange | GovQA Public Records Center https://fullerton.govqa.us/WEBAPP/_rs/SupportHome.aspx | Portal text, not submitted | city-of-fullerton-pca |
| 15-city-of-simi-valley-pca-portal.txt | City of Simi Valley | Ventura | JustFOIA portal https://simivalley.justfoia.com/publicportal/home/newrequest | Portal text, not submitted | city-of-simi-valley-pca |
| 16-city-of-richmond-pca-portal.txt | City of Richmond | Contra Costa | NextRequest portal https://cityofrichmondca.nextrequest.com/requests/new | Portal text, not submitted | city-of-richmond-pca |
| 17-city-of-downey-pca-portal.txt | City of Downey | Los Angeles | JustFOIA portal https://downeyca.justfoia.com/publicportal/home/newrequest | Portal text, not submitted | city-of-downey-pca |
| 18-city-of-garden-grove-pca-portal.txt | City of Garden Grove | Orange | NextRequest portal https://ggcity.org/records_request/requests/new | Portal text, not submitted | city-of-garden-grove-pca |
| 19-city-of-santa-clara-pca-portal.txt | City of Santa Clara | Santa Clara | NextRequest portal https://santaclara.nextrequest.com/requests/new | Portal text, not submitted | city-of-santa-clara-pca |
| 20-city-of-folsom-pca-portal.txt | City of Folsom | Sacramento | NextRequest portal https://cityoffolsomca.nextrequest.com/requests/new | Portal text, not submitted | city-of-folsom-pca |
| 21-city-of-alameda-pca-portal.txt | City of Alameda | Alameda | NextRequest portal https://cityofalamedaca.nextrequest.com/requests/new | Portal text, not submitted | city-of-alameda-pca |
| 22-city-of-livermore-pca-portal.txt | City of Livermore | Alameda | GovQA Public Records Center https://livermoreca.govqa.us/WEBAPP/_rs/SupportHome.aspx | Portal text, not submitted | city-of-livermore-pca |
| 23-city-of-san-leandro-pca-portal.txt | City of San Leandro | Alameda | GovQA Public Records Center https://sanleandroca.govqa.us/WEBAPP/_rs/SupportHome.aspx | Portal text, not submitted | city-of-san-leandro-pca |
| 24-city-of-milpitas-pca-portal.txt | City of Milpitas | Santa Clara | NextRequest portal https://city-of-milpitas-ca.nextrequest.com/requests/new | Portal text, not submitted | city-of-milpitas-pca |

## Skipped (noted in the tracker, no request text prepared)

| Municipality | Reason | Tracker row |
|---|---|---|
| City of Orange | The NextRequest form has Terms and Conditions and says submission serves as an online signature acknowledging them. | city-of-orange-pca |
| City of Murrieta | The City's how-to guide says a first-time requester must create an account before submitting. | city-of-murrieta-pca |
| City of Pacifica | The City says a first portal request prompts the requester to set up an account. | city-of-pacifica-pca |

Larger cities whose official portal address could not be confirmed from the pages checked in this run (Santa Clarita, Glendale, Lancaster, Sunnyvale, Pomona, Antioch, Carlsbad) were left for a later run; nothing was prepared for them.

Requester mailing address or phone, if a portal asks, is supplied separately: requester details given. Agencies are named at office level.
