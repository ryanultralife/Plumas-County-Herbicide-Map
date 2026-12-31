#!/usr/bin/env python3
"""Repeatable daily map rebuild for public._map_next_stage and public.map_agg.

Stages mapped 2020-2026 rows from public.applications while honoring the
version-controlled exclusions in scripts/map_rebuild_holds.json:
  - exclude_sources: sources kept completely off the map (e.g. Madera, Mariposa)
  - frozen_staged_sources: sources whose public.applications rows contain
    unapplied paused-repair edits, preserved from public._map_next_stage
  - staged_cell_deltas: idempotent anonymized cell-level deletions applied to
    frozen sources (tracked in staging.map_rebuild_applied_deltas)
  - staging.map_held_app_ids (optional): row-level app_id holds if table exists

Usage:
  DBURL=... python3 scripts/daily_map_rebuild.py --dry-run
  DBURL=... python3 scripts/daily_map_rebuild.py --apply
  python3 scripts/daily_map_rebuild.py --print-sql --dry-run
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = Path(__file__).resolve().parent / "map_rebuild_holds.json"


def load_config(path=DEFAULT_CONFIG):
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    if cfg.get("schema_version") != 1:
        raise ValueError(f"Unsupported schema_version: {cfg.get('schema_version')}")
    excl = [e["source"] for e in cfg.get("exclude_sources", [])]
    froz = [e["source"] for e in cfg.get("frozen_staged_sources", [])]
    overlap = set(excl) & set(froz)
    if overlap:
        raise ValueError(f"Sources cannot be both excluded and frozen: {sorted(overlap)}")
    return cfg


def dburl():
    url = os.environ.get("DBURL")
    if url:
        return url
    path = os.path.join(os.path.expanduser("~"), ".pg_dburl")
    raw = open(path, encoding="utf-8").read().strip()
    if raw.lower().startswith("export dburl="):
        raw = raw.split("=", 1)[1].strip().strip('"').strip("'")
    return raw


def run_psql(sql, read_only=False):
    sqlf = tempfile.NamedTemporaryFile("w", delete=False, suffix=".sql", encoding="utf-8")
    try:
        if read_only:
            sqlf.write("SET default_transaction_read_only = on;\n")
        sqlf.write(sql)
        sqlf.close()
        r = subprocess.run(
            ["psql", dburl(), "-v", "ON_ERROR_STOP=1", "-At", "-f", sqlf.name],
            capture_output=True,
            text=True,
        )
        if r.returncode != 0:
            sys.stderr.write(r.stderr)
            sys.exit(r.returncode)
        return r.stdout
    finally:
        if os.path.exists(sqlf.name):
            os.remove(sqlf.name)


def _sql_str(value):
    return "'" + str(value).replace("'", "''") + "'"


def _sql_text_array(values):
    if not values:
        return "ARRAY[]::text[]"
    return "ARRAY[" + ", ".join(_sql_str(v) for v in values) + "]::text[]"


def probe_db_state(cfg):
    held_tbl = cfg.get("held_app_ids_table", "staging.map_held_app_ids")
    deltas_tbl = cfg.get("applied_deltas_table", "staging.map_rebuild_applied_deltas")
    out = run_psql(
        f"""
        SELECT json_build_object(
          'held_table_exists', to_regclass({_sql_str(held_tbl)}) IS NOT NULL,
          'deltas_table_exists', to_regclass({_sql_str(deltas_tbl)}) IS NOT NULL
        )::text;
        """,
        read_only=True,
    ).strip()
    state = json.loads(out.splitlines()[-1])
    applied_ids = []
    if state["deltas_table_exists"]:
        out2 = run_psql(
            f"SELECT coalesce(json_agg(delta_id), '[]'::json)::text FROM {deltas_tbl};",
            read_only=True,
        ).strip()
        applied_ids = json.loads(out2.splitlines()[-1])
    state["applied_delta_ids"] = set(applied_ids)
    return state


def _delta_values_cte(pending_deltas):
    """Build a CTE aggregating all pending staged_cell_deltas by (lat, lon)."""
    rows = []
    for delta in pending_deltas:
        src = delta["source"]
        for cell in delta.get("cells", []):
            rows.append(
                f"({cell['lat']}::numeric, {cell['lon']}::numeric, {_sql_str(src)}::text, "
                f"{int(cell['n'])}::int, {cell['lbs']}::numeric, {cell['acres']}::numeric, "
                f"{_sql_str(json.dumps(cell['c'], separators=(',', ':')))}::jsonb, "
                f"{_sql_str(json.dumps(cell['meth'], separators=(',', ':')))}::jsonb)"
            )
    if not rows:
        return """
  staged_deltas(lat, lon, source, del_n, del_lbs, del_acres, del_c, del_meth) AS (
    SELECT NULL::numeric, NULL::numeric, NULL::text, 0::int, 0::numeric, 0::numeric,
           '{}'::jsonb, '{}'::jsonb
    WHERE false
  )"""
    joined = ",\n    ".join(rows)
    return f"""
  staged_deltas(lat, lon, source, del_n, del_lbs, del_acres, del_c, del_meth) AS (
    VALUES
    {joined}
  )"""


def build_next_stage_cte(cfg, held_table_exists=False, applied_delta_ids=None):
    """Return the WITH ... SELECT query that produces the next _map_next_stage rows."""
    applied_delta_ids = set(applied_delta_ids or [])
    year_min = int(cfg.get("year_min", 2020))
    year_max = int(cfg.get("year_max", 2026))
    exclude_sources = [e["source"] for e in cfg.get("exclude_sources", [])]
    frozen_sources = [e["source"] for e in cfg.get("frozen_staged_sources", [])]
    held_tbl = cfg.get("held_app_ids_table", "staging.map_held_app_ids")
    pending_deltas = [
        d for d in cfg.get("staged_cell_deltas", [])
        if d["id"] not in applied_delta_ids
    ]

    skip_from_live = exclude_sources + frozen_sources
    where_clauses = [
        "a.lat IS NOT NULL",
        "a.lon IS NOT NULL",
        f"a.year BETWEEN {year_min} AND {year_max}",
    ]
    if skip_from_live:
        where_clauses.append(f"coalesce(a.source, '?') <> ALL({_sql_text_array(skip_from_live)})")
    if held_table_exists:
        where_clauses.append(
            f"NOT EXISTS (SELECT 1 FROM {held_tbl} h WHERE h.app_id = a.app_id)"
        )
    live_where = " AND ".join(where_clauses)

    live_ctes = f"""
  live_base AS MATERIALIZED (
    SELECT a.lat, a.lon, a.year, a.active_ingredient, a.product, a.land_type,
           a.amount, a.unit, a.acres, a.county, a.region, a.source, a.owner,
           a.method, a.loc_quality
    FROM public.applications a
    WHERE {live_where}
  ),
  live_cells_ck AS (
    SELECT round(lat::numeric, 3) AS lat, round(lon::numeric, 3) AS lon,
           coalesce(year::text, '') || '|' ||
             coalesce(public.chem_class(active_ingredient, product), 'unknown') || '|' ||
             coalesce(land_type, 'unknown') AS ck,
           count(*)::int AS cnt,
           round(sum(CASE WHEN unit = 'lbs' THEN coalesce(amount, 0) ELSE 0 END)::numeric, 1) AS lbs,
           round(sum(coalesce(acres, 0))::numeric, 1) AS acres,
           max(county) AS county, max(region) AS region
    FROM live_base
    GROUP BY 1, 2, 3
  ),
  live_agg AS (
    SELECT lat, lon, max(county) AS county, max(region) AS region,
           sum(cnt)::int AS n,
           round(sum(lbs)::numeric, 1) AS lbs,
           round(sum(acres)::numeric, 1) AS acres,
           jsonb_object_agg(ck, to_jsonb(ARRAY[cnt::numeric, lbs])) AS c
    FROM live_cells_ck
    GROUP BY lat, lon
  ),
  live_src AS (
    SELECT lat, lon, jsonb_object_agg(source, arr) AS src FROM (
      SELECT round(lat::numeric, 3) AS lat, round(lon::numeric, 3) AS lon,
             coalesce(source, '?') AS source,
             ARRAY[count(*)::numeric,
                   round(sum(CASE WHEN unit = 'lbs' THEN coalesce(amount, 0) ELSE 0 END)::numeric, 1)] AS arr
      FROM live_base
      GROUP BY 1, 2, 3
    ) s GROUP BY lat, lon
  ),
  live_ai_ranked AS (
    SELECT round(lat::numeric, 3) AS lat, round(lon::numeric, 3) AS lon,
           active_ingredient AS ai, count(*) AS c,
           row_number() OVER (PARTITION BY round(lat::numeric, 3), round(lon::numeric, 3) ORDER BY count(*) DESC) AS rn
    FROM live_base
    WHERE active_ingredient IS NOT NULL AND active_ingredient <> ''
      AND active_ingredient NOT ILIKE '%FOIA%' AND active_ingredient NOT ILIKE '%not public%'
    GROUP BY 1, 2, 3
  ),
  live_ai AS (
    SELECT lat, lon, jsonb_agg(jsonb_build_array(ai, c) ORDER BY c DESC) FILTER (WHERE rn <= 5) AS ai
    FROM live_ai_ranked GROUP BY lat, lon
  ),
  live_own_ranked AS (
    SELECT round(lat::numeric, 3) AS lat, round(lon::numeric, 3) AS lon,
           owner, count(*) AS c,
           row_number() OVER (PARTITION BY round(lat::numeric, 3), round(lon::numeric, 3) ORDER BY count(*) DESC) AS rn
    FROM live_base
    WHERE owner IS NOT NULL AND owner <> ''
    GROUP BY 1, 2, 3
  ),
  live_own AS (
    SELECT lat, lon, jsonb_agg(jsonb_build_array(owner, c) ORDER BY c DESC) FILTER (WHERE rn <= 5) AS owners
    FROM live_own_ranked GROUP BY lat, lon
  ),
  live_apx AS (
    SELECT round(lat::numeric, 3) AS lat, round(lon::numeric, 3) AS lon,
           count(*)::int AS n_approx
    FROM live_base
    WHERE loc_quality LIKE 'low-%'
    GROUP BY 1, 2
  ),
  live_meth AS (
    SELECT lat, lon, jsonb_object_agg(mk, arr) AS meth FROM (
      SELECT round(lat::numeric, 3) AS lat, round(lon::numeric, 3) AS lon,
        CASE lower(btrim(coalesce(method, '')))
          WHEN '' THEN 'unknown'
          WHEN 'a' THEN 'aerial' WHEN 'aerial' THEN 'aerial' WHEN 'aircraft' THEN 'aerial' WHEN 'air' THEN 'aerial'
          WHEN 'g' THEN 'ground' WHEN 'ground' THEN 'ground'
          WHEN 'f' THEN 'fumigation' WHEN 'fumigation' THEN 'fumigation'
          WHEN 'c' THEN 'chemigation' WHEN 'chemigation' THEN 'chemigation'
          WHEN 'o' THEN 'other' WHEN 'other' THEN 'other'
          WHEN 'chemical' THEN 'unknown'
          ELSE 'other'
        END AS mk,
        ARRAY[count(*)::numeric,
              round(sum(CASE WHEN unit = 'lbs' THEN coalesce(amount, 0) ELSE 0 END)::numeric, 1)] AS arr
      FROM live_base
      GROUP BY 1, 2, 3
    ) m GROUP BY lat, lon
  ),
  live_stage AS (
    SELECT a.lat, a.lon, a.county, a.region, a.n, a.lbs, a.acres, a.c,
           coalesce(t.ai, '[]'::jsonb) AS ai,
           coalesce(s.src, '{{}}'::jsonb) AS src,
           coalesce(o.owners, '[]'::jsonb) AS owners,
           coalesce(mm.meth, '{{}}'::jsonb) AS meth,
           coalesce(x.n_approx, 0) AS n_approx
    FROM live_agg a
      LEFT JOIN live_ai   t  USING (lat, lon)
      LEFT JOIN live_src  s  USING (lat, lon)
      LEFT JOIN live_own  o  USING (lat, lon)
      LEFT JOIN live_meth mm USING (lat, lon)
      LEFT JOIN live_apx  x  USING (lat, lon)
  )"""

    if not frozen_sources:
        return f"""WITH {live_ctes},
  next_stage AS (
    SELECT * FROM live_stage
  )"""

    frozen_arr = _sql_text_array(frozen_sources)
    deltas_cte = _delta_values_cte(pending_deltas)
    return f"""WITH {live_ctes},{deltas_cte},
  frozen_raw AS (
    SELECT s.*
    FROM public._map_next_stage s
    WHERE s.src ?| {frozen_arr}
  ),
  frozen_adjusted AS (
    SELECT
      s.lat,
      s.lon,
      s.county,
      s.region,
      (s.n - coalesce(d.del_n, 0))::int AS n,
      round(GREATEST(0, s.lbs - coalesce(d.del_lbs, 0)), 1) AS lbs,
      round(GREATEST(0, s.acres - coalesce(d.del_acres, 0)), 1) AS acres,
      CASE WHEN d.lat IS NULL THEN s.c ELSE (
        SELECT coalesce(jsonb_object_agg(k, jsonb_build_array(new_cnt, new_lbs)), '{{}}'::jsonb)
        FROM (
          SELECT kv.key AS k,
                 ((kv.value->>0)::numeric - coalesce((d.del_c->kv.key->>0)::numeric, 0))::int AS new_cnt,
                 round(GREATEST(0, (kv.value->>1)::numeric - coalesce((d.del_c->kv.key->>1)::numeric, 0)), 1) AS new_lbs
          FROM jsonb_each(s.c) AS kv
        ) t WHERE new_cnt > 0
      ) END AS c,
      s.ai,
      CASE WHEN d.lat IS NULL THEN s.src ELSE (
        SELECT coalesce(jsonb_object_agg(k, jsonb_build_array(new_cnt, new_lbs)), '{{}}'::jsonb)
        FROM (
          SELECT kv.key AS k,
                 CASE WHEN kv.key = d.source THEN ((kv.value->>0)::numeric - d.del_n)::int ELSE (kv.value->>0)::int END AS new_cnt,
                 CASE WHEN kv.key = d.source THEN round(GREATEST(0, (kv.value->>1)::numeric - d.del_lbs), 1) ELSE (kv.value->>1)::numeric END AS new_lbs
          FROM jsonb_each(s.src) AS kv
        ) t WHERE new_cnt > 0
      ) END AS src,
      s.owners,
      CASE WHEN d.lat IS NULL THEN s.meth ELSE (
        SELECT coalesce(jsonb_object_agg(k, jsonb_build_array(new_cnt, new_lbs)), '{{}}'::jsonb)
        FROM (
          SELECT kv.key AS k,
                 ((kv.value->>0)::numeric - coalesce((d.del_meth->kv.key->>0)::numeric, 0))::int AS new_cnt,
                 round(GREATEST(0, (kv.value->>1)::numeric - coalesce((d.del_meth->kv.key->>1)::numeric, 0)), 1) AS new_lbs
          FROM jsonb_each(s.meth) AS kv
        ) t WHERE new_cnt > 0
      ) END AS meth,
      s.n_approx
    FROM frozen_raw s
    LEFT JOIN staged_deltas d ON d.lat = s.lat AND d.lon = s.lon
    WHERE (s.n - coalesce(d.del_n, 0)) > 0
  ),
  -- Merge any brand-new non-frozen sources from live_stage into frozen_adjusted cells.
  -- Existing unchanged non-frozen sources already present in frozen_adjusted.src are kept as-is.
  frozen_merged AS (
    SELECT
      f.lat, f.lon, f.county, f.region,
      CASE WHEN l.lat IS NULL OR (l.src - ARRAY(SELECT jsonb_object_keys(f.src))) = '{{}}'::jsonb
           THEN f.n
           ELSE f.n + coalesce((
             SELECT sum((kv.value->>0)::int)
             FROM jsonb_each(l.src - ARRAY(SELECT jsonb_object_keys(f.src))) AS kv
           ), 0)
      END AS n,
      CASE WHEN l.lat IS NULL OR (l.src - ARRAY(SELECT jsonb_object_keys(f.src))) = '{{}}'::jsonb
           THEN f.lbs
           ELSE round(f.lbs + coalesce((
             SELECT sum((kv.value->>1)::numeric)
             FROM jsonb_each(l.src - ARRAY(SELECT jsonb_object_keys(f.src))) AS kv
           ), 0), 1)
      END AS lbs,
      f.acres,
      f.c,
      f.ai,
      CASE WHEN l.lat IS NULL OR (l.src - ARRAY(SELECT jsonb_object_keys(f.src))) = '{{}}'::jsonb
           THEN f.src
           ELSE f.src || (l.src - ARRAY(SELECT jsonb_object_keys(f.src)))
      END AS src,
      f.owners,
      f.meth,
      f.n_approx
    FROM frozen_adjusted f
    LEFT JOIN live_stage l USING (lat, lon)
  ),
  next_stage AS (
    SELECT * FROM frozen_merged
    UNION ALL
    SELECT l.*
    FROM live_stage l
    WHERE NOT EXISTS (
      SELECT 1 FROM frozen_raw f WHERE f.lat = l.lat AND f.lon = l.lon
    )
  )"""


def build_dry_run_sql(cfg, held_table_exists=False, applied_delta_ids=None):
    """Build a fast, strictly read-only dry-run SQL query computing exact before/after
    totals (cells, mapped rows, lbs) and per-source deltas without writing anything."""
    applied_delta_ids = set(applied_delta_ids or [])
    year_min = int(cfg.get("year_min", 2020))
    year_max = int(cfg.get("year_max", 2026))
    exclude_sources = [e["source"] for e in cfg.get("exclude_sources", [])]
    frozen_sources = [e["source"] for e in cfg.get("frozen_staged_sources", [])]
    held_tbl = cfg.get("held_app_ids_table", "staging.map_held_app_ids")
    pending_deltas = [
        d for d in cfg.get("staged_cell_deltas", [])
        if d["id"] not in applied_delta_ids
    ]

    skip_from_live = exclude_sources + frozen_sources
    where_clauses = [
        "a.lat IS NOT NULL",
        "a.lon IS NOT NULL",
        f"a.year BETWEEN {year_min} AND {year_max}",
    ]
    if skip_from_live:
        where_clauses.append(f"coalesce(a.source, '?') <> ALL({_sql_text_array(skip_from_live)})")
    if held_table_exists:
        where_clauses.append(
            f"NOT EXISTS (SELECT 1 FROM {held_tbl} h WHERE h.app_id = a.app_id)"
        )
    live_where = " AND ".join(where_clauses)

    live_part = f"""
  live_base AS MATERIALIZED (
    SELECT round(a.lat::numeric, 3) AS lat, round(a.lon::numeric, 3) AS lon,
           coalesce(a.source, '?') AS source,
           coalesce(a.year::text, '') || '|' ||
             coalesce(public.chem_class(a.active_ingredient, a.product), 'unknown') || '|' ||
             coalesce(a.land_type, 'unknown') AS ck,
           CASE WHEN a.unit = 'lbs' THEN coalesce(a.amount, 0) ELSE 0 END AS lbs_val
    FROM public.applications a
    WHERE {live_where}
  ),
  live_cells_ck AS (
    SELECT lat, lon, ck, count(*)::int AS cnt, round(sum(lbs_val)::numeric, 1) AS lbs
    FROM live_base
    GROUP BY 1, 2, 3
  ),
  live_agg AS (
    SELECT lat, lon, sum(cnt)::int AS n, round(sum(lbs)::numeric, 1) AS lbs
    FROM live_cells_ck
    GROUP BY 1, 2
  ),
  live_src AS (
    SELECT lat, lon, jsonb_object_agg(source, arr) AS src FROM (
      SELECT lat, lon, source,
             ARRAY[count(*)::numeric, round(sum(lbs_val)::numeric, 1)] AS arr
      FROM live_base
      GROUP BY 1, 2, 3
    ) s GROUP BY 1, 2
  ),
  live_stage AS (
    SELECT a.lat, a.lon, a.n, a.lbs, coalesce(s.src, '{{}}'::jsonb) AS src
    FROM live_agg a
    LEFT JOIN live_src s USING (lat, lon)
  )"""

    if not frozen_sources:
        stage_part = f"""WITH {live_part},
  next_stage AS (
    SELECT * FROM live_stage
  )"""
    else:
        frozen_arr = _sql_text_array(frozen_sources)
        deltas_cte = _delta_values_cte(pending_deltas)
        stage_part = f"""WITH {live_part},{deltas_cte},
  frozen_raw AS (
    SELECT s.lat, s.lon, s.n, s.lbs, s.src
    FROM public._map_next_stage s
    WHERE s.src ?| {frozen_arr}
  ),
  frozen_adjusted AS (
    SELECT
      s.lat, s.lon,
      (s.n - coalesce(d.del_n, 0))::int AS n,
      round(GREATEST(0, s.lbs - coalesce(d.del_lbs, 0)), 1) AS lbs,
      CASE WHEN d.lat IS NULL THEN s.src ELSE (
        SELECT coalesce(jsonb_object_agg(k, jsonb_build_array(new_cnt, new_lbs)), '{{}}'::jsonb)
        FROM (
          SELECT kv.key AS k,
                 CASE WHEN kv.key = d.source THEN ((kv.value->>0)::numeric - d.del_n)::int ELSE (kv.value->>0)::int END AS new_cnt,
                 CASE WHEN kv.key = d.source THEN round(GREATEST(0, (kv.value->>1)::numeric - d.del_lbs), 1) ELSE (kv.value->>1)::numeric END AS new_lbs
          FROM jsonb_each(s.src) AS kv
        ) t WHERE new_cnt > 0
      ) END AS src
    FROM frozen_raw s
    LEFT JOIN staged_deltas d ON d.lat = s.lat AND d.lon = s.lon
    WHERE (s.n - coalesce(d.del_n, 0)) > 0
  ),
  frozen_merged AS (
    SELECT
      f.lat, f.lon,
      CASE WHEN l.lat IS NULL OR (l.src - ARRAY(SELECT jsonb_object_keys(f.src))) = '{{}}'::jsonb
           THEN f.n
           ELSE f.n + coalesce((
             SELECT sum((kv.value->>0)::int)
             FROM jsonb_each(l.src - ARRAY(SELECT jsonb_object_keys(f.src))) AS kv
           ), 0)
      END AS n,
      CASE WHEN l.lat IS NULL OR (l.src - ARRAY(SELECT jsonb_object_keys(f.src))) = '{{}}'::jsonb
           THEN f.lbs
           ELSE round(f.lbs + coalesce((
             SELECT sum((kv.value->>1)::numeric)
             FROM jsonb_each(l.src - ARRAY(SELECT jsonb_object_keys(f.src))) AS kv
           ), 0), 1)
      END AS lbs,
      CASE WHEN l.lat IS NULL OR (l.src - ARRAY(SELECT jsonb_object_keys(f.src))) = '{{}}'::jsonb
           THEN f.src
           ELSE f.src || (l.src - ARRAY(SELECT jsonb_object_keys(f.src)))
      END AS src
    FROM frozen_adjusted f
    LEFT JOIN live_stage l USING (lat, lon)
  ),
  next_stage AS (
    SELECT * FROM frozen_merged
    UNION ALL
    SELECT l.*
    FROM live_stage l
    WHERE NOT EXISTS (
      SELECT 1 FROM frozen_raw f WHERE f.lat = l.lat AND f.lon = l.lon
    )
  )"""

    excl_arr = _sql_text_array(exclude_sources)
    froz_arr = _sql_text_array(frozen_sources)
    both_arr = _sql_text_array(exclude_sources + frozen_sources)
    return f"""
{stage_part},
  before_totals AS (
    SELECT count(*)::bigint AS cells,
           coalesce(sum(n), 0)::bigint AS mapped,
           round(coalesce(sum(lbs), 0)::numeric, 1) AS lbs_1dp,
           round(coalesce(sum(lbs), 0)::numeric, 0) AS lbs_rounded
    FROM public._map_next_stage
  ),
  after_totals AS (
    SELECT count(*)::bigint AS cells,
           coalesce(sum(n), 0)::bigint AS mapped,
           round(coalesce(sum(lbs), 0)::numeric, 1) AS lbs_1dp,
           round(coalesce(sum(lbs), 0)::numeric, 0) AS lbs_rounded
    FROM next_stage
  ),
  before_src AS (
    SELECT kv.key AS source,
           count(*)::bigint AS cells,
           sum((kv.value->>0)::bigint) AS rows,
           round(sum((kv.value->>1)::numeric), 1) AS lbs
    FROM public._map_next_stage,
         LATERAL jsonb_each(src) AS kv
    GROUP BY 1
  ),
  after_src AS (
    SELECT kv.key AS source,
           count(*)::bigint AS cells,
           sum((kv.value->>0)::bigint) AS rows,
           round(sum((kv.value->>1)::numeric), 1) AS lbs
    FROM next_stage,
         LATERAL jsonb_each(src) AS kv
    GROUP BY 1
  ),
  held_src AS (
    SELECT coalesce(source, '?') AS source,
           count(*)::bigint AS rows,
           round(coalesce(sum(CASE WHEN unit = 'lbs' THEN amount ELSE 0 END), 0)::numeric, 2) AS lbs
    FROM public.applications
    WHERE lat IS NOT NULL AND lon IS NOT NULL AND year BETWEEN {year_min} AND {year_max}
      AND source = ANY({excl_arr})
    GROUP BY 1
  ),
  per_source AS (
    SELECT coalesce(b.source, a.source, h.source) AS source,
           CASE
             WHEN coalesce(b.source, a.source, h.source) = ANY({excl_arr}) THEN 'excluded'
             WHEN coalesce(b.source, a.source, h.source) = ANY({froz_arr}) THEN 'frozen'
             ELSE 'live'
           END AS mode,
           coalesce(b.cells, 0) AS before_cells,
           coalesce(a.cells, 0) AS after_cells,
           coalesce(a.cells, 0) - coalesce(b.cells, 0) AS delta_cells,
           coalesce(b.rows, 0) AS before_rows,
           coalesce(a.rows, 0) AS after_rows,
           coalesce(a.rows, 0) - coalesce(b.rows, 0) AS delta_rows,
           coalesce(b.lbs, 0) AS before_lbs,
           coalesce(a.lbs, 0) AS after_lbs,
           round(coalesce(a.lbs, 0) - coalesce(b.lbs, 0), 1) AS delta_lbs,
           coalesce(h.rows, coalesce(a.rows, 0)) AS app_rows,
           coalesce(h.lbs, coalesce(a.lbs, 0)) AS app_lbs
    FROM before_src b
    FULL OUTER JOIN after_src a ON a.source = b.source
    FULL OUTER JOIN held_src h ON h.source = coalesce(b.source, a.source)
    WHERE coalesce(a.rows, 0) <> coalesce(b.rows, 0)
       OR abs(coalesce(a.lbs, 0) - coalesce(b.lbs, 0)) > 0.05
       OR coalesce(b.source, a.source, h.source) = ANY({both_arr})
    ORDER BY abs(coalesce(a.rows, 0) - coalesce(b.rows, 0)) DESC, source ASC
  )
SELECT json_build_object(
  'before', (SELECT row_to_json(before_totals) FROM before_totals),
  'after',  (SELECT row_to_json(after_totals)  FROM after_totals),
  'per_source', coalesce((SELECT json_agg(row_to_json(per_source)) FROM per_source), '[]'::json)
)::text;
"""


def build_apply_sql(cfg, held_table_exists=False, applied_delta_ids=None):
    applied_delta_ids = set(applied_delta_ids or [])
    cte = build_next_stage_cte(
        cfg,
        held_table_exists=held_table_exists,
        applied_delta_ids=applied_delta_ids,
    )
    exclude_sources = [e["source"] for e in cfg.get("exclude_sources", [])]
    deltas_tbl = cfg.get("applied_deltas_table", "staging.map_rebuild_applied_deltas")
    pending_deltas = [
        d for d in cfg.get("staged_cell_deltas", [])
        if d["id"] not in applied_delta_ids
    ]

    record_deltas_sql = ""
    if pending_deltas:
        inserts = []
        for d in pending_deltas:
            inserts.append(
                f"INSERT INTO {deltas_tbl} (delta_id, source, cells_touched, cells_emptied, rows_delta, lbs_delta) "
                f"VALUES ({_sql_str(d['id'])}, {_sql_str(d['source'])}, "
                f"{int(d['expected_cells_touched'])}, {int(d['expected_cells_emptied'])}, "
                f"{int(d['expected_rows_delta'])}, {d['expected_lbs_delta']}::numeric) "
                f"ON CONFLICT (delta_id) DO NOTHING;"
            )
        record_deltas_sql = "\n".join(inserts)

    excl_guard = ""
    if exclude_sources:
        excl_guard = f"""
  IF EXISTS (SELECT 1 FROM public._map_next_stage_build WHERE src ?| {_sql_text_array(exclude_sources)}) THEN
    RAISE EXCEPTION 'Refusing swap: excluded source present in _map_next_stage_build';
  END IF;"""

    return f"""SET statement_timeout = 0;

CREATE TABLE IF NOT EXISTS {deltas_tbl} (
  delta_id text PRIMARY KEY,
  applied_at timestamptz NOT NULL DEFAULT now(),
  source text NOT NULL,
  cells_touched integer NOT NULL,
  cells_emptied integer NOT NULL,
  rows_delta bigint NOT NULL,
  lbs_delta numeric NOT NULL
);

DROP TABLE IF EXISTS public._map_next_stage_build;
CREATE TABLE public._map_next_stage_build AS
{cte}
SELECT lat, lon, county, region, n, lbs, acres, c, ai, src, owners, meth, n_approx
FROM next_stage;

DO $$
DECLARE
  v_cells bigint;
  v_bad bigint;
BEGIN
  SELECT count(*), count(*) FILTER (WHERE n <= 0 OR lbs < 0)
    INTO v_cells, v_bad
    FROM public._map_next_stage_build;
  IF v_cells = 0 THEN
    RAISE EXCEPTION 'Refusing swap: _map_next_stage_build is empty';
  END IF;
  IF v_bad > 0 THEN
    RAISE EXCEPTION 'Refusing swap: % invalid cells (n <= 0 or lbs < 0)', v_bad;
  END IF;{excl_guard}
END $$;

BEGIN;
DROP TABLE IF EXISTS public._map_next_stage_prev;
ALTER TABLE public._map_next_stage RENAME TO _map_next_stage_prev;
ALTER TABLE public._map_next_stage_build RENAME TO _map_next_stage;

DROP MATERIALIZED VIEW IF EXISTS public.map_agg_next;
CREATE MATERIALIZED VIEW public.map_agg_next AS
SELECT lat, lon, county, region, n, lbs, acres, c, ai, src, owners, meth, n_approx
FROM public._map_next_stage;
CREATE UNIQUE INDEX map_agg_next_ll ON public.map_agg_next (lat, lon);

DROP MATERIALIZED VIEW public.map_agg;
ALTER MATERIALIZED VIEW public.map_agg_next RENAME TO map_agg;
ALTER INDEX public.map_agg_next_ll RENAME TO map_agg_ll;
GRANT SELECT ON public.map_agg TO anon;

DROP TABLE IF EXISTS public._map_next_stage_prev;
{record_deltas_sql}
COMMIT;

SELECT public.map_totals()::text;
"""


def format_dry_run_report(report):
    b = report["before"]
    a = report["after"]
    lines = [
        "Daily map rebuild dry-run (read-only, no database writes):",
        f"  Before: {b['cells']:,} cells | {b['mapped']:,} mapped rows | {int(b['lbs_rounded']):,} lb ({b['lbs_1dp']} lb)",
        f"  After:  {a['cells']:,} cells | {a['mapped']:,} mapped rows | {int(a['lbs_rounded']):,} lb ({a['lbs_1dp']} lb)",
        f"  Delta:  {a['cells'] - b['cells']:+,} cells | {a['mapped'] - b['mapped']:+,} mapped rows | "
        f"{int(a['lbs_rounded']) - int(b['lbs_rounded']):+,} lb ({round(float(a['lbs_1dp']) - float(b['lbs_1dp']), 1):+.1f} lb)",
        "",
        "Per-source breakdown:",
    ]
    for s in report.get("per_source", []):
        lines.append(
            f"  - {s['source']} [{s['mode']}]: "
            f"cells {s['before_cells']:,} -> {s['after_cells']:,} ({s['delta_cells']:+,}), "
            f"rows {s['before_rows']:,} -> {s['after_rows']:,} ({s['delta_rows']:+,}), "
            f"lbs {s['before_lbs']} -> {s['after_lbs']} ({s['delta_lbs']:+})"
            + (f" [applications: {s['app_rows']:,} rows / {s['app_lbs']} lb]" if s["mode"] != "live" else "")
        )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Daily map rebuild with explicit held-sources exclusions.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="Path to map_rebuild_holds.json")
    parser.add_argument("--dry-run", action="store_true", help="Report before/after totals without writing (default)")
    parser.add_argument("--apply", action="store_true", help="Build _map_next_stage and swap public.map_agg")
    parser.add_argument("--print-sql", action="store_true", help="Print generated SQL and exit without connecting")
    parser.add_argument("--json", action="store_true", help="Output dry-run report as JSON")
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    do_apply = bool(args.apply) and not bool(args.dry_run)

    if args.print_sql:
        sql = build_apply_sql(cfg) if do_apply else build_dry_run_sql(cfg)
        print(sql)
        return 0

    state = probe_db_state(cfg)
    if not do_apply:
        sql = build_dry_run_sql(
            cfg,
            held_table_exists=state["held_table_exists"],
            applied_delta_ids=state["applied_delta_ids"],
        )
        out = run_psql(sql, read_only=True).strip()
        report = json.loads(out.splitlines()[-1])
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(format_dry_run_report(report))
        return 0

    sql = build_apply_sql(
        cfg,
        held_table_exists=state["held_table_exists"],
        applied_delta_ids=state["applied_delta_ids"],
    )
    out = run_psql(sql, read_only=False).strip()
    print("Map rebuild applied. map_totals():", out.splitlines()[-1] if out else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
