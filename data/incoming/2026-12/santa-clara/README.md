# Santa Clara County: permit sites, permit conditions, NOIs, operator roster, field-boundary layer

Eight files from the Santa Clara County Agricultural Commissioner, received 2026-12-14 (county export dated 2026-12-04): three CalAgPermits workbooks (permit sites and commodities, permit conditions, notices of intent), a county field-boundary shapefile (four parts) and a CSV copy of that shapefile's attribute table. The two workbooks named "Redacted" still carried agent contact columns, which are dropped here. Source checksums (sha256) as received:

| Source | sha256 |
|---|---|
| PermitSearchResults_Redacted.xlsx | `c74b7907ba40be279def887f7041e2061ab323f8c67b452662660392e44d9cab` |
| PermitConditionsSearchResults_Redacted.xlsx | `bbbc4512279ae0405264aad27170205f394443221fddad0815c9a3eae4e35ef8` |
| NoticeOfIntent.xlsx | `fbb2375d6164aa9db7c9499d052ad2e631a1cf8328134481178c1d0cccd54ca8` |
| field_boundaries_43.shp | `e61a581113d56a4e824a9167f6db23b64a3b7a7481b99b0372f2e1dfe5a6c6e2` |
| field_boundaries_43.dbf | `004a6731ecf083ed1a2dd60b0d3c2d09e0a789e1b8477b80b2e81ad41a86e52b` |
| field_boundaries_43.shx | `0bdbfb1d0508e9955313af228a7d128bce9527ed59a1fcde07a64132d7a6eabe` |
| field_boundaries_43.prj | `93d3d5f7ff1673dd8228c2fd30c927002c24e73b333ec4fa2d5534d430f53a51` |
| fieldboundries.csv | `c48bb271cb6ba62baff0564f781d6709d0b793d19dff796f929ce721f6cb6f1f` |

The county's export carries no product, pounds or application-date use records for Santa Clara; the only use-like data is the NOI file (planned applications). Nothing here is a use report.

Prepared, **not loaded**. Database loads are paused until the IO budget recovers, so nothing here has changed the map.

## Files here

| File | Rows in | Rows out | Permits | By year |
|---|---|---|---|---|
| `santa-clara-permit-sites.csv` | 18,243 | 18,243 | 524 | 2022: 3,273, 2023: 3,508, 2024: 3,351, 2025: 3,950, 2026: 4,144, 2027: 17 |
| `santa-clara-permit-conditions.csv` | 2,154 | 2,154 | 524 | 2022: 414, 2023: 431, 2024: 425, 2025: 445, 2026: 431, 2027: 8 |
| `santa-clara-notice-of-intent.csv` | 7,047 | 7,047 | 52 | 2022: 498, 2023: 2,555, 2024: 1,371, 2025: 819, 2026: 1,804 |
| `santa-clara-field-boundaries.geojson` | 6,869 | 6,684 | 432 | 2022: 1,026, 2023: 1,244, 2024: 1,276, 2025: 1,557, 2026: 1,581 |

Rows in = rows out for the three workbooks: nothing is filtered. Years are the permit year (site and conditions files), the application year (NOIs) and the permit year (field layer).

- **Permit sites.** 9,905 rows are operator-ID permits and 8,338 restricted-material permits; 17,903 rows are agricultural-use, 171 non-ag and 169 both. Effective dates run 2021-11-30 to 2027-01-01. 21 rows are exact duplicates in the kept columns and are kept as delivered. 14 rows have no site id, 190 have no commodity, and 1 row has no operator name. 15,041 rows (83%) carry a complete PLSS section (M, T, R, S); 3,202 do not (3,055 as delivered, plus 147 beehive rows blanked below). Commodity rows without a section are mostly operator-ID rotational-crop lists.
- **Permit conditions.** One row per permit and condition. 584 rows (118 permits) carry a condition code (for example 1124, ALPHOS Label, 2,4-D, 6432, METAM, FUMNOI); 1,570 rows have a blank code and are "Custom" conditions (1,597 custom rows in total) whose text is not part of this export. Conditions are permit rules, not use. Every permit here is also in the permit-site file.
- **NOIs.** Application dates run 2022-09-10 to 2026-12-30; 44 rows are dated after the 2026-12-04 export, i.e. notices of planned applications. 7,045 of 7,047 rows carry a section (Meridian, Township, Range, Section). One row per product on a notice: EPA registration number and product name on every row, quantity used on 7,046. 0 duplicate rows. The 52 NOI permits all appear in the permit-site file.

Operator roster for `build/enrich_operator_names.py` (one row per permit number, latest year's name, agent column blank): `data/incoming/2026-12/santa-clara-2022-2027.csv`, 522 permits (454 operator-ID, 68 restricted-material by the type on the latest permit year). 521 carry the county's own 43 prefix, 1 carries another county's (35).

## What each file is

- `santa-clara-permit-sites.csv`: Permitted sites and listed commodities (not use records): no products, pounds or application dates. Location is the PLSS section the county lists; no coordinates are added. **Confidence: section-level permit locations (high for what is stated, no use information).**
- `santa-clara-permit-conditions.csv`: Permit-level conditions. **Confidence: conditions only; no location.**
- `santa-clara-notice-of-intent.csv`: Notices of intent: applications the permittee planned, filed before restricted-material use. They are not confirmed use and are not loaded as applications. **Confidence: planned, section-level (medium as a record of what happened, high as a record of what was filed).**
- `santa-clara-field-boundaries.geojson`: Field polygons keyed by permit number, site id and permit year. See below. **Confidence: medium-high for location (the polygon sections agree with the permit-site sections), no use information.**

## Field boundaries

- **CRS and structure.** The shapefile is NAD83 / California Teale Albers (metres) with 6,869 polygon records and no null shapes; the dbf has 6,869 matching rows and the CSV copy is the same attribute table. Reprojected to WGS84 the extent is 36.89 to 37.49 N, 122.20 to 121.21 W, inside Santa Clara County. Each record's polygon area matches the county's own calculated-acres field (median difference under 0.0001 acre; 2 records differ by more than 1 acre, the largest 1.3).
- **Keying.** Every record has permit number, site id and permit year. All 4,644 distinct (permit, site, year) keys in the layer match a site in the permit-site file, and the section in the layer agrees with the section in the permit-site file on all 6,680 features that can be compared (4 features have no section in the permit-site file). The layer covers 4,644 of the 7,524 permit-site-years (1,292 of 2,090 permit-sites in some year); 11,530 of the 18,243 permit-site rows sit in a site-year that has a polygon. Site ids are not zero-padded consistently (for example `1` and `01` are different sites); they are kept exactly as delivered and must be matched as written.
- **Versions.** The county keeps one polygon per permit version, so a site-year can appear more than once (version 1 to 7; `most_recent_for_year` marks the latest). 6,684 features cover 4,644 site-years. Statuses: Issued, Revised, Violation, InRevision, In Progress.
- **Written to the layer:** permit number, site id, permit year, version, status, the two most-recent flags, effective and expiry dates, crop list, size and units, calculated acres, section. Coordinates are rounded to 5 decimals (about 1 m).
- **Not written:** permittee name (the roster carries it by permit number), site name and location narrative (the narrative holds street addresses, e.g. golf course and farm street addresses), and the county's internal row keys.
- **Left out of the layer:** 24 polygons whose crop list names beehives (location is confidential, see below) and 161 polygons for the two withheld permits below. 7 features have an unreadable size (the county wrote asterisks) and carry a null size; their calculated acres are kept.
- **Caveat.** These are permit-site boundaries drawn by the county, not treated acres; a polygon is where a site is permitted, not where a product was applied.

## Join caveats

- **Nonstandard permit numbers (kept as delivered).** The county's own ids are 6 digits (292 roster permits), 6 digits plus a letter suffix R, U or similar (222), 7 digits (4) or 5 digits (4); one is another county's (351723R). A PUR owner id ends in the permit as 7 characters, so a 6-digit permit does not line up with the last 7 characters unless the loader knows how the county's ids are written in PUR. The padding is not known from these files, so none is guessed; confirm with a read-only check of the county's PUR owner ids at load time.
- **Case.** Suffix letters appear in both cases (the NOI export writes them in lower case). The roster upper-cases ids and folds 7 duplicates (same permit, same name); the CSVs are left as delivered.
- **Name variants.** 26 permits list more than one operator spelling across years and files (spelling, case, trade name). The roster keeps the name on the latest permit year, as the shared helper does for the other counties. No name appears under two permit numbers.
- **Individuals.** Many permittees are individual growers; names are kept as in the SLO, Yuba, Humboldt, Tuolumne and Calaveras rosters. No agent, applicator or staff name is written anywhere.

## Privacy

Dropped from the committed files, before anything is written: agent name, mailing and physical addresses, phone, alternate phone, cell, fax and email (the "Redacted" files still carried them), issuing officer, location narrative and site name (permit sites), site location and site name (NOIs), applicator name, licence and address, submitted, entered and reviewed by, and the free-text environmental-changes, mitigation and time-waiver-reason columns. The trailing unnamed empty column is not written. No `Search Criteria` sheet is read. Cells in kept columns that matched an email, phone or street-address pattern: none.

Permittee names withheld: 2 permits, blanked in every file and left out of the roster and field layer. One is an LLC named after a street address and parcel number (permit 430870; 11 site rows, 2 condition rows and 2 layer polygons). The other is the county's test account (permit 4300521; 176 site rows, 20 condition rows and 159 layer polygons). 209 site and condition rows in all have a blank operator name for this reason, plus the 1 site row (permit 430166) the county delivered blank. Names were also compared with the county staff named in the issuing-officer and reviewed-by columns and in the export header: no permittee matches a staff member.

Beehive locations are confidential under Food and Agricultural Code section 29041, and the county delivered section columns on 147 beehive commodity rows. Those 147 rows keep their other columns but have M, T, R and S blanked; beehive polygons are not in the field layer.

## Reproduce

`python data/incoming/2026-12/normalize_santa_clara.py <raw folder> [--dpr <CDPR PUR extract csv>]` (raw workbooks and shapefile are git-ignored and stay off-repo; the field layer needs pyproj). The shared helper is unchanged.

## Load (pending IO recovery)

Names: `DBURL=... python build/enrich_operator_names.py --only incoming_local` picks up the roster CSV after the id-padding check above. No application rows are prepared, so no `map_agg` rebuild or `CELLS_KEY` bump follows from it. The permit-site, condition, NOI and field-layer files are reference data for later use and are not loaded.
