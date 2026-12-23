# Pennsylvania DEP Permitted Pesticide Treatment Areas (eMapPA Layer 289) & PDA ROW Check

## PA DEP Dataset (Harvested & Staged)
- **Dataset:** Pennsylvania Department of Environmental Protection — eMapPA `Pesticide Treatment Area` (MapServer Layer 289)
- **Source URL:** `https://gis.dep.pa.gov/depgisprd/rest/services/emappa/eMapPA_External/MapServer/289`
- **License / Terms:** Public government GIS data (Commonwealth of Pennsylvania, PA DEP)
- **Raw features retrieved:** 8,050 point features (multiple `CLIENT_RELATIONSHIP` rows per site)
- **Deduplicated unique permitted treatment areas (by `SUB_FACILITY_ID`):** **4,585 rows** (**4,563** with valid Pennsylvania WGS84 coordinates; **22** without valid PA coordinates)
- **Program breakdown:**
  - PA DEP Chapter 91 / Pesticide Treatment Area: 4,399
  - NPDES Individual Pesticide Permit: 92
  - PA DEP Pesticide Treatment Area (ROW/Utility): 58
  - NPDES PAG-15 Pesticide General Permit: 36
- **Sub-facility status:** ACTIVE (4,526), INACTIVE (53), Unavailable (6)
- **Privacy scrubbing:** Strict institutional allowlist applied. All **2,221** private individuals and personal/family trusts are withheld as `Private individual (withheld)`, their site labels are generalized to `<County> County private treatment area (withheld)`, and street addresses are stripped from all site labels. Zero personal names, emails, phone numbers, or street addresses appear in the CSV or staged rows.
- **SHA256 (raw ArcGIS JSON features stream):** `42cf12361edff74fe1d451b188020d0e1e61611b63424a5045b4586c95f500b8`
- **SHA256 (`pa-dep-pesticide-treatment-areas.csv`):** `d3e743f5b4e391bce0f934306513e5aa755adeb90e60eae8b04086eb212978a6`

## PA Department of Agriculture (PDA) Right-of-Way Pesticide Permit Check
- **Status:** **Not found.** `data.pa.gov` contains only one pesticide dataset (`m9jv-zv4k`, Pesticide Product Registration Current Weekly Statewide Agriculture — product registrations, not permits or applications). PDA's PaPlants portal provides individual license/business lookup only and publishes no downloadable public right-of-way pesticide permit dataset.

## Staging & State Map Update
- **Staged in `staging.state_records`:** 4,585 rows (`source_key = 'pa_dep_pesticide_treatment_areas'`), registered in `staging.sources`.
- **Pennsylvania `staging.state_records` total:** 2,876 → **7,461 rows** (5 sources).
- **Updated state page & map:** `states/maps/pa.png` (1540×946 RGBA) and `states/pennsylvania/index.html`.
