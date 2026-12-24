# Pennsylvania Department of Agriculture, Right-to-Know request #261261: pesticide business license lists

- Source: Pennsylvania Department of Agriculture (PDA), Agency Open Records Officer. Response letter dated December 23, 2026, to Right-to-Know Law (RTKL) request #261261. The request was sent 2026-12-18, and PDA received it 2026-12-18.
- Released files: the response letter (PDF, 5 pages) and one spreadsheet, "Pesticide Businesses" (xlsx, two tabs: `Aquatic` and `Right of Way`).
- Raw files are held outside git and are not committed. The spreadsheet has street addresses and phone numbers, and the workbook metadata names a PDA staff member.
- Status: **documentation only. Nothing staged and nothing loaded** to `public.applications`, `staging.*` or any other table. The tracker entry `pa-pda-pesticide-records` moves from `acknowledged` to `delivered`.

## This is a licensing roster, not application records

The spreadsheet lists **pesticide businesses that hold an active PDA business license** in the Aquatic or Right-of-Way category. A row means the business is licensed to do that kind of work. It does **not** mean the business applied any pesticide, and it gives no date, site, county of application, product, amount or acreage. Do not count these rows as applications, treatments or spray sites, and do not map them.

## What the response letter says

PDA first asked for clarification on December 23, 2026. For item 2, it asked whether "permits and approvals" meant pesticide business licenses or applicator certifications. For item 3, it said it would have to search each business's inspection files one by one, which would delay the response. The requester replied that item 2 meant records of actual applications (notifications, permits or annual reports), not individual license or certification files, though a readily available electronic list of right-of-way or aquatic permittees was welcome. The requester narrowed item 3 to any readily available electronic summary log or database extract, and offered to withdraw item 3 if none exists.

| Item | Requested | PDA response |
|---|---|---|
| 1 | Statewide pesticide use, sales or reporting records (annual reports, surveys, database extracts of applications by commercial applicators, government agencies and right-of-way or non-agricultural users) | **Not held.** PDA found no records, so they are not in its possession, custody or control. PDA notes that pesticide applicators and distributors are not required to report their use or sales data. It says PennDOT may have these records and that a request must go directly to the agency that holds them. |
| 2 | Records of applications to rights-of-way, roadsides, utility corridors, railroads, aquatic sites and other non-agricultural or public agency sites, including permits, approvals, notifications or annual reports | **Granted in part.** PDA provided the Pesticide Business List of businesses with an Aquatic license and businesses with a Right-of-Way license (separate tabs). For everything else, PDA says it does not require applicators to report use data, so it would not have the other information, and PennDOT may hold it. |
| 3 | Inspection, compliance and enforcement records for right-of-way, vegetation management, turf, landscape or public agency applications | **Not held.** After the clarification, PDA found no records. It says it has no summary log or database extract of enforcement actions, specifically for right-of-way, vegetation management or public agency pesticide inspections or enforcement actions. |
| 4 | GIS layers, maps or database extracts of reported applications, treatment sites or permitted right-of-way applications | **Not held.** PDA found no records and says PennDOT may have them. |
| 5 | Policies, guidance or program descriptions for IPM or vegetation management on public lands and rights-of-way | **Not held.** PDA found no records and says it has no agency policies on IPM or vegetation management on public lands and rights-of-way. It notes that PennDOT manages the highway rights-of-way and may have these records. |

For items 1 to 5, PDA cites the Office of Open Records final decision in *Jenkins v. Pennsylvania Department of State*, OOR Docket No. AP 2009-065: "It is not a denial of access when an agency does not possess records and [there is no] legal obligation to obtain them (see, e.g. section 67.506(d)(1))." PDA cites no exemption and does not formally deny any item. The letter gives appeal instructions: an appeal to the Office of Open Records within 15 business days of the mailing date.

## The spreadsheet

Two tabs, one row per business license per category. Columns on both tabs (14):

| Column | Content | Kept in sanitized CSV? |
|---|---|---|
| BusinessName | Business name as licensed | Yes, sanitized (see below) |
| Address1, Address2 | Street address | No |
| City | Business city | Yes |
| StateCode | Business state | Yes (needed to read county and city correctly for out-of-state businesses) |
| ZipCode | ZIP code, stored as an Excel formula string | No |
| CountyName | County of the business address | Yes |
| Phone | Business phone, stored as an Excel formula string | No |
| LicenseNo | PDA business license number (BU...) | Yes |
| Program | Always "Pesticide Business" | No (constant) |
| Status | Always "Active" | No (constant) |
| IssueDate | Current license issue date (2025-10-02 to 2026-12-23) | No |
| ExpireDate | 2026-12-31 or 2027-12-31 | No |
| OriginalEffectiveDate | First effective date (3 Right of Way rows show 1900-01-01, apparently a placeholder) | No |

There is no email column, no contact-person column and no applicator-name column.

### Row counts

| Tab (license category) | Rows | Distinct license numbers | PA business address | Out-of-state business address | Expire 2026-12-31 | Expire 2027-12-31 |
|---|---|---|---|---|---|---|
| Aquatic | 318 | 318 | 260 | 58 | 66 | 252 |
| Right of Way | 1,083 | 1,083 | 989 | 94 | 195 | 888 |
| Total rows | 1,401 | | 1,249 | 152 | 261 | 1,140 |

- **Distinct business licenses across both tabs: 1,231.** 170 license numbers appear on both tabs, 148 only on Aquatic and 913 only on Right of Way.
- Distinct business names across both tabs: 1,157 (308 on Aquatic, 1,011 on Right of Way). Some businesses appear more than once under slightly different names or with several licenses, for example branch offices of the same company and state agency district offices.
- Business states: 29 states. The largest are PA 1,249 rows, OH 32, MD 22, NY 19, NJ 16, DE 10 and WV 8.
- License categories present: **Aquatic** and **Right of Way** only. PDA sent no other business categories and no applicator certifications.

### County counts

`CountyName` is the county of the **business address**, not where any work was done. 50 rows have no county (19 Aquatic, 31 Right of Way), and 41 of those are out-of-state addresses. Counts below cover rows with a PA business address.

Distinct licenses with a PA address, counted once even if licensed in both categories: 1,109, across 64 PA counties (9 with no county). Largest: Allegheny 98, Lancaster 88, Montgomery 76, York 66, Chester 61, Bucks 50, Berks 47, Dauphin 42, Westmoreland 38, Lehigh 36, Centre 35, Cumberland 27, Luzerne 26, Lebanon 26, Erie 25, Butler 21.

Aquatic, PA address rows (260; 48 counties plus 1 blank): Allegheny 21; Lancaster 20; Montgomery 19; Chester 17; Westmoreland 17; Bucks 16; York 12; Dauphin 10; Luzerne 10; Lehigh 9; Centre 8; Monroe 8; Adams 7; Berks 7; Delaware 7; Butler 5; Lackawanna 5; Cambria 4; Erie 4; Washington 4; Bedford 3; Blair 3; Clearfield 3; Cumberland 3; Fayette 3; Lycoming 3; McKean 3; Columbia 2; Huntingdon 2; Lebanon 2; Northampton 2; Schuylkill 2; Venango 2; Wayne 2; Beaver 1; Bradford 1; Cameron 1; Clarion 1; Crawford 1; Franklin 1; Indiana 1; Philadelphia 1; Pike 1; Susquehanna 1; Tioga 1; Union 1; Warren 1; Wyoming 1; (blank) 1.

Right of Way, PA address rows (989; 64 counties plus 8 blank): Allegheny 90; Lancaster 82; Montgomery 64; York 61; Chester 51; Berks 45; Bucks 41; Dauphin 39; Centre 33; Lehigh 32; Cumberland 27; Lebanon 25; Westmoreland 25; Erie 23; Luzerne 22; Butler 20; Franklin 18; Northampton 17; Lycoming 16; Blair 15; Delaware 14; Adams 13; Crawford 12; Schuylkill 12; Monroe 10; Bedford 9; Beaver 8; Clearfield 8; Columbia 8; Lackawanna 8; Somerset 8; Washington 8; Bradford 7; Cambria 7; Fayette 7; Mercer 7; McKean 6; Snyder 6; Susquehanna 6; Warren 6; Philadelphia 5; Tioga 5; Union 5; Venango 5; Clinton 4; Jefferson 4; Northumberland 4; Perry 4; Clarion 3; Huntingdon 3; Indiana 3; Mifflin 3; Armstrong 2; Cameron 2; Elk 2; Pike 2; Wyoming 2; Carbon 1; Fulton 1; Juniata 1; Lawrence 1; Montour 1; Potter 1; Wayne 1; (blank) 8.

## Sanitized CSV

`pda-pa-pesticide-business-licenses-sanitized.csv`: 1,401 rows, one per spreadsheet row, sorted by category then license number. Columns: `business_name`, `license_no`, `license_category` (Aquatic or Right of Way), `county`, `city`, `state`.

Removed: street address (Address1, Address2), ZIP code and phone. The workbook author metadata stays out because the raw file is not committed.

Business names changed (9 rows):
- Replaced with `Private individual (withheld)` where the business name is a person's name, or a person's name plus a role (6 rows): 5 Right of Way and 1 Aquatic.
- Trimmed to the trade name where the licensed name adds an owner's personal name (3 Right of Way rows): a "<trade name> / <person>" entry, a "<trade name> <person>" entry, and a "<person> dba <trade name>" entry.

Business names that include a person's name as part of a company name with a business descriptor or Inc/LLC (for example a landscaping firm named after its founder) are kept as licensed. They are registered business names, not contact details.

## How this can help later

- **Lookup of commercial applicator businesses.** If Pennsylvania application records arrive later (for example from PennDOT, utilities, railroads or municipalities), the license number and business name can help match operator names to licensed right-of-way or aquatic businesses.
- **Context, not coverage.** The list shows which businesses are licensed for right-of-way or aquatic work and where they are based. It cannot show whether, where or how much they sprayed.
- **Follow-up leads.** The response points to PennDOT for roadside and highway right-of-way records (items 1, 2, 4 and 5). PDA says it keeps no use reporting and no electronic inspection or enforcement summary.

## Files

- `README.md` (this file)
- `pda-pa-pesticide-business-licenses-sanitized.csv`
