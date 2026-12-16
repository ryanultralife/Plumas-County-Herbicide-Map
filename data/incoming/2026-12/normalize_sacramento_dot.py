#!/usr/bin/env python3
"""Sacramento County Department of Transportation: monthly summary reports (MSPURS), 2021-2026.

Six CalAgPermits MSPURS exports (MonthySummaryResults sheet, one workbook per year 2021-2026)
released 2026-12-15 on Sacramento County records request #26-8901 by the Department of
Agriculture/Weights & Measures.

Uses the shared helper calagpermits_common.py unchanged: only the data sheet is read, the
license holder columns (License #, License Type, Operator, SPCB Stamp #) and the staff
columns (Submitted By, Entered By) are dropped, and stray emails, phone numbers and street
addresses in kept columns are blanked. Permittee names are county departments and are kept.

Adds a derived cleaned file that keeps accepted reports only (Rpt Status ACC / Sub Status DPR)
and marks zero-use reports, plus an optional comparison with CDPR PUR for the same permits.

The raw .xlsx files are git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_sacramento_dot.py <raw folder> [--pur-dir <folder with CDPR PUR files>]

--pur-dir may hold, for each year: udcYY_34.txt (CDPR county files 2020-2023) with product.txt
beside it or named prodYY.txt, PUR2024 county rows as pur24_34.csv (PUR2024.txt layout) with
prod24.txt, and the CDPR 2025 extract rows for county 34 as pur25_34.csv (extract layout).
Without it the PUR comparison is skipped.
"""
import csv, glob, io, json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import openpyxl
from calagpermits_common import run, read_sheet, clean, CONTACT, MONTHLY_EXTRA

COUNTY, COUNTY_CD = "Sacramento", "34"
YEARS = [2021, 2022, 2023, 2024, 2025, 2026]
DOT_PERMITS = {"3400072", "3401601"}          # county transportation; 3401601 is the bridges program
OTHER_PERMIT = "3401283"                       # county water resources, present in the 2024 workbook only
UNIT = {"GALLON": "GA", "OUNCE": "OZ", "QUART": "QT", "PINT": "PT", "POUNDS": "LB", "POUND": "LB"}
MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def src_name(raw, y):
    hits = sorted(glob.glob(os.path.join(raw, f"{y} MSPURS*SAC CO DOT.xlsx")))
    if len(hits) != 1:
        sys.exit(f"expected one {y} MSPURS workbook, found {len(hits)}")
    return os.path.basename(hits[0])


def status_by_key(raw, jobs):
    """(permit, document, product, qty) -> (rpt status, sub status, zero use, source file year, row)."""
    out = {}
    for y, job in zip(YEARS, jobs):
        wb = openpyxl.load_workbook(os.path.join(raw, job["src"]), read_only=True, data_only=True)
        rows = list(wb[job["sheet"]].iter_rows(values_only=True))
        hdr = [clean(h) for h in rows[0]]
        ix = {h: i for i, h in enumerate(hdr) if h}
        for n, r in enumerate(rows[1:], start=2):
            v = [clean(c) for c in r]
            if not any(v):
                continue
            k = (v[ix["Permit #"]], v[ix["Document #"]], v[ix["Product"]], v[ix["Quantity Used"]], v[ix["Month/Year"]][:7])
            out.setdefault(k, []).append((v[ix["Rpt Status"]], v[ix["Sub Status"]], v[ix["Zero Use"]], y, n))
        wb.close()
    return out


def reg2(s):
    return "-".join((s or "").strip().upper().split("-")[:2])


def pur_lines(pur_dir, year):
    """CDPR PUR product lines (one per USE_NO and product) for the three permits, county 34."""
    yy = str(year)[2:]
    def prodmap(cands):
        for c in cands:
            if os.path.exists(c):
                with open(c, encoding="latin-1") as f:
                    return {r["prodno"]: (r["product_name"], r["show_regno"]) for r in csv.DictReader(f)}
        return None
    rows, seen = [], set()
    if year <= 2024:
        fn = os.path.join(pur_dir, f"udc{yy}_34.txt") if year < 2024 else os.path.join(pur_dir, "pur24_34.csv")
        pm = prodmap([os.path.join(pur_dir, f"prod{yy}.txt"), os.path.join(pur_dir, "product.txt"),
                      os.path.join(pur_dir, "PRODUCT.txt")])
        if not os.path.exists(fn) or pm is None:
            return None
        with open(fn, encoding="latin-1") as f:
            for r in csv.DictReader(f):
                g = r["grower_id"]
                if g[-7:] not in DOT_PERMITS | {OTHER_PERMIT}:
                    continue
                k = (r["use_no"], r["prodno"])
                if k in seen:
                    continue
                seen.add(k)
                dt = r["applic_dt"]
                m = MON[dt.split("-")[1].upper()] if "-" in dt else int(dt[:2])
                name, reg = pm.get(r["prodno"], ("?", ""))
                rows.append(dict(permit=g[-7:], ym=f"{year}-{m:02d}", name=name, reg=reg,
                                 amt=float(r["amt_prd_used"] or 0), unit=r["unit_of_meas"].strip().upper()))
    elif year == 2025:
        fn = os.path.join(pur_dir, "pur25_34.csv")
    else:
        return None
    if year == 2025:
        if not os.path.exists(fn):
            return None
        with open(fn, encoding="utf-8", errors="replace") as f:
            for r in csv.DictReader(f):
                g = r["GROWER_ID"]
                if g[-7:] not in DOT_PERMITS | {OTHER_PERMIT}:
                    continue
                k = (r["USE_NO"], r["PRODNO"])
                if k in seen:
                    continue
                seen.add(k)
                dt = r["APPLIC_END_DT"] or r["APPLIC_START_DT"]
                m = int(dt.split("/")[0])
                rows.append(dict(permit=g[-7:], ym=f"{year}-{m:02d}", name=r["PRODUCT_NAME"], reg=r["REG_NO"],
                                 amt=float(r["AMT_PRD_USED"] or 0), unit=r["UNIT_OF_MEAS"].strip().upper()))
    return rows


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = sys.argv[1]
    pur_dir = sys.argv[sys.argv.index("--pur-dir") + 1] if "--pur-dir" in sys.argv else None
    out_dir = os.path.join(HERE, "sacramento-dot")
    roster_out = os.path.join(HERE, "sacramento-dot-2021-2026.csv")
    jobs = [dict(src=src_name(raw, y), sheet="MonthySummaryResults", kind="monthly",
                 out=f"sacramento-dot-monthly-summary-{y}.csv") for y in YEARS]
    summary = run(COUNTY, COUNTY_CD, jobs, raw, out_dir, roster_out)

    st = status_by_key(raw, jobs)
    cleaned, counts = [], collections.OrderedDict()
    excl = collections.Counter()
    for y, job in zip(YEARS, jobs):
        with open(os.path.join(out_dir, job["out"]), encoding="utf-8") as f:
            rd = csv.DictReader(f)
            cols = rd.fieldnames
            rows = list(rd)
        c = collections.Counter()
        for r in rows:
            k = (r["Permit #"], r["Document #"], r["Product"], r["Quantity Used"], r["Month/Year"][:7])
            rpt, sub, zu, fy, n = st[k].pop(0)
            c["rows"] += 1
            accepted = rpt == "ACC" and sub == "DPR"
            if not accepted:
                c["not_accepted_draft_or_incomplete"] += 1
                excl[(y, f"{rpt}/{sub}")] += 1
                continue
            if zu == "N":
                c["accepted_zero_use"] += 1
            else:
                c["accepted_use"] += 1
            c["permit_" + r["Permit #"]] += 1
            cleaned.append({"source_year_file": y, "report_status": f"{rpt}/{sub}", "zero_use": zu, **r})
        counts[str(y)] = dict(c)

    # duplicate accepted reports: same permit, month, product, quantity on two accepted documents
    dup = collections.defaultdict(list)
    for r in cleaned:
        if r["zero_use"] == "U":
            dup[(r["Permit #"], r["Month/Year"][:7], r["EPA Reg No"], r["Quantity Used"], r["Quantity Units"])].append(r["Document #"])
    dups = {"|".join(k): v for k, v in dup.items() if len(set(v)) > 1}

    cpath = os.path.join(out_dir, "sacramento-dot-monthly-summary-2021-2026-accepted.csv")
    with io.open(cpath, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=["source_year_file", "report_status", "zero_use"] + cols, lineterminator="\n")
        w.writeheader()
        w.writerows(cleaned)

    pur_cmp = {}
    if pur_dir:
        for y in YEARS:
            P = pur_lines(pur_dir, y)
            if P is None:
                pur_cmp[str(y)] = "no CDPR PUR file for this year"
                continue
            res = collections.Counter()
            used = set()
            for r in [r for r in cleaned if r["Month/Year"][:4] == str(y)]:
                if r["zero_use"] == "N":
                    res["county_zero_use_report"] += 1
                    continue
                hit = None
                for i, p in enumerate(P):
                    if i in used:
                        continue
                    if (p["permit"] == r["Permit #"] and p["ym"] == r["Month/Year"][:7]
                            and reg2(p["reg"]) == reg2(r["EPA Reg No"])
                            and abs(p["amt"] - float(r["Quantity Used"] or 0)) < 0.011
                            and p["unit"] == UNIT.get(r["Quantity Units"].upper(), r["Quantity Units"].upper())):
                        hit = i
                        break
                if hit is None:
                    res["county_use_line_not_in_pur"] += 1
                else:
                    used.add(hit)
                    res["county_use_line_in_pur"] += 1
            for i, p in enumerate(P):
                if i not in used:
                    res["pur_line_not_in_county_file|permit_" + p["permit"]] += 1
            pur_cmp[str(y)] = dict(sorted(res.items()))

    summary["derived"] = {
        "accepted_file": os.path.basename(cpath),
        "accepted_rows": len(cleaned),
        "by_source_year_file": counts,
        "not_accepted_rows_excluded_from_derived_file": {f"{y}|{s}": n for (y, s), n in sorted(excl.items())},
        "accepted_duplicate_keys_two_documents": dups,
    }
    summary["pur_comparison"] = pur_cmp or "skipped (no --pur-dir)"
    summary["notes"] = [
        "Monthly summaries: product quantity per permit and month; no site or location.",
        "Rpt Status / Sub Status are kept in the per-year files; the derived file keeps ACC/DPR rows only.",
        "Permit 3401283 (county water resources) appears only in the 2024 workbook.",
    ]
    # The shared helper keeps the first name it sees for a permit; the roster convention is the name on the
    # latest year, so rewrite the roster with the permittee name on the latest report month.
    latest = {}
    for r in sorted(cleaned, key=lambda r: r["Month/Year"]):
        if r["Permittee"]:
            latest[r["Permit #"]] = r["Permittee"].upper()
    with open(roster_out, encoding="utf-8") as f:
        rr = list(csv.DictReader(f))
    for r in rr:
        r["name"] = latest.get(r["operator_id"], r["name"])
    with io.open(roster_out, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=["operator_id", "name", "entity_type", "county", "agent"], lineterminator="\n")
        w.writeheader(); w.writerows(rr)
    summary["roster"]["name_rule"] = "permittee name on the latest report month"
    json.dump(summary, open(os.path.join(out_dir, "normalize_summary.json"), "w"), indent=1)
    print("accepted rows", len(cleaned))


if __name__ == "__main__":
    main()
