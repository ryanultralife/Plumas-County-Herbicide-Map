# New Jersey: Monmouth County Adult Mosquito Control Events, 2023-2025 (Staged)

## Source
- **Publisher:** Monmouth County, NJ GIS, tables published for the county health department annual-report story maps.
- **Table:** `Adult_Mosquito_Control_Events`: https://services1.arcgis.com/PsDtSYIjNsyfjwcX/arcgis/rest/services/Tabular_Mosquito_Tick/FeatureServer/0
- **Type:** pesticide **application** events (adult mosquito control), recorded by municipality.

## Contents
- `nj-monmouth-county-adult-mosquito-control-events.csv`: 21 rows. SHA256 `709e2e668db1700d118ec5ac16d4ada0fd6477443b593b6cce08721a92588a0c`.
- Years: 2023-2025. Acres treated: 2023 614.4; 2024 2,407.88; 2025 2,030 (5,052.3 total).
- Products: Duet (15), Zenivex E4 RTU (6), with product gallons in `raw_props`.
- **Location:** the events have no coordinates. `lat`/`lon` is the representative point of the named municipality polygon(s) from the county municipality layer, so locations are **approximate** (municipality level). The 2024 record "FREEHOLD" does not say township or borough, so it is mapped to Freehold Township and Borough combined.
- `helicopter` is null because the application method (ground or aerial) is not stated.
- The 2024 acres equal the 2024 `Aerial_Larvicide_Acres` municipality totals (2,407.88), so those municipality summaries are **not** staged separately, to avoid double counting.

## Related Monmouth layers checked but not staged
- Catch-basin treatment by municipality, 2024: the municipality sum (2,009) does not match the narrative total (2,498), and one Middletown polygon is duplicated. Not staged.
- 2025 aerial treatment acres by municipality (5,270 acres): how this relates to the 2025 adult events (2,030 acres) is unclear. Not staged.
- County `Mosquito_Pesticides_Used`, 2023: county-level product totals, not application records. Not staged.

## Staging
- `staging.sources`: `nj_monmouth_county_adult_mosquito_control_events` (21 rows).
- `staging.state_records`: 21 rows.
