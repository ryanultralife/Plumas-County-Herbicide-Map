# Rhode Island and Connecticut: Application-Data Harvest (Document-Only, Nothing Staged)

This pass went deeper than the earlier checks in `../ri-newport-water-pesticides/`, `../ct-deep-pesticide-permits/` and the PR #268 audit. Those found no new RI or CT application data. This pass also found **no new public application dataset** for either state. Nothing was staged. RI `staging.state_records` stays at 31 rows and CT stays at 45.

## Federal sources
- **USFS FACTS** (EDW Activity Facts Common Attributes): RI and CT have no FACTS rows of any method.
- **DOI NIFC Integrated Interagency Fuels Treatments**: RI has 1 herbicide treatment, already staged as `ri_doi_fuels_chemical`. CT has none.
- **BLM treatments:** none for RI or CT.
- **USDA Forest Service spongy moth (STS) archive:** no RI or CT records.

## Rhode Island
- RI Forest Health Works Project points (3,188 points, 461 with `Treatment_` = y): the layer metadata describes rapid inventories of invasive plants. This is an **inventory, not applications**. Not staged.
- RI aquatic invasive species layers show where species are present, not treatments (see PR #268).
- Newport water pesticide data is WQP monitoring: **monitoring results, not applications** (see `../ri-newport-water-pesticides/`).
- RI DEM aquatic and aerial treatments (8) and mosquito larvicide (22) were already staged. No further RI DEM application dataset was found.
- `data.ri.gov` is not a Socrata domain ("Domain not found").

## Connecticut
- **CT DEEP aquatic pesticide permits:** no statewide public dataset was found (see `../ct-deep-pesticide-permits/`). The CT DPH page describes the PAMS aquatic pesticide permit database (records since 1995, about 550 permit applications a year), but no public download was found. These would be **permits, not applications**.
- CT DEEP `Aquatic_Pesticide_Review_Waterbody` is a review layer for 78 lakes, **not permits and not applications**.
- Old Saybrook phragmites web map (ArcGIS item `66c6cc676c824c0bbb342a69b7dd48d8`): 7 sites with "Treated 2011" = Yes, type "Spray/Mow", company CT DEEP. It is unclear whether a site was sprayed or mowed, so it is documented and **not staged**.
- CT DOT maintenance districts layer: district boundaries only, no treatment records.
- `data.ct.gov` searches returned no pesticide application dataset.

## Staging status
Document-only. 0 rows staged for RI or CT.
