# New Jersey: Mercer County Mosquito Control Adulticide Treatments, 2022 (Staged)

## Source
- **Publisher:** Mercer County, NJ (Mosquito Control), ArcGIS Online organization.
- **Service:** `Adulticide_Zones`: https://services2.arcgis.com/VhIw2Us69kT1MDLQ/arcgis/rest/services/service_d41405cf20db486fb7025c750f41787c/FeatureServer
  - Layer: 275 adulticide spray-zone polygons.
  - Related table `treat_repeat`: 328 treatment records, joined to zones by `parentglobalid`.
- **Type:** pesticide **application** records (adult mosquito control, ground ULV spray zones).

## Contents
- `nj-mercer-county-mosquito-adulticide-2022.csv`: 328 rows, one per treatment record. SHA256 `e6f0e770bff14c49a52fc205ac5b1825b8938a2b32ee10501a111e5e01dae25e`.
- Treatment dates (local): 2022-06-14 to 2022-10-07.
- 268 zones were treated: 218 once and 50 more than once. The 7 zones with no treatment record are **not** staged.
- Products as recorded: Zenivex 159, Duet 85, Anvil 84.
- `acres` = zone `Area` as recorded. The layer does not state the unit; the values are consistent with acres (6,133.1 total, counted once per treatment, so a zone treated more than once is counted each time).
- `lat`/`lon` = representative point of the treated zone polygon (328 of 328 geolocated).
- `helicopter` = false (ground adulticide zones).
- Township codes are decoded to municipality names with the layer's coded-value domain. 59 treatments have no township recorded.

## Privacy
The treatment and zone name fields hold street addresses, and the inspector list holds staff usernames. Those fields are dropped, along with comments and the creator/editor fields. Only agency-level operator ("Mercer County Mosquito Control"), product, date, municipality and zone geometry are kept.

## Staging
- `staging.sources`: `nj_mercer_county_mosquito_adulticide_2022` (328 rows).
- `staging.state_records`: 328 rows.
