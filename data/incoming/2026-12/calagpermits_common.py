#!/usr/bin/env python3
"""Shared helpers for the December 2026 CalAgPermits county exports.

CalAgPermits exports come as .xlsx workbooks with one data sheet and, usually, a
'Search Criteria' sheet that names the county staff user who ran the export. These
helpers read only the data sheet, drop personal contact and individual-identifier
columns, scrub stray emails, phone numbers and street addresses from the columns
that are kept, and reduce permit rows to the one-row-per-permit roster that
build/enrich_operator_names.py reads (data/incoming/<month>/*.csv,
right(GROWER_ID, 7) == permit number). Same conventions as normalize_slo.py and
build/normalize_yuba.py: operator (permittee) names are kept, the roster's agent
column is left blank, nothing is geocoded.

Optional overlap check: pass the CDPR PUR extract for the same year(s) and each
county PUR line (or monthly summary line) is matched against CDPR rows on permit,
EPA registration number, product quantity, unit and date (or month). Nothing is
removed; the counts go into normalize_summary.json so a later load can skip lines
CDPR already carries.
"""
import csv, io, os, re, sys, json, collections
import openpyxl

csv.field_size_limit(10**9)

# Personal contact and individual-identifier columns. Never committed.
CONTACT = {
    "Agent Name", "Mailing Address", "City", "State", "Zip",
    "Physical Add. 1", "Physical Add. 2", "Phys. City", "Phys. State", "Phys. Zip",
    "Phone", "Alternate Phone", "Cell", "Fax", "Email",
    "Issuing Officer",                       # staff usernames / emails
    "Location Narrative", "Site Name", "Site Location",   # free-text site descriptions, some are street addresses
    "Applicator Name", "Applicator License #", "Applicator License Type", "Applicator Address",
    "Submitted By", "Entered By", "Reviewed By",
    "Environmental Changes", "Mitigation Notes", "Time Waiver Reason",   # free text; names staff and applicators
}
# Monthly summaries: the license holder (often a pest-control business or a person) is dropped,
# as in the San Benito CWD monthly summary; the permit number and permittee are kept.
MONTHLY_EXTRA = {"License #", "License Type", "Operator", "SPCB Stamp #"}
FOOTER = {"User:", "Date:", "Total Rows:"}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?:\(\d{3}\)\s*|\b\d{3}[-.\s])\d{3}[-.\s]\d{4}\b")
STREET = re.compile(r"\b\d{2,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z']+\s+){1,3}"
                    r"(?:ST|STREET|RD|ROAD|AVE|AVENUE|BLVD|LN|LANE|DR|DRIVE|CT|COURT|WAY|HWY|HIGHWAY|PL|PLACE|CIR)\b\.?",
                    re.I)
UNIT = {"GALLON": "GA", "OUNCE": "OZ", "POUNDS": "LB", "POUND": "LB", "PINT": "PT", "QUART": "QT"}


def clean(v):
    if v is None:
        return ""
    if hasattr(v, "isoformat"):
        try:
            if getattr(v, "hour", 0) or getattr(v, "minute", 0) or getattr(v, "second", 0):
                return v.isoformat(sep=" ", timespec="seconds")
            return v.date().isoformat()
        except Exception:
            pass
    return " ".join(str(v).split()).strip()


def read_sheet(path, sheet, header=None):
    """Yield (header, rows) for the data sheet. Footer lines (User:/Date:/Total Rows:) and blank
    rows are skipped. Pass header= when the export has no header row."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    if sheet not in wb.sheetnames:
        sys.exit(f"{os.path.basename(path)}: missing sheet {sheet}; have {wb.sheetnames}")
    it = wb[sheet].iter_rows(values_only=True)
    hdr = list(header) if header else [clean(h) for h in next(it)]
    rows = []
    for r in it:
        if r is None:
            continue
        vals = [clean(v) for v in r]
        if not any(vals):
            continue
        if vals[0] in FOOTER:
            continue
        rows.append(vals + [""] * (len(hdr) - len(vals)))
    wb.close()
    return hdr, rows


def scrub(v, hits, col):
    if not v:
        return v
    for name, rx in (("email", EMAIL), ("phone", PHONE), ("street", STREET)):
        if rx.search(v):
            hits[f"{col}:{name}"] += 1
            return ""          # blank the whole cell rather than leave a fragment
    return v


def pii_like(v):
    return any(rx.search(v or "") for rx in (EMAIL, PHONE, STREET))


def write_clean(hdr, rows, drop, outpath):
    """Write the kept columns (LF endings). Returns (kept columns, rows written, scrub hits)."""
    keep = [h for h in hdr if h and h not in drop]
    assert not [h for h in keep if h in CONTACT], "drop list failed"
    idx = [hdr.index(h) for h in keep]
    hits = collections.Counter()
    with io.open(outpath, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(keep)
        for r in rows:
            w.writerow([scrub(r[i], hits, h) for i, h in zip(idx, keep)])
    return keep, len(rows), dict(hits)


def parse_year(v):
    try:
        y = int(clean(v)[:4])
    except ValueError:
        return 0
    return y if 1990 <= y <= 2035 else 0


def roster(hdr, rows, pcol, ncol, ycol, tcol=None, ptype=""):
    """One row per permit number, keeping the name on the latest valid year."""
    ih = {h: i for i, h in enumerate(hdr)}
    best = {}; withheld = set()
    for r in rows:
        pn = r[ih[pcol]].strip()
        name = r[ih[ncol]].strip().upper()
        if not pn or not name:
            continue
        if pii_like(name):     # e.g. an LLC named after a street address: withheld
            withheld.add(pn); continue
        py = parse_year(r[ih[ycol]]) if ycol else 0
        prev = best.get(pn)
        if prev is None or py > prev["py"]:
            best[pn] = dict(py=py, name=name, ptype=r[ih[tcol]] if tcol else ptype)
    dropped = []
    for pn in list(best):
        n = best[pn]["name"]
        if "TEST" in n.split() or n.startswith("TEST ") or "PLACEHOLDER" in n or pn.endswith("99999"):
            dropped.append(pn); del best[pn]
    return best, dropped + sorted(f"{pn} (address-like name withheld)" for pn in withheld - set(best))


def write_roster(best, county, outpath):
    with io.open(outpath, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["operator_id", "name", "entity_type", "county", "agent"])
        for pn in sorted(best, key=lambda x: (len(x), x)):
            b = best[pn]
            # agent deliberately blank: personal agent names are not committed
            w.writerow([pn, b["name"], b["ptype"], county, ""])
    pref = collections.Counter(re.sub(r"[^0-9A-Z]", "", pn.upper())[:2] for pn in best)
    return {"permits": len(best), "by_issuing_county_prefix": dict(pref.most_common())}


def year_counts(hdr, rows, col):
    i = hdr.index(col)
    c = collections.Counter(str(parse_year(r[i]) or "none") for r in rows)
    return dict(sorted(c.items()))


# ---------- optional overlap check against the CDPR PUR extract ----------
def _reg(s):
    return "-".join((s or "").strip().upper().split("-")[:2])


def _q(v):
    try:
        return round(float(v), 2)
    except (TypeError, ValueError):
        return None


def _iso(mdy):
    p = (mdy or "").strip().split("/")
    if len(p) == 3 and all(x.isdigit() for x in p):
        return f"{p[2]}-{int(p[0]):02d}-{int(p[1]):02d}"
    return ""


def dpr_index(dpr_csv, county_cd, mode):
    """Counter of CDPR keys for one county, one per USE_NO.
    mode 'pur': (permit7, reg, qty, unit, date); 'nodate': without date; 'monthly': (reg, qty, unit, yyyy-mm)."""
    keys = collections.Counter(); seen = set(); years = collections.Counter()
    with open(dpr_csv, encoding="utf-8", errors="replace", newline="") as f:
        rd = csv.reader(f); h = next(rd); I = {k: i for i, k in enumerate(h)}
        for r in rd:
            if r[I["COUNTY_CD"]].zfill(2) != county_cd or r[I["USE_NO"]] in seen:
                continue
            seen.add(r[I["USE_NO"]]); years[r[I["YEAR"]]] += 1
            reg, q, u = _reg(r[I["REG_NO"]]), _q(r[I["AMT_PRD_USED"]]), r[I["UNIT_OF_MEAS"]].strip().upper()
            d = _iso(r[I["APPLIC_END_DT"]] or r[I["APPLIC_START_DT"]])
            if mode == "monthly":
                keys[(reg, q, u, d[:7])] += 1
            else:
                k = (r[I["GROWER_ID"]].strip()[-7:].upper(), reg, q, u)
                keys[k + ((d,) if mode == "pur" else ())] += 1
    return keys, dict(years)


def overlap(hdr, rows, keys, mode, cols):
    """cols: dict with permit, reg, qty, unit, date (and year) column names. Returns counts by year."""
    ih = {h: i for i, h in enumerate(hdr)}
    g = lambda r, k: r[ih[cols[k]]] if cols.get(k) in ih else ""
    out = collections.Counter()
    for r in rows:
        d = g(r, "date")[:10]
        y = d[:4] or "no date"
        reg, q = _reg(g(r, "reg")), _q(g(r, "qty"))
        u = UNIT.get(g(r, "unit").strip().upper(), g(r, "unit").strip().upper())
        if mode == "monthly":
            k = (reg, q, u, d[:7])
        else:
            k = (g(r, "permit").strip().upper()[-7:], reg, q, u) + ((d,) if mode == "pur" else ())
        if keys[k] > 0:
            keys[k] -= 1; out[f"{y}|in_cdpr"] += 1
        else:
            out[f"{y}|not_in_cdpr"] += 1
    return dict(sorted(out.items()))


# ---------- job runner used by the per-county normalize_*.py scripts ----------
KINDS = {
    #  kind        permit col        name col     year col              type col       roster type label
    "sites":      ("Permit Number", "Operator",  "Permit Year",        "Permit Type", None),
    "permits":    ("Permit Number", "Operator",  "Permit Year",        "Permit Type", None),
    "conditions": ("Permit Number", "Operator",  "Permit Year",        "Permit Type", None),
    "site_conditions": ("Permit #", "Operator",  "Permit Year",        None,          "RMP site-conditions permittee"),
    "noi":        ("Permit #",      "Permitee",  "Application Date",   None,          "NOI permittee"),
    "pur":        ("Permit #",      "Permitee",  "Application End Date", None,        "PUR permittee"),
    "monthly":    ("Permit #",      "Permittee", "Month/Year",         None,          "Monthly summary permittee"),
}


def run(county, county_cd, jobs, raw_dir, out_dir, roster_out, dpr_csv=None, withhold=(), exclude=()):
    """withhold: permit numbers whose permittee name is blanked everywhere and left out of the
    roster (used where the permittee is a person who also appears as a county export user).
    exclude: permit numbers left out of the roster only (test or placeholder accounts); their
    rows stay in the site files as delivered."""
    os.makedirs(out_dir, exist_ok=True)
    withhold = {w.upper() for w in withhold}
    summary = {"county": county, "files": {}}
    merged = {}
    for job in jobs:
        kind = job["kind"]
        pcol, ncol, ycol, tcol, plabel = KINDS[kind]
        hdr, rows = read_sheet(os.path.join(raw_dir, job["src"]), job["sheet"], job.get("header"))
        drop = CONTACT | (MONTHLY_EXTRA if kind == "monthly" else set())
        nwith = 0
        if withhold:
            pi, ni = hdr.index(pcol), hdr.index(ncol)
            for r in rows:
                if r[pi].strip().upper() in withhold:
                    r[ni] = ""; nwith += 1
        if kind == "pur" and ycol not in hdr:
            ycol = "Application Start Date" if "Application Start Date" in hdr else None
        keep, n, hits = write_clean(hdr, rows, drop, os.path.join(out_dir, job["out"]))
        info = {"source_sheet": job["sheet"], "rows_in": len(rows), "rows_out": n,
                "columns_dropped": [h for h in hdr if h in drop],
                "columns_kept": len(keep), "scrubbed_cells": hits, "names_withheld_rows": nwith,
                "permits": len({r[hdr.index(pcol)] for r in rows if r[hdr.index(pcol)]})}
        if ycol and ycol in hdr:
            info["by_year"] = year_counts(hdr, rows, ycol)
        else:
            info["by_year"] = "no date column in this export"
        if dpr_csv and kind in ("pur", "monthly"):
            mode = "monthly" if kind == "monthly" else ("pur" if ycol else "nodate")
            keys, dyears = dpr_index(dpr_csv, county_cd, mode)
            cols = {"permit": pcol, "reg": "EPA Reg No", "qty": "Quantity Used", "unit": "Quantity Units",
                    "date": ycol if ycol else ""}
            info["cdpr_overlap"] = {"mode": mode, "cdpr_use_nos_by_year": dyears,
                                    "lines": overlap(hdr, rows, keys, mode, cols)}
        if job.get("roster", True):
            best, dropped = roster(hdr, rows, pcol, ncol, ycol if ycol in hdr else None, tcol, plabel)
            for pn, b in best.items():
                if pn not in merged:
                    merged[pn] = b
            info["roster_permits"] = len(best); info["roster_dropped_test_ids"] = dropped
        summary["files"][job["out"]] = info
        print(county, job["out"], n, "rows", flush=True)
    excluded = sorted(pn for pn in merged if pn in set(exclude))
    for pn in excluded:
        del merged[pn]
    if roster_out:
        if excluded:
            summary["roster_excluded_test_ids"] = excluded
        summary["roster"] = {"file": os.path.basename(roster_out), **write_roster(merged, county, roster_out)}
    json.dump(summary, open(os.path.join(out_dir, "normalize_summary.json"), "w"), indent=1)
    return summary


def cli(county, county_cd, jobs, out_dir, roster_out, withhold=(), exclude=()):
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {os.path.basename(sys.argv[0])} <raw folder> [--dpr <CDPR PUR extract csv>]")
    dpr = sys.argv[sys.argv.index("--dpr") + 1] if "--dpr" in sys.argv else None
    run(county, county_cd, jobs, sys.argv[1], out_dir, roster_out, dpr, withhold, exclude)
