#!/usr/bin/env python3
"""Write SQL batches that load the Madera rows.

Run normalize_madera_ag.py first. 2026 rows are inserted into
public.applications as cpra-madera-ag, skipping any app_id already present.
Late-filed pre-2026 rows replace this batch's own rows in
staging.pending_applications (defined in ../nevada-ag-2026-12-29/staging.sql).
The last batch adds operator names already on file for the same permit.

No existing row is changed and no aggregate is refreshed.

Usage: python3 load_records.py <outdir>
"""
import csv, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT / "data" / "raw" / "county-pur" / "madera"
REQUEST = "ca-madera-ag-pesticide-use-roster"
BATCH = "madera-ag-2026-12-29"
HOLD = "awaiting_statewide_repair"
PULLED = "2026-12-29"
LIMIT = 1_500_000
COMMON = {"region": "san-joaquin-valley", "county": "Madera", "unit": "lbs", "status": "completed"}
APP = [("app_id", "text"), ("date", "text"), ("year", "integer"), ("lat", "float8"), ("lon", "float8"),
       ("land_type", "text"), ("owner", "text"), ("product", "text"), ("active_ingredient", "text"),
       ("amount", "float8"), ("method", "text"), ("activity", "text"), ("project", "text"),
       ("acres", "float8"), ("loc_quality", "text")]
EXTRA = [("reg_no", "text"), ("product_qty", "float8"), ("product_unit", "text"), ("plss", "text"),
         ("source_status", "text")]
DETAIL = [("file", "text"), ("source_row", "integer"), ("filed", "text"), ("rate_basis", "text")]


def clean(v):
    v = v.replace("\t", " ").replace("\n", " ").replace("\r", " ")
    if "$q$" in v:
        raise SystemExit("quote marker in value")
    return v


def statement(table, const, fields, detail, lines, conflict=""):
    allf = fields + detail
    f = {c: f"nullif(f[{i}], '')::{t}" for i, (c, t) in enumerate(allf, 1)}
    names = list(const) + [c for c, _ in fields]
    vals = [f"'{v}'" for v in const.values()] + [f[c] for c, _ in fields]
    if detail:
        names.append("details")
        vals.append("jsonb_strip_nulls(jsonb_build_object(" + ", ".join(f"'{c}', {f[c]}" for c, _ in detail) + "))")
    return (f"insert into {table} ({', '.join(names)})\nselect {', '.join(vals)}\n"
            "from (select string_to_array(l, E'\\t') f from regexp_split_to_table($q$"
            + "\n".join(lines) + "$q$, E'\\n') l) t" + conflict + ";\n")


def batches(name, table, const, fields, detail, check, conflict=""):
    lines, size = [], 0
    with (RAW / name).open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            for c in ("source", *COMMON):
                assert r[c] == const[c], c
            assert check(r), r["app_id"]
            line = "\t".join(clean(r[c]) for c, _ in fields + detail)
            lines.append(line)
            size += len(line) + 1
            if size > LIMIT:
                yield statement(table, const, fields, detail, lines, conflict)
                lines, size = [], 0
    if lines:
        yield statement(table, const, fields, detail, lines, conflict)


NAMES = """-- Names for new 2026 permit ids, reused from the same permit's earlier ids in Madera.
-- Insert-only. A permit whose existing names disagree is skipped.
with known as (
  select upper(right(operator_id, 7)) perm, min(name) name, min(source) source, min(county) county,
         max(agent) agent, count(distinct name) nn
  from public.operator_names
  where operator_id like '20%' and length(operator_id) = 11
  group by 1
), fresh as (
  select distinct owner from public.applications
  where source = 'cpra-madera-ag' and owner ~ '^2026[0-9A-Za-z]{7}$'
)
insert into public.operator_names (operator_id, name, entity_type, source, county, updated, agent)
select f.owner, k.name, null, k.source, k.county, current_date::text, k.agent
from fresh f join known k on k.perm = upper(right(f.owner, 7)) and k.nn = 1
on conflict (operator_id) do nothing;
"""


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    parts = list(batches("madera-inserted-rows.csv", "public.applications",
                         {"source": "cpra-madera-ag", **COMMON, "pulled": PULLED}, APP, [],
                         lambda r: r["year"] == "2026", "\non conflict (app_id) do nothing"))
    parts.append(f"delete from staging.pending_applications where batch = '{BATCH}';\n")
    parts += batches("madera-pending-rows.csv", "staging.pending_applications",
                     {"request_id": REQUEST, "batch": BATCH, "action": "insert", "hold_reason": HOLD,
                      "source": "cpra-madera-ag-late-filed", **COMMON}, APP + EXTRA, DETAIL,
                     lambda r: r["year"] < "2026")
    parts.append(NAMES)
    for i, sql in enumerate(parts):
        (out / f"madera_{i:03d}.sql").write_text(sql, encoding="utf-8")


if __name__ == "__main__":
    main()
