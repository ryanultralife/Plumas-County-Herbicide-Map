#!/usr/bin/env python3
"""Turn a normalized applications CSV into compact SQL batches (< 1.9 MB each) for loading
through the Supabase SQL connector when no direct DB connection is available.

Dictionaries (products, active ingredients, section centroids, counties/regions, land types,
methods) go into public._ld_dict / public._ld_sec first; each row then becomes one short
tab-separated line in public._ld_stage. finalize.sql rebuilds full rows from the
dictionaries and inserts them ON CONFLICT (app_id) DO NOTHING.

Usage: python gen_sql_batches.py <applications.csv> <outdir> <tag>
"""
import csv, os, sys
src, outdir, tag = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
LIMIT = 1_900_000
dicts = {k: {} for k in "pacrlmuspd"}   # p product, a AI, c county|region, l land, m method, u url, s source, d pulled
secs = {}
def did(k, v):
    v = v or ""
    d = dicts[k]
    if v not in d:
        d[v] = len(d)
    return d[v]
def clean(s):
    return (s or "").replace("\t", " ").replace("\n", " ").replace("\r", " ").replace("\\", "/")
lines = []
with open(src, encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        si = ""
        if r["lat"]:
            key = (r["lat"], r["lon"])
            if key not in secs:
                secs[key] = len(secs)
            si = str(secs[key])
        lines.append("\t".join([
            clean(r["app_id"]), str(did("s", r["source"])), str(did("c", r["county"] + "|" + r["region"])),
            r["date"] or "", r["year"], si, clean(r["owner"]), str(did("p", clean(r["product"]))),
            str(did("a", clean(r["active_ingredient"]))), r["amount"] or "", r["unit"] or "",
            str(did("m", r["method"])), clean(r["activity"]), str(did("l", r["land_type"])), r["acres"] or "",
            str(did("u", r["url"])), str(did("d", r["pulled"]))]))
def q(s):
    return "$q$" + s + "$q$"
files = []
def emit(name, sql):
    p = os.path.join(outdir, name); open(p, "w", encoding="utf-8").write(sql); files.append(p)
# dictionaries
dl = [f"{k}\t{i}\t{clean(v)}" for k, d in dicts.items() for v, i in d.items()]
emit(f"{tag}_00_dict.sql", "insert into public._ld_dict (kind,id,val) select f[1], f[2]::int, nullif(f[3],'') from "
     "(select string_to_array(l, E'\\t') f from regexp_split_to_table(" + q("\n".join(dl)) + ", E'\\n') l) t;")
sl = [f"{i}\t{a}\t{b}" for (a, b), i in secs.items()]
chunk, n, part = [], 0, 0
def flush_sec():
    global chunk, n, part
    if chunk:
        emit(f"{tag}_01_sec_{part:03d}.sql", "insert into public._ld_sec (id,lat,lon) select f[1]::int, f[2]::float8, f[3]::float8 from "
             "(select string_to_array(l, E'\\t') f from regexp_split_to_table(" + q("\n".join(chunk)) + ", E'\\n') l) t;")
        part += 1; chunk, n = [], 0
for l in sl:
    chunk.append(l); n += len(l) + 1
    if n > LIMIT: flush_sec()
flush_sec()
HEAD = ("insert into public._ld_stage select f[1],f[2]::int,f[3]::int,nullif(f[4],''),f[5]::int,nullif(f[6],'')::int,nullif(f[7],''),"
        "f[8]::int,f[9]::int,nullif(f[10],'')::float8,nullif(f[11],''),f[12]::int,nullif(f[13],''),f[14]::int,nullif(f[15],'')::float8,f[16]::int,f[17]::int from "
        "(select string_to_array(l, E'\\t') f from regexp_split_to_table(")
chunk, n, part = [], 0, 0
def flush():
    global chunk, n, part
    if chunk:
        emit(f"{tag}_02_rows_{part:04d}.sql", HEAD + q("\n".join(chunk)) + ", E'\\n') l) t;")
        part += 1; chunk, n = [], 0
for l in lines:
    chunk.append(l); n += len(l) + 1
    if n > LIMIT: flush()
flush()
print("rows", len(lines), "sections", len(secs), "files", len(files), "row batches", part,
      "MB", round(sum(os.path.getsize(p) for p in files) / 1e6, 1))
