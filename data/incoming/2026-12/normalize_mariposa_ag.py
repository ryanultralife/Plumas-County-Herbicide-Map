#!/usr/bin/env python3
"""Mariposa County Department of Agriculture: permit sites and commodities, restricted-material
permit list, notices of intent, and an inventory of the restricted-material permit PDFs
(records request #26-1705, released 2026-12-16).

Delivery (25 files, kept off-repo):
  '1. PermitsSitesCommodities Export Redacted 12 10 2026.xlsx'  PermitSiteCommSearchResults
  '2. RMPs PermitSearchResults Redacted 12 11 2026.xlsx'        Permit Search Results
  '3. NoticeOfIntent Export Redacted 12 10 2026.xlsx'           NoticeOfIntent
  21 restricted-material permit PDFs (page 1, and page 2 on some, are images with no text layer)
  '4. Non-Production.pdf'  the county's statement that it keeps no non-production site details

Uses the shared CalAgPermits helpers unchanged (calagpermits_common.py): only the data sheet is
read, personal contact and individual-identifier columns are dropped, and stray emails, phone
numbers and street addresses in kept columns are blanked. On top of that, for this delivery,
permittee names that are individuals, that match the county export user, or that are named after
a street address are blanked in every output and left out of the roster. Business, agency and
ranch/farm operator names are kept, as in the other county rosters.

The permit PDFs are inventoried (pages, pages with a text layer, sha256) but not transcribed:
their site lists repeat the permit-site export, and several site-list pages are images.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_mariposa_ag.py <raw folder>
"""
import csv, glob, hashlib, io, json, os, re, subprocess, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import (CONTACT, read_sheet, write_clean, roster, write_roster,
                                 year_counts, clean)

COUNTY, COUNTY_CD = "Mariposa", "22"
OUT = os.path.join(HERE, "mariposa")
ROSTER_OUT = os.path.join(HERE, "mariposa-2020-2027.csv")

SITES = "1. PermitsSitesCommodities Export Redacted 12 10 2026.xlsx"
RMPS = "2. RMPs PermitSearchResults Redacted 12 11 2026.xlsx"
NOIS = "3. NoticeOfIntent Export Redacted 12 10 2026.xlsx"
NONPROD = "4. Non-Production.pdf"

# Business, agency, ranch, farm, vineyard and similar operator names, kept under the existing
# roster rules. Every other permittee in this delivery is an individual (a person's name) and is
# withheld. Reviewed by inspection of all 100 permit numbers.
BUSINESS_PERMITS = {
    "2200067",  # district agricultural association
    "2200077",  # vineyards
    "2200103",  # ranch
    "2200122",  # ranch
    "2200123",  # pest control business
    "2200126",  # gardens
    "2200137",  # ranch
    "2200152",  # association
    "2200275",  # ranch
    "2200320",  # vineyard
    "2200437",  # farm
    "2200439",  # conservancy
    "2200442",  # ranch
    "2200451",  # ranch
    "2200462",  # trust
    "2200470",  # cider business
    "2200488",  # county department
    "2200511",  # ranch
    "220492",   # farms, inc.
    "2400204",  # irrigation district
    "2402017",  # farms
    "5515295",  # federal agency
}
# Permittee names that match the county export user named on the Search Criteria sheets.
# (Also an individual permittee, so withheld on both grounds.) Filled in at run time from the sheets.
EXPORT_USER_MATCH = set()

BUSINESS_WORDS = re.compile(r"\b(RANCH|FARM|FARMS|VINEYARDS?|GARDENS?|ASSN|ASSOCIATION|DIST|DISTRICT|"
                            r"CONSERVANCY|TRUST|CIDER|INC|LLC|CO|COMPANY|CORP|PEST|CONTROL|SERVICE|"
                            r"PUBLIC WORKS|COUNTY|AGENCY|AUTHORITY|CLUB|ESTATE|WINERY|ORCHARDS?)\b", re.I)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_pages(path):
    info = subprocess.run(["pdfinfo", path], capture_output=True, text=True, check=True).stdout
    n = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    t = 0
    for p in range(1, n + 1):
        txt = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), path, "-"],
                             capture_output=True, text=True, check=True).stdout
        if len(re.sub(r"\s", "", txt)) > 20:
            t += 1
    return n, t


def search_criteria_users(path):
    """Read the export user only to compare permittee names against it; never written."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    users = set()
    if "Search Criteria" in wb.sheetnames:
        for r in wb["Search Criteria"].iter_rows(values_only=True):
            if r and clean(r[0]) == "User:" and len(r) > 1 and r[1]:
                users.add(clean(r[1]))
    wb.close()
    return users


def norm_person(s):
    return " ".join(sorted(re.sub(r"[^a-z ]", " ", s.lower()).replace(",", " ").split()))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)

    files = sorted(os.listdir(raw))
    pdfs = sorted(f for f in files if f.endswith("RMP_Redacted.pdf"))
    assert len(files) == 25, f"expected 25 files, found {len(files)}"
    assert len(pdfs) == 21, f"expected 21 RMP PDFs, found {len(pdfs)}"
    for f in (SITES, RMPS, NOIS, NONPROD):
        assert f in files, f"missing {f}"

    # county export users named on the Search Criteria sheets (kept in memory only)
    users = set()
    for f in (SITES, RMPS, NOIS):
        users |= search_criteria_users(os.path.join(raw, f))
    user_keys = {norm_person(u) for u in users if " " in u}

    jobs = [
        dict(src=SITES, sheet="PermitSiteCommSearchResults", pcol="Permit Number", ncol="Operator",
             ycol="Permit Year", tcol="Permit Type", out="mariposa-permit-site-commodity.csv"),
        dict(src=RMPS, sheet="Permit Search Results", pcol="Permit Number", ncol="Operator",
             ycol="Permit Year", tcol="Permit Type", out="mariposa-rmp-permit-list.csv"),
        dict(src=NOIS, sheet="NoticeOfIntent", pcol="Permit #", ncol="Permitee",
             ycol="Application Date", tcol=None, out="mariposa-notice-of-intent.csv"),
    ]

    all_permits = collections.defaultdict(set)
    loaded = []
    for j in jobs:
        hdr, rows = read_sheet(os.path.join(raw, j["src"]), j["sheet"])
        j["hdr"], j["rows"] = hdr, rows
        for r in rows:
            all_permits[r[hdr.index(j["pcol"])].strip()].add(r[hdr.index(j["ncol"])].strip())

    withheld = {}
    for pn, names in all_permits.items():
        if any(norm_person(n) in user_keys for n in names):
            EXPORT_USER_MATCH.add(pn)
        if pn in EXPORT_USER_MATCH:
            withheld[pn] = "matches county export user"
        elif pn not in BUSINESS_PERMITS:
            withheld[pn] = "individual"
    # guard: a permit listed as business must not look like a person, and vice versa
    for pn, names in all_permits.items():
        biz = any(BUSINESS_WORDS.search(n) for n in names)
        if pn in BUSINESS_PERMITS and not biz:
            sys.exit(f"business permit {pn} has no business word; review")
        if pn not in BUSINESS_PERMITS and biz:
            sys.exit(f"permit {pn} withheld as individual but name has a business word; review")

    summary = {"county": COUNTY, "request": "#26-1705", "status": "not loaded", "files": {}}
    merged = {}
    for j in jobs:
        hdr, rows = j["hdr"], j["rows"]
        pi, ni = hdr.index(j["pcol"]), hdr.index(j["ncol"])
        nwith = 0
        for r in rows:
            if r[pi].strip() in withheld:
                r[ni] = ""
                nwith += 1
        keep, n, hits = write_clean(hdr, rows, CONTACT, os.path.join(OUT, j["out"]))
        best, dropped = roster(hdr, rows, j["pcol"], j["ncol"], j["ycol"], j["tcol"],
                               "NOI permittee" if j["tcol"] is None else "")
        for pn, b in best.items():
            merged.setdefault(pn, b)
        info = {"source_file": j["src"], "source_sheet": j["sheet"], "rows_in": len(rows),
                "rows_out": n, "columns_dropped": [h for h in hdr if h and h in CONTACT],
                "unnamed_empty_columns_not_written": sum(1 for h in hdr if not h),
                "columns_kept": keep, "scrubbed_cells": hits,
                "names_withheld_rows": nwith,
                "permits": len({r[pi] for r in rows if r[pi]}),
                "by_year": year_counts(hdr, rows, j["ycol"]),
                "roster_permits_before_withholding": len(best), "roster_dropped_test_ids": dropped}
        summary["files"][j["out"]] = info
        print(COUNTY, j["out"], n, "rows", flush=True)

    for pn in list(merged):
        if pn in withheld:
            del merged[pn]
    summary["roster"] = {"file": os.path.basename(ROSTER_OUT), **write_roster(merged, COUNTY, ROSTER_OUT)}

    # manifest
    manifest = []
    for f in (SITES, RMPS, NOIS):
        import openpyxl
        wb = openpyxl.load_workbook(os.path.join(raw, f), read_only=True, data_only=True)
        sheets = wb.sheetnames
        wb.close()
        j = next(x for x in jobs if x["src"] == f)
        manifest.append({"file": f, "type": "xlsx", "pages_or_rows": f"{len(j['rows'])} data rows",
                         "pages_with_text_layer": "", "sha256": sha256(os.path.join(raw, f)),
                         "content": f"CalAgPermits export; sheets: {', '.join(s if s != 'Search Criteria' else 'Search Criteria (not read into outputs)' for s in sheets)}",
                         "normalized_to": j["out"]})
    pdf_ops = set()
    for f in pdfs:
        m = re.match(r"^(\d+)\s+(.+?)\s+(\d{4}(?:_\d{4})?)\s+RMP_Redacted\.pdf$", f)
        pn, nm, yr = m.group(1), m.group(2), m.group(3)
        pdf_ops.add(pn)
        n, t = pdf_pages(os.path.join(raw, f))
        label = f if pn in BUSINESS_PERMITS else f"{pn} [individual permittee name withheld] {yr} RMP_Redacted.pdf"
        manifest.append({"file": label, "type": "pdf", "pages_or_rows": f"{n} pages",
                         "pages_with_text_layer": t, "sha256": sha256(os.path.join(raw, f)),
                         "content": f"restricted-material permit {pn}, permit year {yr.replace('_', '/')}; "
                                    "page 1 (permit face) is an image" + ("; page 2 is an image" if t < n - 1 else ""),
                         "normalized_to": "inventory only (not transcribed)"})
    n, t = pdf_pages(os.path.join(raw, NONPROD))
    manifest.append({"file": NONPROD, "type": "pdf", "pages_or_rows": f"{n} pages",
                     "pages_with_text_layer": t, "sha256": sha256(os.path.join(raw, NONPROD)),
                     "content": "county statement: no records of non-production site or location details "
                                "linked to the monthly summary reports; points to the other files",
                     "normalized_to": "none (no data rows)"})
    cols = ["file", "type", "pages_or_rows", "pages_with_text_layer", "sha256", "content", "normalized_to"]
    with io.open(os.path.join(OUT, "mariposa-file-manifest.csv"), "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(manifest)

    reasons = collections.Counter(withheld.values())
    summary["manifest"] = {"file": "mariposa-file-manifest.csv", "files": len(manifest),
                           "rmp_pdfs": len(pdfs), "rmp_pdf_operators": len(pdf_ops),
                           "rmp_pdf_pages": sum(int(m["pages_or_rows"].split()[0]) for m in manifest if m["type"] == "pdf" and m["file"] != NONPROD),
                           "rmp_pdf_pages_with_text_layer": sum(m["pages_with_text_layer"] for m in manifest if m["type"] == "pdf" and m["file"] != NONPROD)}
    summary["permits_all_files"] = len(all_permits)
    summary["withheld"] = {"permits": len(withheld), "by_reason": dict(reasons),
                           "note": "names blanked in every output; permits left out of the roster; rows kept"}
    summary["business_permits_kept"] = len([p for p in all_permits if p not in withheld])
    json.dump(summary, open(os.path.join(OUT, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps({k: summary[k] for k in ("manifest", "permits_all_files", "withheld", "roster")}, indent=1))


if __name__ == "__main__":
    main()
