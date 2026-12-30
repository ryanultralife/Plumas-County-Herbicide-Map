-- Adds a location correction to the held-back application queue.
-- The table is defined in ../nevada-ag-2026-12-29/staging.sql.

alter table staging.pending_applications drop constraint if exists pending_applications_action_check;
alter table staging.pending_applications add constraint pending_applications_action_check
  check (action in ('insert', 'replace_product', 'correct_location'));
