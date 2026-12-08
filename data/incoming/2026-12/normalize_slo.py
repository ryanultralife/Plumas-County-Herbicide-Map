#!/usr/bin/env python3
"""San Luis Obispo County operator roster and cleaned site/commodity CSVs.

Source: CalAgPermits 'Permits, Sites and Commodities' exports released
2026-12-04 by San Luis Obispo County Agriculture/Weights & Measures
(Active Permit Site Commodity Reports.zip). Six workbooks, each with a
single sheet 'PermitSiteCommSearchResults':

  2021 Q4, 2022 Q4, 2023 Q4, 2024 Q4, 2025 Q4, and 2026 Q3

2020 is unavailable under the county's 5-year retention. The office said
the Q4 report of each year is the most complete, and pointed to DPR's
CalPIP portal for older pesticide use data.

These are permitted sites and commodities, not pesticide-use (PUR)
application records. They have no chemical/product names, no pounds, and
no application dates, so they are not loaded onto the map as applications.

This script:
  1. Writes one PII-stripped CSV per workbook under
     data/incoming/2026-12/san-luis-obispo/.
  2. Reduces all six workbooks to one row per permit number (latest
     valid permit year), which is what the name enricher needs:
     right(GROWER_ID, 7) == permit number. Output:
     data/incoming/2026-12/san-luis-obispo-2021-2026.csv

Dropped from every committed file: Agent Name, Mailing Address, City,
State, Zip, Phone, Location Narrative (site street addresses), and
Issuing Officer (individual usernames). Operator (permittee) names are
kept, matching other county roster normalizers. The agent column in the
roster CSV is left blank so personal agent names never enter the repo.

The raw .xlsx files are git-ignored (data/incoming/**/*.xlsx); this
script is the reproducible record. Same reduction as
normalize_mendocino.py and normalize_nevada_eldorado.py.

Usage (from the repo root, with the raw workbooks in
data/incoming/2026-12/san-luis-obispo/):

    python data/incoming/2026-12/normalize_slo.py
"""
import csv, io, os, re, sys, collections, openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(HERE, "san-luis-obispo")
ROSTER_OUT = os.path.join(HERE, "san-luis-obispo-2021-2026.csv")
COUNTY = "San Luis Obispo"

JOBS = [
    ("2021 Q4 Active Permit Site Commodity (1).xlsx", "2021-q4-permit-site-commodity.csv", "2021 Q4"),
    ("2022 Q4 Active Permit Site Commodity (1).xlsx", "2022-q4-permit-site-commodity.csv", "2022 Q4"),
    ("2023 Q4 Active Permit Site Commodity (2).xlsx", "2023-q4-permit-site-commodity.csv", "2023 Q4"),
    ("2024 Q4 Active Permit Site Commodity (2).xlsx", "2024-q4-permit-site-commodity.csv", "2024 Q4"),
    ("2025 Q4 Active Permit Site Commodity (7).xlsx", "2025-q4-permit-site-commodity.csv", "2025 Q4"),
    ("2026 Q3 Active Permit Site Commodity (3).xlsx", "2026-q3-permit-site-commodity.csv", "2026 Q3"),
]

# Personal contact and individual-identifier columns. Never commit these.
DROP = {
    "Agent Name",
    "Mailing Address",
    "City",
    "State",
    "Zip",
    "Phone",
    "Location Narrative",
    "Issuing Officer",
    "Site Name",
}

def clean(v):
    if v is None:
        return ""
    if hasattr(v, "isoformat"):
        # Excel datetimes -> ISO date (or datetime if time is meaningful)
        try:
            if getattr(v, "hour", 0) or getattr(v, "minute", 0) or getattr(v, "second", 0):
                return v.isoformat(sep=" ", timespec="seconds")
            return v.date().isoformat()
        except Exception:
            return " ".join(str(v).split()).strip()
    return " ".join(str(v).split()).strip()

def parse_year(v):
    s = clean(v)[:4]
    try:
        y = int(s)
    except ValueError:
        return 0
    # Drop obvious placeholders (one 2100 year appears in the 2025 Q4 file).
    if y < 1990 or y > 2035:
        return 0
    return y

def main():
    best = {}
    totals = []
    for src_name, out_name, label in JOBS:
        src = os.path.join(SRC_DIR, src_name)
        if not os.path.isfile(src):
            sys.exit("missing source workbook: " + src)
        wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
        if "PermitSiteCommSearchResults" not in wb.sheetnames:
            sys.exit(src_name + ": missing sheet PermitSiteCommSearchResults; have " +
                     ", ".join(wb.sheetnames))
        ws = wb["PermitSiteCommSearchResults"]
        rows = ws.iter_rows(values_only=True)
        hdr = [clean(h) for h in next(rows)]
        if not any(hdr):
            sys.exit(src_name + ": empty header")
        ih = {h: i for i, h in enumerate(hdr) if h}
        for k in ("Permit Type", "Permit Number", "Permit Year", "Operator"):
            if k not in ih:
                sys.exit(src_name + ": missing column " + k)
        keep = [h for h in hdr if h and h not in DROP]
        leaked = [h for h in keep if h in DROP]
        if leaked:
            sys.exit("drop list failed: " + ", ".join(leaked))
        outp = os.path.join(SRC_DIR, out_name)
        seen = 0
        written = 0
        with io.open(outp, "w", encoding="utf-8", newline="\n") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(keep)
            for r in rows:
                if r is None or all(v is None or str(v).strip() == "" for v in r):
                    continue
                seen += 1
                w.writerow([clean(r[ih[h]]) if h in ih and ih[h] < len(r) else "" for h in keep])
                written += 1
                pn = clean(r[ih["Permit Number"]])
                if not pn:
                    continue
                py = parse_year(r[ih["Permit Year"]])
                name = clean(r[ih["Operator"]]).upper()
                if not name:
                    continue
                prev = best.get(pn)
                if prev is None or py > prev["py"]:
                    best[pn] = dict(py=py, ptype=clean(r[ih["Permit Type"]]), name=name)
        wb.close()
        totals.append((label, seen, written, out_name))
        print(f"{label}: site rows {seen}; wrote {outp}")

    dropped = []
    for pn in list(best):
        n = best[pn]["name"]
        if "TEST" in n.split() or n.startswith("TEST ") or "PLACEHOLDER" in n or pn.endswith("99999"):
            dropped.append((pn, n))
            del best[pn]
    with io.open(ROSTER_OUT, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["operator_id", "name", "entity_type", "county", "agent"])
        for pn in sorted(best, key=lambda x: (len(x), x)):
            b = best[pn]
            # agent deliberately blank — personal agent names are not committed
            w.writerow([pn, b["name"], b["ptype"], COUNTY, ""])
    pref = collections.Counter()
    for pn in best:
        m = re.sub(r"[^0-9A-Z]", "", pn.upper())
        pref[m[:2] if len(m) >= 2 else m] += 1
    print(f"roster: permits written {len(best)}; by issuing-county prefix {dict(pref.most_common())}; dropped {dropped}; wrote {ROSTER_OUT}")
    for label, seen, written, out_name in totals:
        print(f"  {label}: {seen} rows -> {out_name}")

if __name__ == "__main__":
    main()
