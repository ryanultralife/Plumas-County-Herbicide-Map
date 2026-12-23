# CAL FIRE approved Timber Harvesting Plans (THPs), 1997-2026: context layer, not applications

**Status: context only. Committed, not staged, not loaded.** No rows went into `public.applications` or `staging.*`. `map_agg`, `map_totals` and `CELLS_KEY` are unchanged.

Every row is labeled `record_type = approved_timber_harvest_plan_polygon (planned/permitted harvest; not a pesticide application)`. A THP is CAL FIRE's approval to harvest timber. The layer has **no herbicide, product, active ingredient or spray detail**, so it does not show that anything was sprayed. It can only give context, for example which timberland had approved harvest plans and who owned it.

## Source
- Service: `https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/ArcGIS/rest/services/CAL_FIRE_Timber_Harvest_Plans_Service_view_Public/FeatureServer` (ArcGIS item `f085ca0a1c42446080be421ec392f1c1`, "CAL FIRE Timber Harvesting Plans", owner Forest Practice GIS, CAL FIRE, public).
  - Layer 0 `THPs`: approved plans from the most recent 15 years, THP_YEAR 2011-2026. **78,526 polygons, 3,452 distinct plans** (`HD_NUM`).
  - Layer 2 `THPs_Historical`: THP_YEAR 1997-2010. **96,910 polygons, 8,252 distinct plans.**
  - The two layers share no `HD_NUM` or `GlobalID`.
- The old scraper address `CAL_FIRE_Timber_Harvesting_Plans_All_WGS84/FeatureServer/0` now returns `{"error":{"code":400,"message":"Invalid URL"}}`.
- `maxRecordCount`: 2,000 per layer (the service-level value is 1,000). Supports pagination, JSON, geoJSON and PBF.
- Fields: OBJECTID, GIS_ACRES, REGION, THP_YEAR, THP_NUM, COUNTY (3-letter code), TIMBEROWNR, LANDOWNER, LANDOWNCAT, SILVI_1, SILVI_2, SILVI_CAT, YARD, UNIT, PLAN_STAT, APPROVED, COMPLETED, EXPIRATION, EXPIRATION_EXT, COMMENTS, SPATL_MOD, MODIFIED, PROJECT_NAME, HD_NUM, CREATED_DATE, LAST_EDITED_DATE, GlobalID. Geometry is polygons in Web Mercator; pulled with `outSR=4326`.
- Pulled 2026-12-23 in OBJECTID batches of 2,000. All IDs were fetched, with no duplicates or gaps. Layer data last edited 2026-12-22 4:18 PM PT (layer 0) and 2:34 PM PT (layer 2).
- Raw pull SHA-256: layer 0 `95c00a1af7f004a4407424fec8cf9456c4ae35dd6bd17053fd5ccd5daf4f49b5`; layer 2 `1d7e3aa3f1b9913e5a7014cf87370f802812d2185be5912bd64a2dca2cbf6327`. The raw GeoJSON (about 235 MB and 261 MB) is not committed.
- Terms: the item's license text is a disclaimer. It says the State and CAL FIRE make no warranty of accuracy, that not all years are complete, that returned, withdrawn or cancelled plans are often missing, and that the data is a living dataset. It names no reuse license. Credit: "Forest Practice GIS, California Department of Forestry and Fire Protection (CAL FIRE)". Plan details: CalTREES, https://caltreesplans.resources.ca.gov/caltrees/.

## Files
| File | Contents |
|---|---|
| `calfire-thp-approved-plans-1997-2026.csv.gz` | 175,436 polygon rows (one per source polygon), both layers, with the polygon centroid (WGS84) instead of full geometry. The uncompressed CSV is about 78.5 MB. |
| `normalize_calfire_thp.py` | Builds the CSV from the two raw GeoJSON pulls: `python3 normalize_calfire_thp.py layer0.geojson layer2.geojson out.csv` |
| `normalize_summary.json` | Counts by layer, plan status, owner classification, and the CSV SHA-256 |

Columns: `record_id` (`calfire-thp:<layer>:<OBJECTID>`), `source_layer`, `record_type`, `hd_num` (harvest document number, the plan key), `thp_year`, `thp_num`, `county_code`, `county`, `region`, `gis_acres`, `timber_owner`, `timber_owner_type`, `landowner`, `landowner_type`, `landowner_category`, `silviculture_category`, `silviculture`, `yarding`, `plan_status`, `approved_date`, `completed_date`, `expiration_date`, `centroid_lat`, `centroid_lon`, `global_id`.

`PROJECT_NAME` and `COMMENTS` are left out. Project names sometimes include surnames.

## Privacy
- Owner fields are split on commas and semicolons. Timber companies, other companies, agencies, tribes, schools, churches and similar organizations keep their names.
- Any part that is a private individual, family trust, estate or life estate is replaced with `Private landowner (withheld)`. When a company and a person share a plan, the result reads like `Green Diamond Resource Co; Private landowner (withheld)`.
- `*_type` records `organization_or_agency`, `private_individual` or `mixed` for each owner field.
- The classification uses organization keywords plus a reviewed list of exceptions. It leans toward withholding when a name is unclear. 26,733 rows have at least one withheld owner.

## Duplicate check
- `public.applications` has 0 rows with source `thp`, an `app_id` starting `thp:`, or an activity mentioning timber harvest.
- `staging.sources` has no THP or CAL FIRE harvest-plan source. The only California rows in `staging.state_records` are `ca_marin_county_ipm_pesticide_use` (196 rows).
- The repo had no committed THP data before this folder.

## Why nothing was staged
There is no California context or planned-operations table. `staging.state_records`, `staging.blm_treatments` and `staging.usfs_facts_chem` hold other states' records and feed the state maps through `staging.us_map_agg`. Oregon FERNS notifications are stored there as Oregon state records, which is not a California context pattern. The closest California precedent is the Central Valley Water Board timber herbicide NOIs (`data/incoming/2026-12/cvrwqcb-pra279/TIMBER_NOIS_README.md`), which were committed as prepared and not loaded.

A California context layer would need:
1. A separate table, for example `staging.context_layers` or `public.context_thp`, keyed by `record_id`, with a `record_type` that marks planned or permitted operations, and polygon or centroid geometry.
2. No foreign keys or views connecting it to `public.applications`, `map_agg` or `map_totals`, so it cannot change application totals.
3. A separate map layer, off by default, with its own legend text such as "Approved timber harvest plans (not spray records)".
4. A refresh path from the service above, deduplicated by `GlobalID` or `(layer, OBJECTID)`.

## Green Diamond Resource Company plans, 2015-2026 (layer 0)
Counted as distinct `HD_NUM` where `TIMBEROWNR` names Green Diamond, leaving out 1 plan whose polygons are all `Withdrawn` (`1-22-00061-DEL`).

| County | Plans | GIS acres |
|---|---|---|
| Humboldt | 347 | 71,071.5 |
| Del Norte | 136 | 28,127.9 |
| Mendocino | 2 | 987.4 |
| **Total** | **485** | **100,186.8** |

By year: 2015: 52; 2016: 60; 2017: 45; 2018: 48; 2019: 30; 2020: 41; 2021: 35; 2022: 31; 2023: 44; 2024: 43; 2025: 43; 2026: 13.

By county and year (2015 to 2026):
- HUM: 40, 42, 36, 32, 18, 31, 22, 22, 33, 30, 31, 10
- DEL: 10, 18, 9, 16, 12, 10, 13, 9, 11, 13, 12, 3
- MEN: 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

This matches the earlier unverified check of 485 plans, 347 in Humboldt and 136 in Del Norte. The 2 Mendocino plans (`1-15-029-MEN`, `1-15-106-MEN`, both 2015) make up the difference between 485 and 347 + 136.

Timber-owner name variants matched: `Green Diamond Resource Co`, `Green Diamond Resource Co, Barnum Timber Co`, `City of Arcata, Green Diamond Resource Co`, `Green Diamond Resource Co Klamath Division`, `Grreen Diamond Resource Co`, `Green Diamond Resources Co`, `Green Diamond resource Co`, `Grenn Diamond Resouce Co`.

Other counts, depending on the rule:
- Include the withdrawn plan: 486.
- Match `LANDOWNER` instead: 485 including the withdrawn plan, or 484 without it (346 HUM, 136 DEL, 2 MEN).
- Match either owner field: 488 including the withdrawn plan, or 487 without it.

Landowner-only spellings seen: `Green Diamond Resouce Co`, `Green Diamond Rescource Co`, `Green Diamond Resouce co`, `Green Diamond Resource Co Korbel Division`, `Green Siamond Resource Co`. `Simpson Resource Co` is not counted. It does not appear on 2015-2026 plans.
