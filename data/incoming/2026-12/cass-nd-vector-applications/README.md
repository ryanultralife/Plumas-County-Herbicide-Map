# Cass County (ND) Vector Control inspections and applications

Source file: InspectionsAndApplications.xlsx, SHA-256 `4a5d32e63ccdf4e1fc33d208819953aa9b0277e6afda2046519cebceff5e63ae`. The raw workbook is not committed.

The sheet has 295,989 rows and mixes inspections with applications. Daily exports repeat earlier list items. Rows were collapsed by list ID, keeping the latest version. Four application rows have no list ID and were kept. 43,612 rows, almost all from the 2020 exports, have no treatment fields, so 2020 applications cannot be separated and were not staged.

## Application decision

Source 175, `nd_cass_county_vector_inspections_applications`: 20,779 rows.

| Group | Count | Decision |
|---|---:|---|
| Product recorded, and amount or acres greater than zero | 20,569 after duplicate-submission removal | Staged. Quantity is evidence of treatment. |
| Product recorded, amount zero or blank, and acres zero or blank | 18,272 before duplicate-submission removal | Kept 10 whose notes state that treatment happened. Excluded 18,251 staged rows that had no such evidence. A product name alone was not treated as evidence. |
| No product, but amount or acres greater than zero | 205 | Kept 200. A recorded amount or acres is evidence of treatment. Excluded 5 whose material is `Test`. |

Inspection rows with no product and no amount or acres were not staged.

Near-duplicate submissions, same site, same treatment timestamp, same product and quantity, different list IDs, were collapsed to the lowest list ID. After the evidence filter, 8 such extras were dropped.

Years: 2022: 3,642; 2023: 4,630; 2024: 5,435; 2025: 4,725; 2026: 2,347.

Five site-and-timestamp pairs have two product lines, each its own list record with its own product and amount. They are kept as separate recorded applications. The counting rule treats one application that covers several places as one application; it does not collapse separate product records from one visit.

## Overlap

Source 78, `nd_cass_county_larvicide_index`, is 296 PLSS section summaries for 2023 and 2024, chemical "Mosquito larvicide". It is the same Cass Vector Control larviciding program as the 2023-2024 larvicide visits in this sheet. The index has no month field. Source 175 has 2023-2024 larvicide visits in May through September, plus barrier-spray visits. Unequal row counts do not make them distinct.

Decision: keep the visit-level applications in source 175 for 2023-2024, and remove the 296 source 78 section rows from staging. The removed rows are backed up in `nd_cass_larvicide_index_source78_backup.csv`. The source 78 metadata row remains, with row_count 0.

Other Cass sources are distinct:

- Source 77 is 85 undated Perm-X ULV adulticide spray sections. This sheet has no Perm-X rows.
- Sources 128 and 129 are Cass County Weed Control herbicide GPS cells and the J & J rights-of-way spray log. Their products are herbicides such as Tordon, Freelexx and Milestone, not mosquito larvicides or barrier sprays.

Rows removed from source 175 in the review revision are not in this pull request. That backup is kept only locally, outside git, because it is a large set of excluded rows and is not needed to reproduce the staged applications. The staged CSV and this README record the exclusion counts.

## Location and privacy

The sheet has no latitude or longitude. Location is a numeric site code and PLSS township/range/section. The site code can identify a site, so it is omitted from the committed CSV and from staging. Township/range and section are kept.

Rows with a valid Cass County PLSS section (section 1 through 36) are placed at the centre of that one-square-mile section and labeled approximate section-level locations. Where the source 78 backup has a section coordinate that falls inside Cass County, that coordinate is reused. Source 77 is city and rural adulticide spray areas, not PLSS sections, so it does not supply section centres. Remaining Cass sections use the centroid of the BLM National PLSS section polygon. Where a source 78 coordinate falls outside the Census TIGER Cass County boundary and the BLM centroid falls inside, the BLM centroid is used.

Mapped: 10,130 rows in 250 sections. Of those, 8,230 rows reuse a source 78 section coordinate and 1,900 use a BLM PLSS centroid. All 250 mapped points fall inside Cass County.

Unmapped: 10,649 rows.

| Reason | Rows |
|---|---:|
| Section is not a PLSS section 1-36 | 8,964 |
| Recorded section is a Minnesota PLSS section, in Clay County, MN | 1,379 |
| Section centre falls outside Cass County (14048-32, 208 rows) | 208 |
| Township/range or section missing | 98 |

Addresses were not used for placement.

The committed CSV fields are state, source key, record id, year, county, operator, activity, chemical, helicopter, acres, coordinates where a Cass County section centre is available, and raw properties limited to treatment date, township/range, section, material amount, application basis and the location label. There are no addresses, residence site names, site codes, staff names, emails or free-text notes.

`cass_plss_section_centres.csv` lists the 250 section centres used for mapping.

The 92-page handwritten Cass spray-report transcription remains open.

## Follow-up after #387

The staged file before this follow-up is kept locally, outside this pull request. Earlier git history already holds that 20,779-row backup.

### Clay County, Minnesota

The City of Moorhead states that Cass County Vector Control is the city's mosquito control contractor and that its services include larvicide application: https://www.cityofmoorhead.com/departments/public-works/mosquito-control-information-methodology/mosquito-control-services. The operator name in the records remains Cass County Vector Control. An official page using the name Cass Clay Vector Control was not found.

The 1,379 rows whose PLSS section exists only on the Minnesota side of the Red River are Clay County, Minnesota work. They stay mapped at the Minnesota PLSS section centroid.

Section 14048-32 and the other range 48 sections that have both a North Dakota polygon and a Minnesota polygon are split by the river. The workbook has no city column and no street-address column. `field_Site` is a site number, not a site-type name. Jurisdiction codes are shared across both sides, so they do not identify a state. Notes on the staged split-section rows do not name Moorhead, Clay County, Fargo, or a street, except one staged note that names a Moorhead neighborhood. That note is on record 56606. Its section field is 14048-20, and its site code points to 14048-17. Two unstaged workbook rows in 14048-17 name the same Moorhead neighborhood. That is evidence that some sites associated with 14048-17 are in Moorhead. It does not show which side every row in 14048-17 or 14048-20 is on, and a split section can contain land on both sides.

No split section has workbook evidence that places all of its rows on one side. All 1,974 staged rows in those split sections are left unmapped: 1,766 previously placed on the North Dakota section centre, and 208 in 14048-32 previously placed on the Minnesota portion centroid. The stored state label is the earlier geometric assignment and is not confirmed by the workbook. The 208 rows in 14048-32 stay labeled Minnesota, Clay County, and unmapped. The other split-section rows stay labeled North Dakota, Cass County, and unmapped.

No staged Minnesota source covers Clay County mosquito applications. The 1,587 rows labeled Clay County were moved from North Dakota so they are not counted twice. Of those, 1,379 remain mapped.

After this change, source 175 is:

| State | Rows | Mapped | Unmapped |
|---|---:|---:|---:|
| North Dakota, Cass County | 19,192 | 8,364 | 10,828 |
| Minnesota, Clay County | 1,587 | 1,379 | 208 |

North Dakota mapped records are 48,634. Minnesota mapped records are 2,003. State record totals are unchanged: North Dakota 59,634 and Minnesota 3,565.

Some of those sections are only partly inside Moorhead. Dilworth reports that it does its own mosquito spraying. The section centres are in Clay County, Minnesota, and the rows are staged as Clay County rather than assigned to a city.

### Section codes outside 1-36

8,964 rows have a section outside 1-36, including 8,109 with section 99. The sheet has no codebook, and no public district document found explains the codes.

The notes, site number, jurisdiction, action, product and month columns were checked. There is no site-type column. Section 99 has 8,109 staged rows, almost all with site numbers 201-498. Its product is mostly Vectoprime FG (7,642). Months run May through September, similar to ordinary sections. Of the workbook notes on section 99, a few mention a ditch or a culvert, and none mention a catch basin or a storm drain. One section 99 note refers to Horace, which is inland in Cass County, so 99 is not only riverside work.

Sections 90 through 98 are almost all 2026, mostly Vectoprime FG, and mostly site numbers 200 or higher. Sections 87 and 89 match that site-number pattern. Sections 48, 49 and 80 do not: their site numbers are mostly under 200, and the product is mostly Wisdom TC.

Site numbers of 200 or higher also occur on 2,060 ordinary section rows, so that range is not unique to the 90s codes. The correlation does not define the codes. These rows stay unmapped. They are not placed at a township point.

### Acres

Five Altosid XR briquet rows have acres equal to the material amount: 41078 (14), 41265 (366), 41382 (306), 41397 (172) and 44032 (63). Other briquet rows with acres have a maximum of 8 acres, and where both fields are filled the amount is typically about 193 per acre. The five acres values are blanked. The reported value is kept in raw properties. No estimate is substituted. Other products sometimes have acres equal to the amount, but those acres are within the range of that product and were left as reported.

### Source 78 section-years with no matching visits

28 source 78 section-years, about 936 acres, have no matching staged source 175 visit in the same year and section. Several pairs have identical 2023 and 2024 acres, including 14049-11 at about 268 acres and 14052-36 at about 58 acres. Many of those section-years have inspection rows with no positive amount or acres, or no workbook rows at all. The repeated acres and the treated-site counts fit a site inventory of mapped breeding-site area more than a visit log. Because source 78 was removed as an overlapping summary, those section-years are not restored. They are not evidence that staged visit-level treatments were deleted.

## Questions for the source

Tracker id: `nd-cass-county-herbicide`. Public source: Cass County Vector Control inspections and applications workbook.

1. What do section codes 87, 89-99, and the other codes outside 1-36 (48, 49 and 80), mean? Do any of them mean catch basins, storm drains, ditches, or another site type within the recorded township?
2. Records 41078, 41265, 41382, 41397 and 44032 are Altosid XR briquet rows whose acres equal the material amount (14, 366, 306, 172 and 63). Are those acres values briquet counts, or treated acres?
3. For sections that the Red River splits, including 14048-32, 14048-17 and 14048-20, which side of the river were the recorded treatments on? The workbook does not say.
4. Record 56606 has section 20, while its site code begins with 1404817. Which section is correct?

