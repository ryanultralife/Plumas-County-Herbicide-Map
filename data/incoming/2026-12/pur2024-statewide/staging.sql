-- staging tables for connector-based loads (dropped by finalize)
drop table if exists public._ld_dict, public._ld_sec, public._ld_stage;
create table public._ld_dict (kind text, id int, val text, primary key (kind, id));
create table public._ld_sec (id int primary key, lat float8, lon float8);
create table public._ld_stage (app_id text, src int, cr int, date text, year int, sec int, owner text,
  prod int, ai int, amount float8, unit text, meth int, activity text, land int, acres float8, url int, pulled int);
revoke all on public._ld_dict, public._ld_sec, public._ld_stage from anon, authenticated;
