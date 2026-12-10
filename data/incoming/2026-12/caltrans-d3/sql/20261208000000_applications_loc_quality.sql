-- NOT YET APPLIED. Adds the per-row location-confidence flag used to draw approximate map points.
--
-- loc_quality: how trustworthy the row's lat/lon is as a place.
--   null                 ordinary row: the point is the reported PLSS section centre (or a precise point)
--   'approx-...'         a derived point that is still a fair stand-in for the work (informational)
--   'low-...'            the point stands for a long stretch (e.g. roadside work placed at the midpoint of a
--                        highway postmile range over 5 miles, or of ends on different postmile prefixes).
--                        map_agg.n_approx counts these rows and the map draws such cells as "location approximate".
-- Metadata-only change (nullable, no default): no table rewrite, brief lock. Existing rows stay null.
alter table public.applications add column if not exists loc_quality text;
comment on column public.applications.loc_quality is
  'Location confidence of lat/lon. null = ordinary. Values starting low- mark points that stand for a long stretch; shown as location approximate on the map (map_agg.n_approx).';
