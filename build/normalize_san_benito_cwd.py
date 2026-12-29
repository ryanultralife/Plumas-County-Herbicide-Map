#!/usr/bin/env python3
"""Normalize the San Benito County Water District public-records response (received 2026-12-07).

The district's response holds nine files:
  PermitUseReport.xlsx, PermitUseReportrequest.xlsx
      CalAgPermits "Permit Use Report" exports, 9 product lines each, permit 3518540
      (San Benito County Water District), site 4AL "Stations & Paicines Ditch",
      M 13S 05E sec 09, applied 2024-03-11, 2024-03-12 and 2024-05-08.
  MonthySummaryResults (1)Spraying.xlsx
      CalAgPermits monthly non-production-ag summary, permit 3518540, 50 rows,
      report months 2020-05 to 2023-07. No site, section or coordinates.
  sites.docx
      Permit sites list: 1PA Paicines Reservoir (M14S06E11), 2HE Hernandez Reservoir
      (M18S10E01), 3SJ San Justo Reservoir (M13S05E09), 4AL Rights-of-ways countywide
      (M13S05E09), 5MA San Benito County Water District (M12S06E30).
  doc0240*.pdf (5)
      Image-only scans: four contractor completion notices / use reports (2025-06-07,
      2025-07-30, 2025-11-11, 2026-03-20), one product use recommendation (2025-02-25)
      and one district purchase order (PO00014, 2025-08-11; the purchase order is page 2
      of one of the scans). They are not parsed here; see the README.

What this script writes (all PII-stripped) under data/incoming/2026-12/san-benito-cwd/:
  applications_san_benito_cwd_2024.csv
      The deduplicated permit use report lines in the public.applications column order
      (build/ingest_pur_statewide.py COLS). amount/unit stay blank: the report gives the
      quantity of product (gallons, or pounds of bait), not pounds of active ingredient,
      and this repo does not convert product quantity to AI pounds.
  monthly_summary_san_benito_cwd.csv
      The monthly summary without the "Entered By" username.
  permit_sites_san_benito_cwd.csv
      The five permit sites with their PLSS and the section-centroid coordinates.
  normalize_summary.json
      Row counts, the duplicate check between the two permit reports, monthly totals.

Personal and individual-identifier columns are never written: Applicator Name,
Applicator License #, Applicator License Type, Applicator Address, Entered By,
Submitted By. The permittee (the district itself) is kept.

Duplicate check against the database (read-only, done 2026-12-07 through the map's
lat/lon index): all 9 permit-report lines are already on the map as CDPR PUR 2024 rows
(source 'pur', owner 35243518540) at the same section centroid, with CDPR's AI pounds
(97.0 lb in total). Loading this CSV would add nothing new, so the prepared rows are
flagged already_on_map in normalize_summary.json.

Usage (from the repo root):
    python build/normalize_san_benito_cwd.py <folder with the response files> [--out DIR]
"""
import argparse, csv, glob, json, os, re, sys, datetime, collections, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scraper"))
sys.path.insert(0, os.path.join(ROOT, "build"))
import openpyxl
import lib
from ingest_pur_statewide import COLS

DEFAULT_OUT = os.path.join(ROOT, "data", "incoming", "2026-12", "san-benito-cwd")

PII_COLS = {
    "Applicator Name", "Applicator License #", "Applicator License Type", "Applicator Address",
    "Entered By", "Submitted By", "License #", "License Type", "Operator",
}
COUNTY, REGION = "San Benito", "bay-area"
COUNTY_CD = "35"
PERMITTEE = "SAN BENITO COUNTY WATER DISTR"
SOURCE = "pur"           # the same records CDPR published; keep CDPR's source tag
PULLED = "2026-12-07"

# Permit sites from sites.docx (site id, name, size, PLSS). Parsed from the docx text too;
# this table is the expected content and is checked against the file.
# (application date, EPA reg no) -> app_id of the matching CDPR PUR 2024 row already in
# public.applications (checked 2026-12-07 by date, product, acres and owner 35243518540).
CDPR_APP_IDS = {
    ("2024-03-11", "34704-1080-AA"): "pur:2024:339732",    # FORFEIT 280
    ("2024-03-11", "34704-50045-AA"): "pur:2024:339698",   # REIGN
    ("2024-03-11", "34704-50077-AA"): "pur:2024:339699",   # GUNSMOKE
    ("2024-03-11", "524-343-AA"): "pur:2024:339700",       # RODEO AQUATIC HERBICIDE
    ("2024-03-12", "34704-1080-AA"): "pur:2024:339701",    # FORFEIT 280
    ("2024-03-12", "34704-50045-AA"): "pur:2024:339702",   # REIGN
    ("2024-03-12", "34704-50077-AA"): "pur:2024:339703",   # GUNSMOKE
    ("2024-03-12", "524-343-AA"): "pur:2024:339704",       # RODEO AQUATIC HERBICIDE
    ("2024-05-08", "10965-50006-ZA"): "pur:2024:1589238",  # RODENT BAIT CHLOROPHACINONE
}

EXPECTED_SITES = [
    ("1PA", "PAICINES RESERVOIR", "5 ACRES", "M14S06E11"),
    ("2HE", "HERNANDEZ RESERVOIR", "5 ACRES", "M18S10E01"),
    ("3SJ", "SAN JUSTO RESERVOIR", "5 ACRES", "M13S05E09"),
    ("4AL", "RIGHTS-OF-WAYS (COUNTYWIDE)", "20 ACRES", "M13S05E09"),
    ("5MA", "SAN BENITO COUNTY WATER DISTRICT", "4 ACRES", "M12S06E30"),
]


def sheet_rows(path, must_have):
    """Return (header, rows) of the first sheet whose header row contains must_have."""
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    for ws in wb.worksheets:
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
        for i, r in enumerate(rows):
            if any(isinstance(c, str) and c.strip() == must_have for c in r):
                hdr = [("" if c is None else str(c).strip()) for c in r]
                data = [r for r in rows[i + 1:] if any(c not in (None, "") for c in r)]
                return hdr, data
    raise SystemExit(f"no sheet with a '{must_have}' header in {os.path.basename(path)}")


def records(hdr, data):
    out = []
    for r in data:
        d = {}
        for j, h in enumerate(hdr):
            if not h or h in PII_COLS:
                continue
            v = r[j] if j < len(r) else None
            if h in d and d[h] not in (None, ""):
                continue          # repeated header (Document# appears twice); keep the first non-empty
            d[h] = v
        out.append(d)
    return out


def iso(v):
    if isinstance(v, datetime.datetime):
        return v.date().isoformat()
    if isinstance(v, datetime.date):
        return v.isoformat()
    return "" if v is None else str(v).strip()


def us_date(v):
    s = iso(v)
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    return f"{m.group(2)}/{m.group(3)}/{m.group(1)}" if m else s


def num(v):
    if v in (None, ""):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def split_trs(v):
    m = re.match(r"0*(\d+)\s*([NSEW])", str(v or "").strip().upper())
    return (m.group(1), m.group(2)) if m else (None, None)


def plss_centroid(mer, twp, rng, sec):
    t, td = split_trs(twp)
    g, gd = split_trs(rng)
    if not (t and g):
        return (None, None)
    lat, lon, _src = lib.plss_centroid(COUNTY_CD, mer, t, td, g, gd, str(sec).strip())
    return (lat, lon)


def find(raw_dir, pattern):
    hits = sorted(glob.glob(os.path.join(raw_dir, pattern)))
    return hits


def docx_text(path):
    import zipfile
    from xml.etree import ElementTree as ET
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    out = []
    for p in root.iter("{%s}p" % ns["w"]):
        t = " ".join("".join(x.text or "" for x in p.iter("{%s}t" % ns["w"])).split())
        if t:
            out.append(t)
    return out


def parse_sites(path):
    txt = docx_text(path)
    sites, i = [], 0
    while i < len(txt):
        m = re.match(r"Site ID:\s*(\w+)$", txt[i])
        if m and i + 3 < len(txt) and re.match(r"^[MSH]\d{2}[NS]\d{2}[EW]\d{2}$", txt[i + 3]):
            sites.append((m.group(1), txt[i + 1], txt[i + 2], txt[i + 3]))
        i += 1
    seen, uniq = set(), []
    for s in sites:
        if s not in seen:
            seen.add(s); uniq.append(s)
    return uniq


def pdf_text_chars(path):
    try:
        out = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, timeout=60)
        return len(out.stdout.decode("utf-8", "replace").strip())
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("raw_dir", help="folder holding the district's response files")
    ap.add_argument("--out", default=DEFAULT_OUT, help="output folder (default: data/incoming/2026-12/san-benito-cwd)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    summ = {"pulled": PULLED}

    # ---- permit use reports: read both, drop personal columns, compare ----
    pur_files = [p for p in find(a.raw_dir, "PermitUseReport*.xlsx")]
    if len(pur_files) != 2:
        raise SystemExit(f"expected 2 PermitUseReport*.xlsx, found {len(pur_files)}")
    per_file = {}
    for p in pur_files:
        hdr, data = sheet_rows(p, "Permit #")
        per_file[os.path.basename(p)] = records(hdr, data)
    names = sorted(per_file)
    key_cols = ["Permit #", "Site ID", "Site Location", "Site Name", "Meridian", "Township", "Range",
                "Section", "Application Date", "Application Time", "Commodity Code", "EPA Reg No",
                "Product Name", "Quantity Used", "Quantity Units", "Treated Amount", "Treated Units",
                "Appl. Method", "Document#"]
    def sig(r):
        return tuple(iso(r.get(c)) if "Date" in c else ("" if r.get(c) is None else str(r.get(c)).strip())
                     for c in key_cols)
    sigs = {n: [sig(r) for r in per_file[n]] for n in names}
    identical = sorted(sigs[names[0]]) == sorted(sigs[names[1]])
    summ["permit_reports"] = {
        "files": {n: len(per_file[n]) for n in names},
        "identical_after_pii_drop": identical,
    }
    if not identical:
        raise SystemExit("the two permit use reports differ; review before deduplicating")
    rows = per_file[names[0]]

    # dedupe within the file on the same key (defensive; none expected)
    seen, uniq = set(), []
    for r in rows:
        s = sig(r)
        if s in seen:
            continue
        seen.add(s); uniq.append(r)
    summ["permit_reports"]["rows_after_dedupe"] = len(uniq)

    # ---- permit sites ----
    sites = []
    for p in find(a.raw_dir, "sites.docx"):
        sites = parse_sites(p)
    if sites != EXPECTED_SITES:
        summ["permit_sites_note"] = "sites.docx content differs from the expected five sites"
    if not sites:
        sites = EXPECTED_SITES
    site_rows = []
    for sid, name, size, mtrs in sites:
        m = re.match(r"^([MSH])(\d{2}[NS])(\d{2}[EW])(\d{2})$", mtrs)
        lat, lon = plss_centroid(m.group(1), m.group(2), m.group(3), m.group(4))
        site_rows.append([sid, name, size, mtrs, lat, lon, "plss_section_centroid"])
    with open(os.path.join(a.out, "permit_sites_san_benito_cwd.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["site_id", "site_name", "site_size", "mtrs", "lat", "lon", "location_basis"])
        w.writerows(site_rows)
    summ["permit_sites"] = len(site_rows)

    # ---- normalized applications rows ----
    out_rows = []
    rep = collections.Counter()
    for r in uniq:
        year = int(iso(r["Application Date"])[:4])
        permit = re.sub(r"\D", "", str(r.get("Permit #") or ""))
        owner = f"{COUNTY_CD}{str(year)[2:]}{permit.zfill(7)}" if permit else None
        lat, lon = plss_centroid(r.get("Meridian"), r.get("Township"), r.get("Range"), r.get("Section"))
        doc = str(r.get("Document#") or "").strip()
        epa = str(r.get("EPA Reg No") or "").strip()
        # Reuse the CDPR app_id of the row already on the map for this line, so a later
        # insert (ON CONFLICT (app_id) DO NOTHING) cannot add a second copy.
        cdpr = CDPR_APP_IDS.get((iso(r["Application Date"]), epa))
        app_id = cdpr or f"sbcwd:{year}:{doc or iso(r['Application Date'])}:{str(r.get('Site ID') or '').strip()}:{epa}"
        acres = num(r.get("Treated Amount")) if str(r.get("Treated Units") or "").strip().upper() == "ACRES" else None
        act = str(r.get("Commodity Code") or "").split("-")[0].strip() or None
        land = lib.classify(owner=PERMITTEE, site=r.get("Commodity")) or "other"
        out_rows.append([app_id, SOURCE, REGION, us_date(r["Application Date"]), year, lat, lon, COUNTY,
                         land, owner, str(r.get("Product Name") or "").strip(), "", None, "",
                         lib.applic_method(r.get("Appl. Method")), act, None, "completed", None, PULLED, acres])
        rep[(iso(r["Application Date"]), str(r.get("Product Name")).strip())] += 1
    ids = collections.Counter(r[0] for r in out_rows)
    assert all(v == 1 for v in ids.values()), "app_id collision"
    with open(os.path.join(a.out, "applications_san_benito_cwd_2024.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLS)
        for r in out_rows:
            w.writerow(["" if v is None else v for v in r])
    summ["applications_csv_rows"] = len(out_rows)
    matched = sum(1 for r in out_rows if r[0].startswith("pur:"))
    summ["already_on_map_as_cdpr_pur"] = matched
    summ["new_rows_to_load"] = len(out_rows) - matched
    summ["applications_with_section"] = sum(1 for r in out_rows if r[5] is not None)
    summ["applications_with_ai_lbs"] = sum(1 for r in out_rows if r[12] is not None)

    # ---- monthly non-production summary ----
    mon = find(a.raw_dir, "MonthySummary*.xlsx") + find(a.raw_dir, "MonthlySummary*.xlsx")
    if mon:
        hdr, data = sheet_rows(mon[0], "Permit #")
        mrows = records(hdr, data)
        keep = [h for h in hdr if h and h not in PII_COLS]
        keep = list(dict.fromkeys(keep))
        with open(os.path.join(a.out, "monthly_summary_san_benito_cwd.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(keep)
            for r in mrows:
                w.writerow([iso(r.get(h)) if h in ("Month/Year",) else ("" if r.get(h) is None else r.get(h)) for h in keep])
        tot = collections.defaultdict(lambda: {"rows": 0, "quantity": 0.0, "applications": 0.0})
        months = []
        for r in mrows:
            mkey = iso(r.get("Month/Year"))[:7]
            months.append(mkey)
            k = (str(r.get("Product") or "").strip(), str(r.get("Quantity Units") or "").strip())
            tot[k]["rows"] += 1
            tot[k]["quantity"] += num(r.get("Quantity Used")) or 0
            tot[k]["applications"] += num(r.get("# Appl.")) or 0
        summ["monthly_summary"] = {
            "rows": len(mrows),
            "month_range": [min(months), max(months)] if months else None,
            "has_location": False,
            "totals_by_product": {f"{p} ({u})": {"rows": v["rows"], "quantity": round(v["quantity"], 3),
                                                "applications": int(v["applications"])}
                                  for (p, u), v in sorted(tot.items())},
        }

    # ---- PDFs: text layer check only ----
    pdfs = {}
    for p in find(a.raw_dir, "*.pdf"):
        n = pdf_text_chars(p)
        pdfs[os.path.basename(p)] = "image-only (no text layer)" if n == 0 else ("text layer" if n else "unknown")
    summ["pdfs"] = pdfs

    with open(os.path.join(a.out, "normalize_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summ, f, indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
