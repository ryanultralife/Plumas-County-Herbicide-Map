-- Operator names from the San Luis Obispo County permit roster
-- (data/incoming/2026-12/san-luis-obispo-2021-2026.csv, one row per permit, personal contact
-- fields already removed). Same join as build/enrich_operator_names.py: a PUR GROWER_ID's last
-- 7 characters are the county permit number. Insert-only: an operator ID that already has a
-- name keeps it.
--
-- 1) stage the roster: public._ld_slo (permnum text primary key, name text, entity_type text),
--    permnum normalized like norm_perm() (digits/letters only, last 7, zero-padded); the
--    one placeholder record with a 1-character permit number is skipped.
-- 2) match and insert:
create table public._ld_slo_match as
select a.owner, a.county, a.n, s.permnum, s.name slo_name, o.name cur_name, o.source cur_source
from (select owner, max(county) county, count(*) n from public.applications
      where owner is not null and length(owner) >= 7 and owner ~ '[0-9]'
        and upper(right(owner,7)) in (select permnum from public._ld_slo)
      group by owner) a
join public._ld_slo s on s.permnum = upper(right(a.owner,7))
left join public.operator_names o on o.operator_id = a.owner;

insert into public.operator_names (operator_id, name, entity_type, source, county, updated, agent)
select m.owner, m.slo_name, null, 'cac-slo-2021-2026', 'San Luis Obispo', current_date::text, null
from public._ld_slo_match m where m.cur_name is null
on conflict (operator_id) do nothing;
