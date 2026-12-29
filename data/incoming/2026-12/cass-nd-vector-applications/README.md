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

The staged file before this follow-up is backed up in `nd_cass_vector_source175_before_followup_backup.csv`.

### Clay County, Minnesota

The City of Moorhead states that Cass County Vector Control is the city's mosquito control contractor and that its services include larvicide application: https://www.cityofmoorhead.com/departments/public-works/mosquito-control-information-methodology/mosquito-control-services. The operator name in the records remains Cass County Vector Control. An official page using the name Cass Clay Vector Control was not found.

The 1,379 rows whose PLSS section is in Minnesota, plus the 208 rows in section 14048-32, are Clay County, Minnesota work. Section 14048-32 is split by the Red River. Its North Dakota portion is a small riverside sliver, and the Minnesota portion centroid falls in Clay County and inside Moorhead. Those 208 rows are placed at the Minnesota portion centroid.

No staged Minnesota source covers Clay County mosquito applications. The 1,587 rows were moved from North Dakota, Cass County to Minnesota, Clay County, so they are not counted twice. Each is placed at the BLM PLSS section centroid and labeled an approximate section-level location. 21 sections.

Some of those sections are only partly inside Moorhead. Dilworth reports that it does its own mosquito spraying. The section centres are in Clay County, Minnesota, and the rows are staged as Clay County rather than assigned to a city.

### Section codes outside 1-36

8,964 rows have a section outside 1-36, including 8,109 with section 99. The sheet has no codebook. Site numbers on section 99 rows are mostly in the 200s and 400s, unlike many ordinary sections, but that does not show that 99 means catch basins. These rows stay unmapped. They are not placed at a township point.

### Acres

Five Altosid XR briquet rows have acres equal to the material amount: 41078 (14), 41265 (366), 41382 (306), 41397 (172) and 44032 (63). Other briquet rows with acres have a maximum of 8 acres, and where both fields are filled the amount is typically about 193 per acre. The five acres values are blanked. The reported value is kept in raw properties. No estimate is substituted. Other products sometimes have acres equal to the amount, but those acres are within the range of that product and were left as reported.

### Source 78 section-years with no matching visits

28 source 78 section-years, about 936 acres, have no matching staged source 175 visit in the same year and section. Several pairs have identical 2023 and 2024 acres, including 14049-11 at about 268 acres and 14052-36 at about 58 acres. Many of those section-years have inspection rows with no positive amount or acres, or no workbook rows at all. The repeated acres and the treated-site counts fit a site inventory of mapped breeding-site area more than a visit log. Because source 78 was removed as an overlapping summary, those section-years are not restored. They are not evidence that staged visit-level treatments were deleted.
