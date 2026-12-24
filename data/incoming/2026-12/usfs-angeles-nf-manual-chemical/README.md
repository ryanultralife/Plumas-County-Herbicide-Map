# Angeles National Forest: Completed Manual Chemical Treatments Not in public.applications (CSV only, not loaded)

- **Source:** USDA Forest Service EDW FACTS Common Attributes, https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0
- **Filter:** `state_abbr = 'CA' AND admin_forest = '01'` (Angeles NF), methods containing "Chemical", completed (`fiscal_year_completed` not null).
- **Comparison:** `public.applications` has 1,358 Los Angeles County rows with source `facts` (1,338 completed, 20 planned). Every one of them matches a FACTS objectid returned by the service.
- **Result:** 73 completed service rows are not in `public.applications`. All 73 have method **Manual Chemical**: FY2007 1, FY2008 13, FY2010 9, FY2011 13, FY2013 1, FY2024 21, FY2025 13, FY2026 2. Activities: Tree Release and Weed 34; Disease Control 32; Invasives - Pesticide Application 5; Site Preparation for Planting - Chemical 2. 3,661.3 acres. 53 geolocated; 19 have no coordinates and 1 has a coordinate outside Southern California (45.193, -118.01), set to null.
- Planned rows with no completion year (including planned Manual Chemical and Aerial Chemical rows) are not included.
- `record_id` uses the `facts:<objectid>` form used by `public.applications`.
- **Status:** California data. **Not loaded** into `public.*` or staging. Whether to add these rows to the California map is a separate decision.
- SHA256 of the CSV: `dc7e41ab65989b9aa6d3c28fecf81fc4dfd46b96dc19cee3f073d3d489b52068`.
- Free-text remarks were not requested. No personal data.
