-- Load prepared City of Redding January and February 2026 monthly lines
-- into public.applications after the statewide centroid repair is finished.
-- Do not run while that repair is paused.
-- Idempotent: an app_id already present is left unchanged.
-- Does not refresh map_agg, juris_agg or app_samples.

insert into public.applications (
  app_id, source, region, date, year, lat, lon, county, land_type, owner,
  product, active_ingredient, amount, unit, method, activity, project, status,
  acres, loc_quality
)
select
  app_id, source, region, date, year, lat, lon, county, land_type, owner,
  product, active_ingredient, amount, unit, method, activity, project, status,
  acres, loc_quality
from staging.prepared_ca_applications
where request_id = 'city-of-redding-pca'
  and disposition = 'new_not_in_pur_or_earlier_load'
on conflict (app_id) do nothing;
