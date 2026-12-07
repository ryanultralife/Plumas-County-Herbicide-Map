#!/usr/bin/env python3
"""Yuba County operator roster and cleaned site/commodity CSV.

Source: CalAgPermits 'Permits, Sites and Commodities' export released
2026-12-07 by the Yuba County Agricultural Commissioner as the final
response to public records request #26-894 (YubaCoGrowers20To26.xlsx).
One data sheet, 'PermitSiteCommSearchResults' (25,686 rows, permit years
2020-2026), plus a 'Search Criteria' sheet that names the county staff
user who ran the export.

These are permitted sites and commodities, not pesticide-use (PUR)
application records. They have no chemical/product names, no pounds, and
no application dates (From Date / To Date are empty), so they are not
loaded onto the map as applications.

This script follows data/incoming/2026-12/normalize_slo.py:
  1. Writes one PII-stripped CSV for the data sheet under
     data/incoming/2026-12/yuba/.
  2. Reduces the data sheet to one row per permit number (latest valid
     permit year), the format build/enrich_operator_names.py reads:
     right(GROWER_ID, 7) == permit number. Output:
     data/incoming/2026-12/yuba-2020-2026.csv

The 'Search Criteria' sheet is never read or written. Dropped from every
committed file: Agent Name, Mailing Address, City, State, Zip, Physical
Add. 1, Physical Add. 2, Phys. City, Phys. State, Phys. Zip, Phone,
Alternate Phone, Cell, Fax, Email, Location Narrative (site location
descriptions and street addresses), Issuing Officer (staff usernames
and emails), and Site Name (some values are street addresses, and it
often repeats the Location Narrative). Operator (permittee) names are
kept, as in the SLO archive.
The agent column in the roster CSV is left blank so personal agent names
never enter the repo. M, T, R and S (PLSS meridian, township, range,
section) are kept; no coordinates are added.

The raw .xlsx is git-ignored (data/incoming/**/*.xlsx); this script is the
reproducible record.

Usage (from the repo root, raw workbook kept outside the repo):

    python build/normalize_yuba.py <path-to-raw-workbook.xlsx>
"""
import csv, io, os, re, sys, collections, openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "incoming", "2026-12", "yuba")
SITES_OUT = os.path.join(OUT_DIR, "yuba-2020-2026-permit-site-commodity.csv")
ROSTER_OUT = os.path.join(ROOT, "data", "incoming", "2026-12", "yuba-2020-2026.csv")
COUNTY = "Yuba"
DATA_SHEET = "PermitSiteCommSearchResults"

# Personal contact and individual-identifier columns. Never commit these.
DROP = {
    "Agent Name",
    "Mailing Address",
    "City",
    "State",
    "Zip",
    "Physical Add. 1",
    "Physical Add. 2",
    "Phys. City",
    "Phys. State",
    "Phys. Zip",
    "Phone",
    "Alternate Phone",
    "Cell",
    "Fax",
    "Email",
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
    if y < 1990 or y > 2035:
        return 0
    return y


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.strip().splitlines()[-1].strip())
    src = sys.argv[1]
    if not os.path.isfile(src):
        sys.exit("missing source workbook: " + os.path.basename(src))
    wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
    if DATA_SHEET not in wb.sheetnames:
        sys.exit("missing sheet " + DATA_SHEET + "; have " + ", ".join(wb.sheetnames))
    skipped = [s for s in wb.sheetnames if s != DATA_SHEET]
    ws = wb[DATA_SHEET]
    rows = ws.iter_rows(values_only=True)
    hdr = [clean(h) for h in next(rows)]
    if not any(hdr):
        sys.exit("empty header")
    ih = {h: i for i, h in enumerate(hdr) if h}
    for k in ("Permit Type", "Permit Number", "Permit Year", "Operator"):
        if k not in ih:
            sys.exit("missing column " + k)
    keep = [h for h in hdr if h and h not in DROP]
    leaked = [h for h in keep if h in DROP]
    if leaked:
        sys.exit("drop list failed: " + ", ".join(leaked))
    dropped_cols = [h for h in hdr if h in DROP]

    os.makedirs(OUT_DIR, exist_ok=True)
    best = {}
    seen = 0
    with io.open(SITES_OUT, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(keep)
        for r in rows:
            if r is None or all(v is None or str(v).strip() == "" for v in r):
                continue
            seen += 1
            w.writerow([clean(r[ih[h]]) if ih[h] < len(r) else "" for h in keep])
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
            # agent deliberately blank: personal agent names are not committed
            w.writerow([pn, b["name"], b["ptype"], COUNTY, ""])
    pref = collections.Counter()
    for pn in best:
        m = re.sub(r"[^0-9A-Z]", "", pn.upper())
        pref[m[:2] if len(m) >= 2 else m] += 1
    print(f"sheets skipped (not written): {skipped}")
    print(f"columns dropped: {dropped_cols}")
    print(f"site rows {seen}; wrote {os.path.relpath(SITES_OUT, ROOT)}")
    print(f"roster: permits written {len(best)}; by issuing-county prefix "
          f"{dict(pref.most_common())}; dropped {dropped}; wrote {os.path.relpath(ROSTER_OUT, ROOT)}")


if __name__ == "__main__":
    main()
