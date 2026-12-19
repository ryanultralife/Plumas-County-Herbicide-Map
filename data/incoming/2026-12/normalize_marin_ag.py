#!/usr/bin/env python3
"""Marin County Department of Agriculture: permits, sites and commodities; permit conditions and
sites; and scanned notices of intent (records reply of 2026-12-18, items 1-4).

Delivery (3 files, kept off-repo):
  PermitsSitesCommodities-Marin-2020-present.xlsx   PermitSiteCommSearchResults
  PermitConditions-Sites-Marin-2020-present.xlsx    SitesConditionsSearchResults (+ empty condition-text sheet)
  Notices of Intent-Marin-2020-present.pdf          13 scanned pages, one DPR notice of intent per page,
                                                    no text layer

Uses the shared CalAgPermits helpers unchanged (calagpermits_common.py) for reading the data sheet,
dropping contact columns and scrubbing stray emails, phone numbers and street addresses. On top of
that, for this delivery:
  * Location Narrative and Site Name are dropped: they hold street addresses, and a few name people.
  * Operator names that are individuals are written as "Private individual (withheld)" and left out
    of the roster. Business, agency, ranch, farm and vineyard names are kept.
  * The notices of intent are handwritten forms. Tesseract OCR of the pages is too poor to parse, so
    the fields were transcribed by reading each page image; the transcription is embedded below and
    checked against the permit number, site ids and product on every run. Applicator name and
    address, submitter and receiver names, signatures and phone numbers are not transcribed.
    The PLSS section for each noticed site is joined from the permit-site export (same permit and
    site id); the section boxes on the forms themselves are blank.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_marin_ag.py <raw folder>
"""
import csv, hashlib, io, json, os, re, subprocess, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import CONTACT, read_sheet, write_clean, clean

COUNTY, COUNTY_CD = "Marin", "21"
OUT = os.path.join(HERE, "marin-ag")
ROSTER_OUT = os.path.join(HERE, "marin-2020-2027.csv")

SITES = "PermitsSitesCommodities-Marin-2020-present.xlsx"
CONDS = "PermitConditions-Sites-Marin-2020-present.xlsx"
NOIS = "Notices of Intent-Marin-2020-present.pdf"

WITHHELD = "Private individual (withheld)"
# Permits whose operator is a person's name (reviewed by inspection of all 82 permits).
INDIVIDUAL_PERMITS = {
    "2100005", "2100055", "2100093", "2100096", "2100120", "2100126", "2100143",
    "2100159", "2100175", "2100187", "2100190", "2100209", "2100213",
}
BUSINESS_WORDS = re.compile(
    r"\b(RANCH|RANCHES|FARM|FARMS|VINEYARDS?|NURSERY|INC|LLC|CORPORATION|CORP|CO|COMPANY|MGMT|MANAGEMENT|"
    r"MANAGMENT|CITY|TOWN|COUNTY|DEPT|DEPARTMENT|PARKS?|DIST|DISTRICT|SERVICE|CAL TRANS|GOLF|CLUB|COURSE|"
    r"CEMETERY|MEMORIAL|UNIVERSITY|SOCIETY|CONSERVANCY|STEWARDS|GROWERS|CATTLE|ORCHIDS|PLANTS|HARVEST|"
    r"WINE|SOUTH|DPW|MOSQUITO|VECTOR|CONTROL|RESTORATION|CONSERVA\w*|TRANSPORTAT\w*|RECREATION|WATER)\b", re.I)

DROP = set(CONTACT) | {"Location Narrative", "Site Name"}

# Notices of intent, one row per page, read from the page images (see module docstring).
# page, permit as written, permit, site ids, proposed date, proposed time, acres proposed,
# commodity/site, product, EPA reg no as written, rate, dilution, target pest, submitted date, confidence, flags
NOI_ROWS = [
    (1, "2100094", "2100094", "01 & 03", "2020-01-02", "9 AM", "100", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "1 pt/AC", "5 gal", "weeds/thistles", "2019-12-31", "high", "two sites on one notice"),
    (2, "21-20-2100094", "2100094", "03", "2020-12-23", "11 AM", "50", "PASTURELAND", "Nufarm Weedar 64", "71368-1-AA", "1 pt/AC", "5 gal", "thistle/weeds", "2020-12-22", "high", ""),
    (3, "21-20-2100094", "2100094", "01", "2021-12-23", "11 AM", "50", "PASTURELAND", "Nufarm Weedar 64", "71368-1-AA", "1 pt/AC", "5 gal", "thistle/weeds", "2021-12-22", "medium", "time handwritten small; read as 11 AM"),
    (4, "2100094", "2100094", "03", "2021-02-25", "7 AM", "60", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "1 pt/acre", "5 gal", "thistle/weeds", "2021-02-24", "high", ""),
    (5, "2100094", "2100094", "01", "2021-02-25", "7 AM", "60", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "1 pt/acre", "5 gal", "thistle/weeds", "2021-02-24", "high", ""),
    (6, "2100094", "2100094", "04", "2022-02-12", "12 PM", "90", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "1 pt/acre", "5 gal", "broadleaf weeds", "2022-02-10", "high", "dilution field also annotated 10 gal"),
    (7, "2100094", "2100094", "01", "2022-02-12", "12 PM", "150", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "1 pt/acre", "5 gal", "broadleaf weeds", "2022-02-10", "medium", "time overwritten on the form; read as 12 PM; dilution field also annotated 10 gal (AS)"),
    (8, "2100094", "2100094", "03", "2024-01-14", "", "40", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "3 pints per acre", "5 gallons", "weeds/thistle; perennial broadleaf weeds", "2024-01-11", "high", "typed form; actual date/time and actual acres marked X"),
    (9, "2100094", "2100094", "01", "2024-02-05", "6 AM", "30", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "2 pints per acre", "10 gallons", "weeds/thistle", "2024-02-02", "high", "typed form"),
    (10, "2100094", "2100094", "03", "2024-02-05", "6 AM", "50", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "2 pints per acre", "10 gallons", "weeds/thistle", "2024-02-02", "high", "typed form"),
    (11, "2100094", "2100094", "03", "2024-12-20", "3:00 PM", "40", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "1 pint per acre", "10 gallons", "weeds/thistle", "2024-12-18", "high", "typed form"),
    (12, "2100094", "2100094", "03", "2025-02-28", "9:00 AM", "40", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "1 pt/acre", "10 gal", "weeds/thistle", "2025-02-27", "high", "typed form"),
    (13, "2100094", "2100094", "01", "2025-02-28", "9:00 AM", "150", "PASTURELAND", "Nufarm Weedar 64", "71368-1", "1 pt/acre", "10 gal", "weeds/thistle", "2025-02-27", "high", "typed form"),
]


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


def write_csv(path, cols, rows):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def dump_json(path, obj):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    for f in (SITES, CONDS, NOIS):
        assert os.path.exists(os.path.join(raw, f)), f"missing {f}"

    summary = {"county": COUNTY, "county_code": COUNTY_CD,
               "source_release": "Marin County Department of Agriculture records reply, 2026-12-18 (items 1-4)",
               "status": "prepared, not loaded", "loaded": False, "files": {}, "datasets": {}}

    jobs = [
        dict(src=SITES, sheet="PermitSiteCommSearchResults", pcol="Permit Number", ncol="Operator",
             out="marin-permit-site-commodity-2020-2027.csv", expect=1278),
        dict(src=CONDS, sheet="SitesConditionsSearchResults", pcol="Permit #", ncol="Operator",
             out="marin-permit-conditions-sites-2020-2026.csv", expect=24),
    ]
    site_plss = collections.defaultdict(set)
    all_ops = {}
    for j in jobs:
        hdr, rows = read_sheet(os.path.join(raw, j["src"]), j["sheet"])
        assert len(rows) == j["expect"], f"{j['src']}: expected {j['expect']} rows, found {len(rows)}"
        pi, ni = hdr.index(j["pcol"]), hdr.index(j["ncol"])
        nwith = 0
        for r in rows:
            pn = r[pi].strip()
            all_ops.setdefault(pn, set()).add(r[ni].strip())
            if pn in INDIVIDUAL_PERMITS:
                r[ni] = WITHHELD
                nwith += 1
            if j["src"] == SITES:
                site_plss[(pn, r[hdr.index("Site-ID")].strip())].add(
                    (r[hdr.index("M")], r[hdr.index("T")], r[hdr.index("R")], str(r[hdr.index("S")])))
        keep, n, hits = write_clean(hdr, rows, DROP, os.path.join(OUT, j["out"]))
        yi = hdr.index("Permit Year")
        summary["datasets"][j["out"]] = {
            "source_file": j["src"], "source_sheet": j["sheet"], "rows_in": len(rows), "rows_out": n,
            "columns_dropped": [h for h in hdr if h and h in DROP],
            "unnamed_empty_columns_not_written": sum(1 for h in hdr if not h),
            "columns_kept": keep, "scrubbed_cells": hits, "operator_names_withheld_rows": nwith,
            "permits": len({r[pi] for r in rows if r[pi]}),
            "by_permit_year": dict(sorted(collections.Counter(str(r[yi]) for r in rows).items())),
        }
        j["rows"] = rows
        print(COUNTY, j["out"], n, "rows", flush=True)

    # guard the individual/business split
    for pn, names in all_ops.items():
        biz = any(BUSINESS_WORDS.search(x) for x in names)
        if pn in INDIVIDUAL_PERMITS and biz:
            sys.exit(f"permit {pn} withheld as individual but name has a business word; review")
        if pn not in INDIVIDUAL_PERMITS and not biz:
            sys.exit(f"permit {pn} kept but name has no business word; review")

    # roster: one row per kept permit, name from the latest version date in the permit-site export
    hdr, rows = read_sheet(os.path.join(raw, SITES), "PermitSiteCommSearchResults")
    ih = {h: i for i, h in enumerate(hdr)}
    best = {}
    for r in rows:
        pn = r[ih["Permit Number"]].strip()
        if pn in INDIVIDUAL_PERMITS:
            continue
        key = (r[ih["Permit Year"]], r[ih["Version Date"]], int(r[ih["Version"]] or 0))
        if pn not in best or key > best[pn][0]:
            best[pn] = (key, r[ih["Operator"]].strip().upper(), r[ih["Permit Type"]])
    roster = [[pn, best[pn][1], best[pn][2], COUNTY, ""] for pn in sorted(best)]
    write_csv(ROSTER_OUT, ["operator_id", "name", "entity_type", "county", "agent"], roster)
    summary["roster"] = {"file": os.path.basename(ROSTER_OUT), "permits": len(roster),
                         "withheld_individual_permits": len(INDIVIDUAL_PERMITS),
                         "permits_all_files": len(all_ops), "loaded": False,
                         "note": "operator-name loader format; enrich_operator_names.py picks up data/incoming/<month>/*.csv"}

    # notices of intent
    pages, text_pages = pdf_pages(os.path.join(raw, NOIS))
    assert pages == 13 and len(NOI_ROWS) == 13, (pages, len(NOI_ROWS))
    cols = ["source_page", "document_type", "extraction_method", "permit_number_as_written", "permit_number",
            "operator_name", "site_ids", "meridian", "township", "range", "section", "section_source",
            "proposed_date", "proposed_time", "acres_proposed", "commodity_site", "product",
            "epa_reg_number_as_written", "total_product_used", "rate", "dilution", "target_pest",
            "application_method", "submitted_date", "record_classification", "confidence", "flags"]
    out = []
    for (pg, pw, pn, sites, dt, tm, ac, com, prod, epa, rate, dil, pest, sub, conf, flags) in NOI_ROWS:
        ids = [s.strip() for s in sites.split("&")]
        plss = []
        for s in ids:
            got = site_plss.get((pn, s))
            assert got and len(got) == 1, f"page {pg}: site {s} PLSS lookup {got}"
            plss.append(next(iter(got)))
        secs = "; ".join(p[3] for p in plss)
        mtrs = {(p[0], p[1], p[2]) for p in plss}
        assert len(mtrs) == 1
        m, t, rg = next(iter(mtrs))
        out.append([pg, "dpr_enf_noi_form", "manual transcription from page image (handwritten/typed scan; OCR not usable)",
                    pw, pn, "DOLCINI, E.J. RANCH", sites, m, t, rg, secs,
                    "joined from permit-site export on permit and site id (section boxes on the form are blank)",
                    dt, tm, ac, com, prod, epa, "", rate, dil, pest, "ground", sub,
                    "planned_noi", conf, flags])
    write_csv(os.path.join(OUT, "marin-notices-of-intent-2020-2025.csv"), cols, out)
    summary["datasets"]["marin-notices-of-intent-2020-2025.csv"] = {
        "source_file": NOIS, "pages": pages, "pages_with_text_layer": text_pages, "rows_out": len(out),
        "permits": sorted({r[4] for r in out}),
        "by_proposed_year": dict(sorted(collections.Counter(r[12][:4] for r in out).items())),
        "by_confidence": dict(sorted(collections.Counter(r[25] for r in out).items())),
        "total_product_used_blank_on_all_forms": all(r[18] == "" for r in out),
        "not_transcribed": ["applicator name and address", "submitted by / received by names and signatures",
                            "phone numbers", "location (street address)", "received-stamp dates"],
    }

    # manifest
    import openpyxl
    manifest = []
    for f, role, norm in [(SITES, "items 1 and 4: permits, sites and commodities", jobs[0]["out"]),
                          (CONDS, "item 2: permit conditions and sites", jobs[1]["out"])]:
        wb = openpyxl.load_workbook(os.path.join(raw, f), read_only=True)
        sheets = "; ".join(f"{ws}: {wb[ws].max_row} rows incl. header" for ws in wb.sheetnames)
        wb.close()
        p = os.path.join(raw, f)
        manifest.append([f, os.path.getsize(p), "xlsx", sheets, "", sha256(p), role, norm])
    p = os.path.join(raw, NOIS)
    manifest.append([NOIS, os.path.getsize(p), "pdf", f"{pages} pages", "no (scanned)" if not text_pages else f"{text_pages} pages",
                     sha256(p), "item 3: notices of intent, scanned", "marin-notices-of-intent-2020-2025.csv"])
    write_csv(os.path.join(OUT, "marin-ag-file-manifest.csv"),
              ["file", "bytes", "type", "pages_or_rows", "text_layer", "sha256", "role", "normalized_to"], manifest)

    summary["classification"] = {
        "marin-permit-site-commodity-2020-2027.csv": "permit_site_roster (permitted sites and commodities; not use records)",
        "marin-permit-conditions-sites-2020-2026.csv": "permit_site_roster (permit conditions on sites; not use records)",
        "marin-notices-of-intent-2020-2025.csv": "planned_noi (planned applications, not reported use)",
    }
    summary["loadable_to_applications"] = False
    summary["load_note"] = ("No dataset here is a pesticide use record. Permit sites and conditions describe what is "
                            "permitted, and notices of intent describe planned applications. None is proposed for "
                            "public.applications. The roster is an operator-name candidate only and is not loaded.")
    dump_json(os.path.join(OUT, "normalize_summary.json"), summary)
    print(json.dumps({"roster": summary["roster"], "noi": summary["datasets"]["marin-notices-of-intent-2020-2025.csv"]}, indent=1))


if __name__ == "__main__":
    main()
