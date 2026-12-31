-- Undo state_page_registration.sql before removing the sources.
-- None of these sources was registered for the interactive pages beforehand.
-- NOT RUN. NOT TEST-RUN.
BEGIN;
SET LOCAL lock_timeout = '10s';
SET LOCAL statement_timeout = '180s';

DELETE FROM staging.state_page_sources
WHERE source_key IN (
  'co_arapahoe_county_open_spaces_pesticide_applications_2025_2026',
  'nc_durham_county_mosquito_applications_2025',
  'nc_durham_county_ulv_summary_2025',
  'il_mason_county_highway_herbicide_applications_2026',
  'wi_iowa_county_highway_herbicide_applications_2024_2026',
  'ct_west_hartford_town_pesticide_annual_totals_2020_2025',
  'pa_lancaster_county_park_facility_spray_records_2025',
  'pa_lancaster_county_park_facility_spray_records_2024',
  'pa_lancaster_county_park_facility_spray_records_2023',
  'nm_albuquerque_park_management_pesticide_applications_2025',
  'nm_albuquerque_park_management_pesticide_applications_2024',
  'il_calhoun_county_herbicide_spot_treatments_2026',
  'il_calhoun_county_herbicide_annual_totals_2026',
  'vt_barre_city_pesticide_applications_2023_2026',
  'il_lasalle_county_guardrail_herbicide_2020'
);

SELECT staging.build_state_page('CO');
SELECT staging.build_state_page('CT');
SELECT staging.build_state_page('IL');
SELECT staging.build_state_page('NC');
SELECT staging.build_state_page('WI');
SELECT staging.build_state_page('NM');
SELECT staging.build_state_page('PA');
SELECT staging.build_state_page('VT');

COMMIT;
