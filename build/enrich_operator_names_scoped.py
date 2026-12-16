#!/usr/bin/env python3
"""
County-scoped operator-name load: the low-IO path for county permit rosters.

enrich_operator_names.py --only incoming_local runs "select distinct owner from
public.applications" over the whole table (a sequential scan of the full heap, with
statement_timeout=0) and re-reads every roster under data/incoming. This script does
the same name matching for only the roster files you name, one county per statement,
using the existing ix_app_county index, with a statement timeout:

  * permit rule unchanged: upper(right(owner,7)) = 7-character permit (norm_perm)
  * --six-digit COUNTY also matches 6-digit roster permits to 10-character owner ids
    (county code + 2-digit year + permit). Check the PUR owner-id format for that
    county first; ids that also appear inside 11-character owner ids are skipped as
    ambiguous.
  * roster ids of any other length are skipped and counted
  * new operator ids are inserted; an existing name is only replaced when the roster is
    the permit's home county (permit's first 2 digits = the county's CDPR code)
  * --withhold P1,P2 never loads those permits
  * --dry-run prints what would change and writes nothing
  * --coverage re-counts data/operator_coverage.json for the touched counties only

Usage:
  DBURL=... python build/enrich_operator_names_scoped.py data/incoming/2026-12/humboldt-2019-2027.csv [...]
        [--dry-run] [--coverage] [--six-digit Mendocino] [--withhold 2300758,2300482] [--timeout 120s]
"""
import os, sys, csv, re, json, subprocess, datetime, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("eon", os.path.join(ROOT, "build", "enrich_operator_names.py"))
eon = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(eon)

COUNTIES = ["Alameda","Alpine","Amador","Butte","Calaveras","Colusa","Contra Costa","Del Norte","El Dorado",
  "Fresno","Glenn","Humboldt","Imperial","Inyo","Kern","Kings","Lake","Lassen","Los Angeles","Madera","Marin",
  "Mariposa","Mendocino","Merced","Modoc","Mono","Monterey","Napa","Nevada","Orange","Placer","Plumas",
  "Riverside","Sacramento","San Benito","San Bernardino","San Diego","San Francisco","San Joaquin",
  "San Luis Obispo","San Mateo","Santa Barbara","Santa Clara","Santa Cruz","Shasta","Sierra","Siskiyou",
  "Solano","Sonoma","Stanislaus","Sutter","Tehama","Trinity","Tulare","Tuolumne","Ventura","Yolo","Yuba"]
CODE = {c: "%02d" % (i + 1) for i, c in enumerate(COUNTIES)}   # CDPR county codes (alphabetical 01-58)

def q(s):
    return "null" if s is None else "'" + str(s).replace("'", "''") + "'"

def arg(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) else default
    return default

def psql(dburl, sql):
    r = subprocess.run(["psql", dburl, "-v", "ON_ERROR_STOP=1", "-tA", "-c", sql], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr.strip())
    return r.stdout.strip()

def read_roster(path, six_counties, withhold):
    stem = os.path.basename(path).rsplit(".", 1)[0]
    perms, skipped = {}, {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            raw = re.sub(r"[^0-9A-Za-z]", "", row.get("operator_id") or "").upper()
            cty = (row.get("county") or "").strip()
            nm, ag = eon.clean_name(row.get("name")), eon.clean_name(row.get("agent"))
            if not nm or raw in withhold:
                skipped["no_name_or_withheld"] = skipped.get("no_name_or_withheld", 0) + 1; continue
            if ag and eon._namekey(ag) == eon._namekey(nm):
                ag = None
            if len(raw) == 7:
                p, plen = eon.norm_perm(raw), 7
            elif len(raw) == 6 and cty in six_counties:
                p, plen = raw, 6
            else:
                skipped["len_%d" % len(raw)] = skipped.get("len_%d" % len(raw), 0) + 1; continue
            home = 1 if CODE.get(cty) == p[:2] else 0
            perms.setdefault((cty, p), (nm, cty, "cac-" + stem, ag, home, plen))
    return perms, skipped

def county_sql(county, perms, write):
    vals = ",\n".join("(%s,%s,%s,%s,%s,%d,%d)" % (q(p), q(v[0]), q(v[1]), q(v[2]), q(v[3]), v[4], v[5])
                      for (c, p), v in perms.items() if c == county)
    cc = q(CODE.get(county, "00"))
    head = f"""with p(permnum,name,county,source,agent,home,plen) as (values {vals}),
o as (select distinct owner from public.applications
      where county={q(county)} and owner is not null and length(owner)>=7 and owner ~ '[0-9]'),
amb as (select distinct substr(owner,5,6) id from o where length(owner)=11),
m as (select distinct on (o.owner) o.owner, p.* from o join p
        on (p.plen=7 and upper(right(o.owner,7))=p.permnum)
        or (p.plen=6 and length(o.owner)=10 and right(o.owner,6)=p.permnum and left(o.owner,2)={cc}
            and p.permnum not in (select id from amb))
      order by o.owner, p.plen desc),
j as (select m.*, n.operator_id ex_id, n.name ex_name from m left join public.operator_names n on n.operator_id=m.owner)"""
    if not write:
        return head + """
select json_build_object('owners_in_county',(select count(*) from o),'matched',count(*),
  'would_insert',count(*) filter (where ex_id is null),
  'would_update',count(*) filter (where ex_id is not null and home=1 and ex_name is distinct from name)) from j"""
    return head + """,
ins as (insert into public.operator_names (operator_id, name, entity_type, source, county, updated, agent)
  select owner, name, null, source, county, current_date::text, agent from j
  where ex_id is null or (home=1 and ex_name is distinct from name)
  on conflict (operator_id) do update set name=excluded.name, source=excluded.source, county=excluded.county,
    updated=excluded.updated, agent=coalesce(excluded.agent, operator_names.agent)
  returning (xmax = 0) inserted)
select json_build_object('owners_in_county',(select count(*) from o),'matched',(select count(*) from j),
  'inserted',count(*) filter (where inserted),'updated',count(*) filter (where not inserted)) from ins"""

def coverage(dburl, counties, timeout):
    path = os.path.join(ROOT, "data", "operator_coverage.json")
    d = json.load(open(path, encoding="utf-8"))
    public = {"Plumas","Monterey","Kern","Stanislaus","San Joaquin","Riverside","Santa Barbara","Contra Costa",
              "Napa","San Diego","Santa Cruz","Colusa","Yolo","Fresno","Merced","Kings","Sutter"}  # as gen_operator_coverage.py
    for c in counties:
        out = psql(dburl, f"set statement_timeout='{timeout}'; select json_build_object('apps',count(*),'named',count(o.name)) "
                          f"from public.applications a left join public.operator_names o on o.operator_id=a.owner "
                          f"where a.lat is not null and a.county={q(c)}")
        v = json.loads(out.splitlines()[-1])
        e = d["counties"].setdefault(c, {"region": ""})
        pct = round(100.0 * v["named"] / v["apps"], 1) if v["apps"] else 0
        e.update(apps=v["apps"], named=v["named"], pct=pct,
                 access="download" if (c in public and pct >= 20) else "request")
        print(f"  coverage {c}: {v['named']:,} of {v['apps']:,} ({pct}%)")
    ta = sum(e["apps"] for e in d["counties"].values()); tn = sum(e["named"] for e in d["counties"].values())
    d["generated"] = datetime.date.today().isoformat()
    d["statewide"].update(apps=ta, named=tn, pct=round(100.0 * tn / ta, 1) if ta else 0,
                          public_counties=sorted(c for c, e in d["counties"].items() if e["access"] == "download"))
    json.dump(d, open(path, "w", encoding="utf-8"), indent=1)
    print(f"  statewide {d['statewide']['pct']}% ({tn:,} of {ta:,})")

def main():
    dburl = os.environ.get("DBURL")
    if not dburl:
        sys.exit("Set DBURL in the environment.")
    files = [a for a in sys.argv[1:] if a.endswith(".csv")]
    if not files:
        sys.exit(__doc__)
    dry, timeout = "--dry-run" in sys.argv, arg("--timeout", "120s")
    six = set(x.strip() for x in (arg("--six-digit", "") or "").split(",") if x.strip())
    withhold = set(x.strip() for x in (arg("--withhold", "") or "").split(",") if x.strip())
    perms = {}
    for path in files:
        p, sk = read_roster(path, six, withhold)
        print(f"{os.path.basename(path)}: {len(p):,} permits" + (f", skipped {sk}" if sk else ""))
        for k, v in p.items():
            perms.setdefault(k, v)
    counties = sorted({c for c, _ in perms})
    for c in counties:
        out = psql(dburl, f"set statement_timeout='{timeout}';\n" + county_sql(c, perms, not dry))
        print(f"  {c}: {out.splitlines()[-1]}")
    if "--coverage" in sys.argv and not dry:
        coverage(dburl, counties, timeout)

if __name__ == "__main__":
    main()
