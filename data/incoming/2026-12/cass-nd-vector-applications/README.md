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

Mapped: 10,131 rows in 250 sections. Of those, 8,230 rows reuse a source 78 section coordinate and 1,901 use a BLM PLSS centroid. All 250 mapped points fall inside Cass County.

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

The source 78 larvicide index does not settle the side. Its rows for these sections are labeled Cass County, North Dakota, but the index coordinate for a split section falls in Cass County for some sections and in Clay County, Minnesota, for others, including 14048-32. A section summary point is not a visit location.

All 1,974 rows in those split sections are placed again at the approximate section point used before they were unmapped. Each row keeps its current state label: 1,766 remain North Dakota, Cass County, and 208 in 14048-32 remain Minnesota, Clay County. Each of those rows has the property `river_section`: "section straddles the Red River; side not confirmed".

No staged Minnesota source covers Clay County mosquito applications. The 1,587 rows labeled Clay County were moved from North Dakota so they are not counted twice. All 1,587 are mapped.

After this change, source 175 is:

| State | Rows | Mapped | Unmapped |
|---|---:|---:|---:|
| North Dakota, Cass County | 19,192 | 10,131 | 9,061 |
| Minnesota, Clay County | 1,587 | 1,587 | 0 |

North Dakota mapped records are 50,401. Minnesota mapped records are 2,211. State record totals are unchanged: North Dakota 59,634 and Minnesota 3,565.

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

Cass County Vector Control workbook `InspectionsAndApplications.xlsx`. The record id is the workbook column `ID`. The date is `field_TreatmentDate`. The location columns are `field_TownshipRange` and `field_Section`. Tracker id: `nd-cass-county-herbicide`.

1. In `field_Section`, what do the codes 48, 49, 80, 87 and 89 through 99 mean? Please answer with the meaning of each code, or say if a code is a site type such as a catch basin, storm drain or ditch.

2. For these Altosid XR briquet records, does `field_AcresTreated` hold treated acres or a briquet count?
   - `ID` 41078, `field_TreatmentDate` 2023-05-16, `field_TownshipRange` and `field_Section` blank, `field_AcresTreated` 14
   - `ID` 41265, `field_TreatmentDate` 2023-05-16, `field_TownshipRange` 14049, `field_Section` 23, `field_AcresTreated` 366
   - `ID` 41382, `field_TreatmentDate` 2023-05-16, `field_TownshipRange` 14049, `field_Section` 25, `field_AcresTreated` 306
   - `ID` 41397, `field_TreatmentDate` 2023-05-16, `field_TownshipRange` 14049, `field_Section` 25, `field_AcresTreated` 172
   - `ID` 44032, `field_TreatmentDate` 2023-05-25, `field_TownshipRange` 13949, `field_Section` 5, `field_AcresTreated` 63

3. Some sections in range 48 are crossed by the Red River, including 14048-32, 14048-17 and 14048-20. Does any field in this workbook indicate the city or the state for those records? If yes, please name the column.

4. For `ID` 56606, `field_TreatmentDate` 2023-06-29, `field_Section` is 20, but `field_SiteCode` begins with 1404817. Which section is correct?

Great Smoky Mountains National Park historic hemlock treatment locations. Dataset title: `GRSM_HWA_TREATMENT_HISTORIC`. URL: https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/GRSM_HWA_TREATMENT_HISTORIC/FeatureServer . Published contact: Great Smoky Mountains National Park, Resource Management & Science, Vegetation Management Branch.

5. Are these 2017 points park treatments, partner treatments outside the park, or coordinate errors? The source ids are the layer `OBJECTID` and `GlobalID`.
   - `OBJECTID` 47525, `GlobalID` b5a52341-3ac3-4254-8559-266b41121bb4, year 2017, latitude 36.037058, longitude -82.840504
   - `OBJECTID` 47526, `GlobalID` 59673c5d-838a-4aa3-8df4-299649300063, year 2017, latitude 36.076919, longitude -82.771472
   - `OBJECTID` 47527, `GlobalID` 380f36a2-0da0-436f-8ad8-7a6a28ecb08e, year 2017, latitude 36.052013, longitude -82.725402
   - `OBJECTID` 47528, `GlobalID` b2403af5-71de-42c4-99f6-e152f1a4d10c, year 2017, latitude 36.053941, longitude -82.723015
   - `OBJECTID` 47529, `GlobalID` 0fc95049-c237-454e-aa40-c02ba8f815b3, year 2017, latitude 36.054442, longitude -82.722333

## County corrections, December 29 evening

Cass County Vector Control explained the section codes and two records.

- Sections 87-98 are a new 2026 site structure, not PLSS sections. Those rows stay unmapped. The county pointed to https://services3.arcgis.com/FfaYFAGw35NpRJTp/arcgis/rest/services/AtvSectionsBeta/FeatureServer.
- Section 99 covers sites that span multiple sections, such as an interstate ditch. Those sites were later changed to the 87-98 codes. Section 99 rows stay unmapped.
- Section 80 is an error. Those rows stay unmapped.
- Sections 48 and 49 are still under investigation. Those rows stay unmapped.
- Record 41265 is 366 bricks applied over 1.66 acres, at 220 bricks per acre. Acres are now 1.66. The recorded value 366 is kept as the briquet count.
- Record 199798 should have section code 18, not 48. It is placed at the centre of section 13948-18, the same approximate point used for the other rows in that section. That section straddles the Red River, and the side is not confirmed.

The committed CSV SHA-256 is `6dea632bfdc50ca6503be913e49df84a036e7fe268d405ab5efd39c7736f0a78`. The source metadata hash remains the raw workbook hash.

## Section codes 87-98 placement

The 830 unmapped rows with section codes 87-98 are placed from the Cass County Vector Control layer AtvSectionsBeta (https://services3.arcgis.com/FfaYFAGw35NpRJTp/arcgis/rest/services/AtvSectionsBeta/FeatureServer). The layer has 43 polygons. Each polygon has a township name and a section code from 87 to 98.

Township names were matched to PLSS township-range by polygon location: Reed 14049, Barnes 13949, Stanley 13849, Moorhead 13948, Oakport 14048, Mapleton 13950, Warren 13850. Each of the 830 rows matched exactly one polygon by its township/range and section code. No match was ambiguous, and none was skipped.

Each row is placed at a point inside its polygon and labeled as an approximate location. The rows keep their recorded state and county, North Dakota, Cass County. For 187 of these rows the point inside the polygon falls on the Minnesota side of the Red River. Those rows keep the North Dakota label and carry the note that the side is not confirmed.

Counts in the committed CSV, after this placement:

| State | Rows | Mapped | Unmapped |
|---|---:|---:|---:|
| North Dakota, Cass County | 19,192 | 10,961 | 8,231 |
| Minnesota, Clay County | 1,587 | 1,587 | 0 |

Staging still has the 830 rows unmapped. The North Dakota page and the North Dakota map are left as they are until that staging update is applied.

Section 99, section 80, sections 48 and 49, and rows missing township/range or section stay unmapped.

The committed CSV SHA-256 is `6dea632bfdc50ca6503be913e49df84a036e7fe268d405ab5efd39c7736f0a78`. The staging update for these 830 rows is prepared but not applied.
