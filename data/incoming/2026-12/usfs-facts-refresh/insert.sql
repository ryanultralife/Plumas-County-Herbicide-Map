-- Stage the pulled CSV into public._ld_facts (same columns as public.applications), then:
insert into public.applications
select s.* from public._ld_facts s
on conflict (app_id) do nothing;
drop table public._ld_facts;
