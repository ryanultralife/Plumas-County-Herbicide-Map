#!/usr/bin/env python3
"""Write guarded SQL for the Sonoma rows. Nothing here runs against the database.

Run normalize_sonoma_ag.py and late_filed_sonoma.py first.
Accepted 2026 rows go to public.applications as cpra-sonoma-ag.
2026 rows that are not accepted, and late-filed 2020-2024 rows, go to
staging.pending_applications in separate files.

Each load file is one transaction that stops if any of its rows already exist,
and checks its row count and pounds before committing. No existing row is
changed and no aggregate is refreshed.

The SQL carries owner ids (county, year and permit), so it is written outside git.

Usage: python3 make_load_sql.py <outdir>
"""
import csv, math, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT / "data" / "raw" / "county-pur" / "sonoma"
REQUEST = "ca-sonoma-ag-pesticide-use-roster"
BATCH = "sonoma-ag-2026-12-30"
PULLED = "2026-12-30"
LIMIT = 1_500_000
COMMON = {"region": "bay-area", "county": "Sonoma", "unit": "lbs", "status": "completed"}
MAIN = "cpra-sonoma-ag"
HELD = "cpra-sonoma-ag-held"
LATE = "cpra-sonoma-ag-late-filed"
APP = [("app_id", "text"), ("date", "text"), ("year", "integer"), ("lat", "float8"), ("lon", "float8"),
       ("land_type", "text"), ("owner", "text"), ("product", "text"), ("active_ingredient", "text"),
       ("amount", "float8"), ("method", "text"), ("activity", "text"), ("project", "text"),
       ("acres", "float8"), ("loc_quality", "text")]
EXTRA = [("reg_no", "text"), ("product_qty", "float8"), ("product_unit", "text"), ("plss", "text"),
         ("source_status", "text")]
DETAIL = [("file", "text"), ("source_row", "integer"), ("filed", "text"), ("rate_basis", "text"),
          ("amount_flag", "text")]
HOLD_REASONS = {
    "load_not_yet_accepted": "sonoma_2026_not_yet_accepted",
    "load_rejected_no_accepted_report": "sonoma_2026_rejected_no_accepted_report",
}
LOCK = "select pg_advisory_xact_lock(492026, 1230);\n"


def clean(v):
    v = v.replace("\t", " ").replace("\n", " ").replace("\r", " ")
    if "$q$" in v:
        raise SystemExit("quote marker in value")
    return v


def read(name):
    with (RAW / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def pounds(rows):
    return math.fsum(float(r["amount"]) for r in rows if r["amount"] != "")


def predicate(table, source, reason=None, year=None):
    p = [f"source = '{source}'"]
    if table == "staging.pending_applications":
        p.append(f"batch = '{BATCH}'")
    if reason:
        p.append(f"hold_reason = '{reason}'")
    if year is not None:
        p.append(f"year = {year}")
    return " and ".join(p)


def chunks(rows, fields):
    chunk, size = [], 0
    for r in rows:
        line = "\t".join(clean(r[c]) for c, _ in fields)
        chunk.append((r, line))
        size += len(line.encode("utf-8")) + 1
        if size > LIMIT:
            yield chunk
            chunk, size = [], 0
    if chunk:
        yield chunk


def insert_block(table, const, fields, detail, chunk, label):
    rows = [r for r, _ in chunk]
    allf = fields + detail
    f = {c: f"nullif(f[{i}], '')::{t}" for i, (c, t) in enumerate(allf, 1)}
    names = list(const) + [c for c, _ in fields]
    vals = [f"'{v}'" for v in const.values()] + [f[c] for c, _ in fields]
    if detail:
        names.append("details")
        vals.append("jsonb_strip_nulls(jsonb_build_object(" + ", ".join(f"'{c}', {f[c]}" for c, _ in detail) + "))")
    n = len(rows)
    total = pounds(rows)
    missing = sum(1 for r in rows if r["amount"] == "")
    where = predicate(table, const["source"], const.get("hold_reason"), 2026 if table == "public.applications" else None)
    payload = "\n".join(line for _, line in chunk)
    q = "$q$"
    return f"""-- {label}: {n} rows, {total:.2f} lb, {missing} rows without pounds.
create temporary table sonoma_batch (app_id text primary key, f text[]) on commit drop;
insert into sonoma_batch (app_id, f)
select split_part(l, E'\\t', 1), string_to_array(l, E'\\t')
from regexp_split_to_table({q}{payload}{q}, E'\\n') l;

do $guard$
begin
  if (select count(*) from sonoma_batch) <> {n} then
    raise exception '{label}: unexpected input row count';
  end if;
  if exists (select 1 from public.applications a join sonoma_batch b on b.app_id = a.app_id)
     or exists (select 1 from staging.pending_applications a join sonoma_batch b on b.app_id = a.app_id) then
    raise exception '{label}: already loaded or app_id conflict; nothing changed';
  end if;
end $guard$;

insert into {table} ({', '.join(names)})
select {', '.join(vals)}
from sonoma_batch;

do $guard$
declare n bigint; lb double precision; missing bigint;
begin
  select count(*), coalesce(sum(a.amount), 0), count(*) filter (where a.amount is null)
    into n, lb, missing
    from {table} a join sonoma_batch b on b.app_id = a.app_id
   where {' and '.join('a.' + x for x in where.split(' and '))};
  if n <> {n} or abs(lb - ({total:.6f})) > 0.001 or missing <> {missing} then
    raise exception '{label}: post-insert check failed (rows %, pounds %, without pounds %)', n, lb, missing;
  end if;
end $guard$;
drop table sonoma_batch;

"""


def transaction(title, body):
    return f"-- {title}\nbegin;\n{LOCK}\n{body}commit;\n"


def main():
    out = Path(sys.argv[1]).resolve()
    if out == ROOT or ROOT in out.parents:
        ignored = (ROOT / "data" / "raw").resolve()
        if ignored != out and ignored not in out.parents:
            raise SystemExit("write SQL containing owner ids outside the repository")
    out.mkdir(parents=True, exist_ok=True)

    accepted = read("sonoma-load-input.tsv")
    held = read("sonoma-held-input.tsv")
    late = read("sonoma-pending-input.tsv")
    for rows in (accepted, held, late):
        for r in rows:
            for c, v in COMMON.items():
                assert r[c] == v, (c, r["app_id"])
            assert r["source"] in (MAIN, LATE), r["app_id"]
            assert r["owner"], r["app_id"]
            assert r["amount"] == "" or r["active_ingredient"], f"pounds without ingredient: {r['app_id']}"
    for r in accepted:
        assert r["source"] == MAIN and r["year"] == "2026", r["app_id"]
        assert r["decision"] in ("load_accepted", "load_unsettled_repeat_commodity"), r["app_id"]
        assert r["source_status"] in ("ACC/DPR", "ACC/CTY"), r["app_id"]
    for r in held:
        assert r["source"] == MAIN and r["year"] == "2026" and r["decision"] in HOLD_REASONS, r["app_id"]
        assert not r["source_status"].startswith("ACC/"), r["app_id"]
        r.update(file="PURs 2026.xlsx", filed="")
    for r in late:
        assert r["source"] == LATE and r["year"] < "2026", r["app_id"]
        r["amount_flag"] = ""
    ids = [r["app_id"] for rows in (accepted, held, late) for r in rows]
    assert len(ids) == len(set(ids)), "duplicate app_id"
    assert len(accepted) == 64674, len(accepted)
    assert sum(r["decision"] == "load_not_yet_accepted" for r in held) == 984
    assert sum(r["decision"] == "load_rejected_no_accepted_report" for r in held) == 684
    assert len(late) == 429, len(late)

    files = {}
    groups = [("public.applications", predicate("public.applications", MAIN, year=2026), accepted, "accepted 2026")]
    for i, ch in enumerate(chunks(accepted, APP), 1):
        name = f"sonoma_main_{i:03d}.sql"
        files[name] = transaction(
            f"Sonoma 2026 accepted reports, main load file {i}.",
            insert_block("public.applications", {"source": MAIN, **COMMON, "pulled": PULLED},
                         APP, [], ch, name))

    held_files = [
        ("sonoma_2026_held.sql", "Sonoma 2026 reports held in staging.pending_applications; excluded from totals and the map.",
         [(HELD, reason, [r for r in held if r["decision"] == decision]) for decision, reason in HOLD_REASONS.items()]),
        ("sonoma_late_filed.sql", "Sonoma late-filed 2020-2024 reports, held in staging.",
         [(LATE, "awaiting_statewide_repair", late)]),
    ]
    for name, title, parts in held_files:
        body = ""
        for source, reason, rows in parts:
            where = predicate("staging.pending_applications", source, reason)
            groups.append(("staging.pending_applications", where, rows, reason if source == HELD else "late-filed 2020-2024"))
            body += f"""do $guard$
begin
  if exists (select 1 from staging.pending_applications where {where}) then
    raise exception '{reason}: already loaded; nothing changed';
  end if;
end $guard$;

"""
            const = {"request_id": REQUEST, "batch": BATCH, "action": "insert", "hold_reason": reason,
                     "source": source, **COMMON}
            for ch in chunks(rows, APP + EXTRA + DETAIL):
                body += insert_block("staging.pending_applications", const, APP + EXTRA, DETAIL, ch, reason)
        files[name] = transaction(title, body)

    check_body = ""
    queries = []
    for table, where, rows, label in groups:
        n, total = len(rows), pounds(rows)
        missing = sum(1 for r in rows if r["amount"] == "")
        check_body += f"""  select count(*), coalesce(sum(amount), 0), count(*) filter (where amount is null)
    into n, lb, missing from {table} where {where};
  if n <> {n} or abs(lb - ({total:.6f})) > 0.001 or missing <> {missing} then
    raise exception '{label}: expected {n} rows, {total:.2f} lb, {missing} without pounds; found %, %, %', n, lb, missing;
  end if;
"""
        queries.append(
            f"select '{label}' as group_name, count(*) as rows, round(coalesce(sum(amount), 0)::numeric, 2) as lbs_ai,\n"
            f"       count(*) filter (where amount is null) as rows_without_amount,\n"
            f"       count(*) filter (where loc_quality = 'section-centroid') as section_centroid,\n"
            f"       {n} as expected_rows, {total:.2f} as expected_lbs_ai\n"
            f"from {table} where {where}")
    files["sonoma_checks.sql"] = (
        "-- Read-only checks after all Sonoma load files. Raises an error if any group differs.\n"
        "-- This file changes nothing and may be rerun.\nbegin read only;\n"
        "do $guard$\ndeclare n bigint; lb double precision; missing bigint;\nbegin\n"
        + check_body
        + f"""  if exists (select 1 from public.applications where source in ('{HELD}', '{LATE}')) then
    raise exception 'held Sonoma rows found in public.applications';
  end if;
  if (select count(*) from public.applications where source = '{MAIN}') <> {len(accepted)} then
    raise exception 'unexpected rows under cpra-sonoma-ag';
  end if;
end $guard$;

""" + "\nunion all\n".join(queries) + ";\ncommit;\n")

    undo_groups = [
        ("public.applications", f"source = '{MAIN}' and year = 2026", accepted, "accepted 2026"),
        ("staging.pending_applications", predicate("staging.pending_applications", HELD), held, "held 2026"),
        ("staging.pending_applications", predicate("staging.pending_applications", LATE), late, "late-filed"),
    ]
    undo = ""
    counts = []
    for table, where, rows, label in undo_groups:
        n = len(rows)
        counts.append(f"(select count(*) from {table} where {where})")
        allowed = f"n in (0, {n})" if table == "staging.pending_applications" else f"n between 0 and {n}"
        undo += f"""  select count(*) into n from {table} where {where};
  if not ({allowed}) then
    raise exception 'undo {label}: unexpected row count %, nothing changed', n;
  end if;
"""
    undo += f"""  if {" + ".join(counts)} = 0 then
    raise exception 'undo: no Sonoma rows from this batch remain; nothing changed';
  end if;
"""
    deletions = "".join(f"delete from {table} where {where};\n" for table, where, _, _ in undo_groups)
    files["sonoma_undo.sql"] = transaction(
        "Undo only the rows prepared in this Sonoma batch. Run before the map rebuild that picks these rows up.",
        "do $guard$\ndeclare n bigint;\nbegin\n" + undo + "end $guard$;\n\n" + deletions)

    # Remove only files produced by this generator, including the previous naming scheme.
    for old in out.iterdir():
        if old.is_file() and re.fullmatch(
            r"sonoma_(?:\d{3}|main_\d{3}|2026_held|late_filed|checks|undo)\.sql", old.name
        ):
            old.unlink()
    for name, sql in files.items():
        (out / name).write_text(sql, encoding="utf-8")
        print(name, len(sql.encode("utf-8")))


if __name__ == "__main__":
    main()
