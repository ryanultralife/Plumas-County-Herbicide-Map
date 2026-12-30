#!/usr/bin/env python3
"""Write guarded SQL batches for the Sonoma rows. Nothing here runs against the database.

Run normalize_sonoma_ag.py and late_filed_sonoma.py first.
2026 rows go to public.applications as cpra-sonoma-ag. Late-filed 2020-2024 rows go to
staging.pending_applications as cpra-sonoma-ag-late-filed, batch sonoma-ag-2026-12-30.
Each insert is skipped when its app_id already exists. The first batch stops if the
source already has rows. No existing row is changed and no aggregate is refreshed.

The SQL carries owner ids (county, year and permit), so it is written outside git.

Usage: python3 make_load_sql.py <outdir>
"""
import csv, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT / "data" / "raw" / "county-pur" / "sonoma"
REQUEST = "ca-sonoma-ag-pesticide-use-roster"
BATCH = "sonoma-ag-2026-12-30"
HOLD = "awaiting_statewide_repair"
PULLED = "2026-12-30"
LIMIT = 1_500_000
COMMON = {"region": "bay-area", "county": "Sonoma", "unit": "lbs", "status": "completed"}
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
        for r in csv.DictReader(fh, delimiter="\t"):
            for c in ("source", *COMMON):
                assert r[c] == const[c], c
            assert check(r), r["app_id"]
            assert r["owner"], r["app_id"]
            assert r["amount"] == "" or r["active_ingredient"], f"pounds without ingredient: {r['app_id']}"
            line = "\t".join(clean(r[c]) for c, _ in fields + detail)
            lines.append(line)
            size += len(line) + 1
            if size > LIMIT:
                yield statement(table, const, fields, detail, lines, conflict)
                lines, size = [], 0
    if lines:
        yield statement(table, const, fields, detail, lines, conflict)


GUARD = """-- Guard: this source must be new. Stops the batch if any cpra-sonoma-ag row exists.
do $$
begin
  if exists (select 1 from public.applications where source = 'cpra-sonoma-ag') then
    raise exception 'cpra-sonoma-ag already has rows; stop and review';
  end if;
end $$;
"""

CHECKS = """-- Read-only checks after the insert. Expected values are in README.md.
select source, year, count(*) rows, round(sum(amount)::numeric, 2) lbs_ai,
       count(*) filter (where amount is null) rows_without_amount,
       count(*) filter (where loc_quality = 'section-centroid') section_centroid
from public.applications where source = 'cpra-sonoma-ag' group by 1, 2;
select batch, source, year, count(*) rows, round(sum(amount)::numeric, 2) lbs_ai
from staging.pending_applications where batch = 'sonoma-ag-2026-12-30' group by 1, 2, 3 order by 3;
"""

UNDO = """-- Undo for the Sonoma batch. Removes only rows this batch inserted.
-- Run only if the load must be reversed, and only before the map rebuild that picks these rows up.
begin;
delete from public.applications where source = 'cpra-sonoma-ag' and year = 2026;
delete from staging.pending_applications
 where batch = 'sonoma-ag-2026-12-30' and source = 'cpra-sonoma-ag-late-filed';
commit;
"""


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    parts = [GUARD]
    parts += list(batches("sonoma-load-input.tsv", "public.applications",
                          {"source": "cpra-sonoma-ag", **COMMON, "pulled": PULLED}, APP, [],
                          lambda r: r["year"] == "2026", "\non conflict (app_id) do nothing"))
    parts.append(f"delete from staging.pending_applications where batch = '{BATCH}' and source = 'cpra-sonoma-ag-late-filed';\n")
    parts += list(batches("sonoma-pending-input.tsv", "staging.pending_applications",
                          {"request_id": REQUEST, "batch": BATCH, "action": "insert", "hold_reason": HOLD,
                           "source": "cpra-sonoma-ag-late-filed", **COMMON}, APP + EXTRA, DETAIL,
                          lambda r: r["year"] < "2026"))
    for i, sql in enumerate(parts):
        (out / f"sonoma_{i:03d}.sql").write_text(sql, encoding="utf-8")
    (out / "sonoma_checks.sql").write_text(CHECKS, encoding="utf-8")
    (out / "sonoma_undo.sql").write_text(UNDO, encoding="utf-8")
    print(len(parts), "batch files")


if __name__ == "__main__":
    main()
