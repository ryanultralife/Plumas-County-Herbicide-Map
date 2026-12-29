# Planned use: timber notices, CFIP/VMP plans and Shasta contract scope

**Planned use, not confirmed application.** Everything in this folder records an intent, a plan or a contract scope.
None of it is written to `applications`, the map aggregates or any application total.

## Files

| File | Rows | Contents |
|---|---|---|
| `timber-notices.csv` | 25 | One row per timber notice of intent (Central Valley Water Board PRA 279, 2018-2026) |
| `timber-notice-entries.csv` | 391 | Full per-notice record: one row for each harvest document listed in a notice, plus one correspondence row |
| `cfip-vmp-plans.csv` | 17 | CFIP plans and two related fuels-reduction records from the same request |
| `shasta-contract-scope.csv` | 196 | Shasta County Public Works contract Exhibit A scope (agreement 706682). Table only, no coordinates |
| `build_planned_use.py` | | Builds `data/planned_use/planned_use.geojson` from the records above |
| `planned_use.sql` | | Definition of `staging.planned_use` (RLS on, no public access) |

The display file `data/planned_use/planned_use.geojson` has 202 points: 187 timber plans and 15 CFIP plans.
Four plans have no usable location and stay only in the tables here.

## Timber notices

- 390 harvest-document entries and 1 correspondence entry. 217 THP entries (102 plans), 171 emergency-notice entries
  (85 plans) and 2 NTMP entries (2 plans), for 189 distinct plans.
- The 2024 Blodgett Forest letter (N23) names one THP and two emergency notices and gives two sections jointly for all
  three, with the township and range labels swapped. The THP keeps its CAL FIRE match; both emergency notices,
  including `4-23EM-00126`, are unlocated rather than assigned a guessed section.
- Location: every THP entry is a `calfire_thp_match`, placed at a point inside the CAL FIRE plan polygons.
  Located emergency notices and NTMPs use `plss_listed_sections_centroid`, the approximate centre of the BLM CadNSDI
  sections listed in the notice. Those points are not THP matches and are not a known spray location.
- Counties come from the suffix of the harvest document id and agree with the CAL FIRE THP county on all 217 THP
  matches. The older `counties_mentioned` values in `../cvrwqcb-pra279/cvrwqcb-pra279-timber-nois-2018-2026.csv` are
  not used. Only 29 entries are in Sierra County. The two unsuffixed Blodgett emergency notices are inferred as El Dorado.
  Every located point is inside or within about 600 m of its stated county.
- Plan names are the unit names used by the operator in its notice.

## Amendments and repeated documents

Three notice chains are each treated as one notice group:

- 2020 Tahoe District: N03 (original), N06 (spreadsheet version that adds two plans), N07 (amendment for one of those plans).
- 2021 Tahoe District: N08 (original), N09 (amendment that adds one plan).
- 2023 Camino District: N20 (original), N19 (addendum that adds 15 emergency notices).

The display layer has one feature per harvest document. Each feature's `notices` list has one entry per notice group,
so an amendment is never counted twice. The same document in separate, non-amendment notices keeps a separate
`notices` entry for each. That happens for 107 plans: 106 are yearly notices in different years, and one,
`2-18-005-YUB`, was listed in 2021 by both the Stirling (N10) and Tahoe (N08/N09) districts.

## Chemicals

`chemicals_basis` says how specific a list is:

- `per_plan_from_spreadsheet_N06`: listed for that plan in the 2020 spreadsheet (also used for N03).
- `notice_wide_union_of_per_plan_table`: every chemical seen in the scanned table of that notice, not matched to each plan.
- `notice_wide_candidates_under_consideration`: chemicals the notice says may be used. For N04 and N11 that list covers
  only the THP areas; the emergency-notice areas there refer to a 2018 notice that was not provided.
- `district_wide_list`, `inherited_from_amended_notice_N20`, `notice_wide_as_stated`, `not_stated`.

Obvious misspellings in the 2020 spreadsheet were corrected. "Carboxylic acid" is kept as written.

## CFIP/VMP

17 records, 15 mapped. Two separate CFIP agreements cover the same property; both are kept and linked through
`same_property_plan_id`. No herbicide active ingredient is named. `practice` is a short classification of the stated treatment.

## Acres

THP `plan_acres` is the CAL FIRE harvest plan area, not treated acres. CFIP planned acres use several different bases
(`plan_acres_basis`). Do not sum either across plans or across bases.

## Shasta contract scope

187 road segments and 9 area-spraying sites listed in Exhibit A of the county's vegetation contract with
ServFirst, Inc. dba Redding Spray Service (executed March 2025, term ending 2027-12-31). This is contract scope, a
planned use. No segment geometry was available, so no coordinates were assigned. `centerline_length_ft` and
`area_sqft` are as stated in the exhibit. Loc number 1-006 is used twice in the exhibit; `segment_id` is unique.

## Privacy

Private individuals and trusts are shown as `Private landowner (withheld)` (1 timber plan, 10 CFIP plans).
For those plans this layer leaves out the agency document or project number, secondary id, source filename, PLSS
sections, watershed, trust-versus-individual type, timing and free-text notes. Exact coordinates for four of them are
replaced by the centre of their listed PLSS sections. The older normalized files in `../cvrwqcb-pra279/` still carry
those identifiers and were left unchanged. Staff names, contacts, addresses and parcel numbers are not included.
Named operators are companies, institutions, nonprofits or public agencies.
