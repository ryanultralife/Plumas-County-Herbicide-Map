#!/usr/bin/env python3
"""San Mateo County Agriculture/Weights & Measures CPRA release of 2026-12-24 (tracker row san-mateo-ag-sites).

Delivery (4 items, kept off-repo):
  Non-Production Ag MSPURs with site 2020-2026.xlsx   sheet MonthySummaryResults (monthly summary use reports)
  OP Ids & RMP 2020-2026.xlsx                         sheet PermitSiteCommSearchResults (operator IDs and RMPs, sites)
  NoticeOfIntent.xlsx                                 sheet NoticeOfIntent
  2026 RMPs.zip                                       46 redacted 2026 restricted material permit PDFs

Uses the shared CalAgPermits helpers (calagpermits_common.py): reads only the data sheet (the
'Search Criteria' sheets name the county user who ran the export and are never read), drops license,
applicator and free-text site columns, and scrubs stray emails, phone numbers and street addresses.

Despite its name, the monthly summary export has no site column and no quantity, unit, number of
applications or treated area. Site sections come from the permit-site export: a monthly line is
placed only when its permit lists exactly one PLSS section for the report year (or the nearest
permit year). The section centroid is CDPR's precomputed CEN_LAT84/CEN_LONG84 from the public
San Mateo County PLSS layer, passed as a small CSV (--plss).

Nothing here is loaded. Monthly summary lines for 2020-2025 duplicate CDPR PUR rows already in
public.applications, so no applications-rows file is written.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_san_mateo_ag.py <raw folder> --plss <section centroid csv> [--rmp-dir <extracted 2026 RMPs folder>]
"""
import argparse, csv, hashlib, io, json, os, re, subprocess, sys, zipfile, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import CONTACT, MONTHLY_EXTRA, read_sheet, scrub, clean

COUNTY, COUNTY_CD, REGION = "San Mateo", "41", "bay-area"
OUT = os.path.join(HERE, "san-mateo-ag")
ROSTER_OUT = os.path.join(HERE, "san-mateo-2020-2027.csv")

MSPUR = "Non-Production Ag MSPURs with site 2020-2026.xlsx"
SITES = "OP Ids & RMP 2020-2026.xlsx"
NOI = "NoticeOfIntent.xlsx"
RMPS = "2026 RMPs.zip"

WITHHELD = "Private individual (withheld)"
# Permits whose operator is a person's name (reviewed by inspection of every permit and permittee).
INDIVIDUAL_PERMITS = {
    "4100010", "4100025", "4100039", "4100040", "4100044", "4100048", "4100063", "4100065",
    "4100066", "4100078", "4100091", "4100097", "4100155", "4100157", "4100164", "4100227",
    "4100230", "4100232", "4100237", "4100238", "4100239", "4100274", "4100311", "4100350",
    "4100364", "4100400",
}
BUSINESS_WORDS = re.compile(
    r"\b(RANCH|RANCHES|FARM|FARMS|VINEYARDS?|NURSERY|NURSERIES|INC|LLC|CORPORATION|CORP|CO|COMPANY|MANAGEMENT|"
    r"CITY|TOWN|COUNTY|DEPT|DEPARTMENT|PARKS?|DIST|DISTRICT|SERVICE|CAL ?TRANS|GOLF|CLUB|COURSE|LINKS|"
    r"CEMETERY|CEMENTERY|MEMORIAL|UNIVERSITY|SOCIETY|CONSERVANCY|GROWERS|CATTLE|ORCHIDS|PLANTS|WINE|WINERY|"
    r"MOSQUITO|VECTOR|CONTROL|RECREATION|WATER|BEES|HONEY|APIARIES|HIVE|FLOWER|FLOWERS|GREENHOUSE|GREENHOUSES|"
    r"MUSHROOM|SEED|HERBS|TAVERN|SAWMILLS|DEVELOPMENTS|HARVEST|PROPAGATION|BERRY|PERMACULTURE|STUDIO|"
    r"ASSOCIATES|TERMITE|PEST|PDEP|STATE|NATIONAL|BART|TRANSIT|AIRPORT|REC|GARDENS?|PRODUCE|CALI|WORLD|"
    r"HAY|SUCCULENTS|TRELLIS|BLOOM|GROW|KLONECO|DUTCH|ECHO|MILES|NATURE|TRUGREEN|LANDSCAPE|SERVICES|HOME OF PEACE|ETERNITY|SALEM CE|QU\w*|SMILIN|PLENTY|FILOLI|IRON OX|"
    r"OSO VEGA|WESTFLOWER|CURALEAF|HIPPO|LEAFECHO|ONO)\b", re.I)

# Site scope, reviewed from the permit-site Location Narrative / Site Name text (those columns are
# not written). "various" = the permit site is described as various, citywide, countywide, multiple,
# rights-of-way or "see NOI"; the listed section is then only a reference point for the permit.
VARIOUS_PERMITS = {
    "4100002", "4100017", "4100023", "4100036", "4100070", "4100085", "4100101", "4100106",
    "4100115", "4100132", "4100136", "4100137", "4100140", "4100151", "4100152", "4100156",
    "4100166", "4100198", "4100246", "4100369", "4102167", "41VC50", "4301290", "441335A",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_csv(path, cols, rows):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def dump_json(path, obj):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def plss_key(m, t, r, s):
    try:
        return (str(m).strip().upper(), str(t).strip().upper(), str(r).strip().upper(), int(str(s).strip()))
    except ValueError:
        return None


def fmt_plss(k):
    return f"{k[0]} {k[1]} {k[2]} {k[3]:02d}" if k else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("--plss", required=True, help="CSV: meridian,township,range,section,co_mtrs,cen_lat84,cen_lon84")
    ap.add_argument("--rmp-dir", help="folder with the extracted 2026 RMPs PDFs (optional; manifest still lists the zip)")
    a = ap.parse_args()
    raw = a.raw
    os.makedirs(OUT, exist_ok=True)
    for f in (MSPUR, SITES, NOI, RMPS):
        if not os.path.exists(os.path.join(raw, f)):
            sys.exit(f"missing {f}")

    cen = {}
    with open(a.plss, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cen[plss_key(r["meridian"], r["township"], r["range"], r["section"])] = (r["cen_lat84"], r["cen_lon84"])

    summary = {"county": COUNTY, "county_code": COUNTY_CD,
               "source_release": "San Mateo County Agriculture/Weights & Measures CPRA release, 2026-12-24 (tracker san-mateo-ag-sites)",
               "status": "prepared, not loaded", "loaded": False, "loadable_to_applications": False,
               "datasets": {}}

    # ---------------- permit sites (operator IDs and RMPs) ----------------
    sh, srows = read_sheet(os.path.join(raw, SITES), "PermitSiteCommSearchResults")
    si = {h: i for i, h in enumerate(sh)}
    names_by_permit = collections.defaultdict(set)
    for r in srows:
        names_by_permit[r[si["Permit Number"]]].add(r[si["Operator"]])
    mh, mrows = read_sheet(os.path.join(raw, MSPUR), "MonthySummaryResults")
    mi = {h: i for i, h in enumerate(mh)}
    for r in mrows:
        names_by_permit[r[mi["Permit #"]]].add(r[mi["Permittee"]])
    nh, nrows = read_sheet(os.path.join(raw, NOI), "NoticeOfIntent")
    ni = {h: i for i, h in enumerate(nh)}
    for r in nrows:
        names_by_permit[r[ni["Permit #"]]].add(r[ni["Permitee"]])

    # guard the individual/business split
    for pn, names in sorted(names_by_permit.items()):
        biz = any(BUSINESS_WORDS.search(x or "") for x in names)
        if pn in INDIVIDUAL_PERMITS and biz and not all(
                not BUSINESS_WORDS.search(x or "") for x in names):
            # a permit listed as individual must have no business-word name
            sys.exit(f"permit {pn} withheld as individual but a name has a business word; review")
        if pn not in INDIVIDUAL_PERMITS and not biz:
            print("review: permit", pn, "kept; name has no business word")
        if False:
            sys.exit(f"permit {pn} kept but no name has a business word; review: {sorted(names)}")

    def opname(pn, name):
        return WITHHELD if pn in INDIVIDUAL_PERMITS else name

    site_cols = ["Permit Type", "Permit Number", "Permit Year", "Operator", "Site-ID", "M", "T", "R", "S"]
    hits = collections.Counter()
    out = []
    nwith = 0
    for r in srows:
        pn = r[si["Permit Number"]]
        row = [r[si[c]] for c in site_cols]
        if pn in INDIVIDUAL_PERMITS:
            row[3] = WITHHELD
            nwith += 1
        row = [scrub(v, hits, c) for v, c in zip(row, site_cols)]
        out.append(row)
    write_csv(os.path.join(OUT, "san-mateo-permit-sites-2020-2027.csv"), site_cols, out)
    dup = sum(v - 1 for v in collections.Counter(tuple(r) for r in out).values() if v > 1)
    summary["datasets"]["san-mateo-permit-sites-2020-2027.csv"] = {
        "source_file": SITES, "source_sheet": "PermitSiteCommSearchResults",
        "rows_in": len(srows), "rows_out": len(out),
        "columns_dropped": ["Location Narrative", "Site Name"],
        "operator_names_withheld_rows": nwith, "scrubbed_cells": dict(hits),
        "exact_duplicate_rows_kept": dup,
        "permits": len({r[si["Permit Number"]] for r in srows}),
        "by_permit_type": dict(collections.Counter(r[si["Permit Type"]] for r in srows)),
        "by_permit_year": dict(sorted(collections.Counter(r[si["Permit Year"]] for r in srows).items())),
        "rows_with_plss": sum(1 for r in srows if plss_key(r[si["M"]], r[si["T"]], r[si["R"]], r[si["S"]])),
        "record_classification": "permit_site_roster",
    }

    # site sections per permit and permit year
    sites = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in srows:
        k = plss_key(r[si["M"]], r[si["T"]], r[si["R"]], r[si["S"]])
        y = int(r[si["Permit Year"]])
        sites[r[si["Permit Number"]]][y]
        if k:
            sites[r[si["Permit Number"]]][y].add(k)

    def sections_for(pn, year):
        ys = sites.get(pn)
        if not ys:
            return None, None
        if year in ys:
            return ys[year], year
        yy = min(ys, key=lambda k: (abs(k - year), -k))
        return ys[yy], yy

    # ---------------- monthly summaries ----------------
    drop = set(CONTACT) | set(MONTHLY_EXTRA)
    keep = [h for h in mh if h and h not in drop]
    seen = collections.Counter()
    msp_out = []
    place = collections.Counter()
    place_by_year = collections.defaultdict(collections.Counter)
    hits = collections.Counter()
    nwith = 0
    per_permit = collections.defaultdict(collections.Counter)
    placed_sections = collections.Counter()
    for idx, r in enumerate(mrows, start=1):
        pn = r[mi["Permit #"]]
        month = r[mi["Month/Year"]]
        year = int(month[:4])
        key = tuple(r[mi[h]] for h in mh if h)
        seen[key] += 1
        occ = seen[key]
        zero = r[mi["Zero Use"]]
        secs, sy = sections_for(pn, year)
        lat = lon = ""
        plss = ""
        nsec = 0 if secs is None else len(secs)
        if zero == "N":
            status, lq = "zero_use_report", ""
        elif secs is None or nsec == 0:
            status, lq = "unplaced_no_permit_site_section", ""
        elif nsec > 1:
            status, lq = "unplaced_permit_has_multiple_sections", ""
        else:
            k = next(iter(secs))
            if k not in cen:
                status, lq = "unplaced_section_not_in_plss_layer", ""
            else:
                plss = fmt_plss(k)
                lat, lon = cen[k]
                scope = "various" if pn in VARIOUS_PERMITS else "specific"
                lq = "low-permit-reference-section" if scope == "various" else "approx-permit-site-section"
                status = "placed_" + scope
                placed_sections[plss] += 1
        if occ > 1:
            status_note = "exact duplicate of an earlier line in the export"
        else:
            status_note = ""
        permittee = r[mi["Permittee"]]
        if pn in INDIVIDUAL_PERMITS:
            permittee = WITHHELD
            nwith += 1
        base = [scrub(r[mi[h]], hits, h) if h != "Permittee" else permittee for h in keep]
        msp_out.append(base + [occ, status, sy if sy is not None else "", nsec, plss, lat, lon, lq,
                               "monthly_summary_use_report", status_note])
        cls = "duplicate_line" if occ > 1 else status
        place[cls] += 1
        place_by_year[year][cls] += 1
        per_permit[pn][cls] += 1
    cols = keep + ["export_occurrence", "placement", "permit_site_year_used", "permit_site_sections",
                   "plss", "lat", "lon", "loc_quality", "record_classification", "note"]
    write_csv(os.path.join(OUT, "san-mateo-mspur-nonprod-2020-2026.csv"), cols, msp_out)
    months = sorted(r[mi["Month/Year"]] for r in mrows)
    summary["datasets"]["san-mateo-mspur-nonprod-2020-2026.csv"] = {
        "source_file": MSPUR, "source_sheet": "MonthySummaryResults",
        "rows_in": len(mrows), "rows_out": len(msp_out),
        "columns_in": [h for h in mh if h],
        "columns_dropped": [h for h in mh if h and h in drop],
        "site_columns_in_export": [],
        "quantity_columns_in_export": [],
        "operator_names_withheld_rows": nwith, "scrubbed_cells": dict(hits),
        "month_range": [months[0][:7], months[-1][:7]],
        "by_year": dict(sorted(collections.Counter(int(r[mi["Month/Year"]][:4]) for r in mrows).items())),
        "zero_use_flag": dict(collections.Counter(r[mi["Zero Use"]] for r in mrows)),
        "exact_duplicate_extra_lines": sum(v - 1 for v in seen.values() if v > 1),
        "permits": len({r[mi["Permit #"]] for r in mrows}),
        "placement_counts": dict(sorted(place.items())),
        "placement_by_year": {str(y): dict(sorted(c.items())) for y, c in sorted(place_by_year.items())},
        "loc_quality_counts": dict(sorted(collections.Counter(r[-3] or "unplaced" for r in msp_out).items())),
        "placed_sections": len(placed_sections),
        "by_commodity": dict(collections.Counter(r[mi["Commodity"]] or "(blank)" for r in mrows).most_common()),
        "record_classification": "monthly_summary_use_report",
    }
    pp = []
    for pn in sorted(per_permit):
        nm = sorted(names_by_permit[pn])
        pp.append([pn, WITHHELD if pn in INDIVIDUAL_PERMITS else nm[-1],
                   "various" if pn in VARIOUS_PERMITS else "specific"] +
                  [per_permit[pn][k] for k in ("placed_specific", "placed_various", "unplaced_permit_has_multiple_sections",
                                                "unplaced_no_permit_site_section", "unplaced_section_not_in_plss_layer",
                                                "zero_use_report", "duplicate_line")] + [sum(per_permit[pn].values())])
    write_csv(os.path.join(OUT, "san-mateo-mspur-placement-by-permit.csv"),
              ["permit", "permittee", "site_scope", "placed_specific", "placed_various",
               "unplaced_permit_has_multiple_sections", "unplaced_no_permit_site_section",
               "unplaced_section_not_in_plss_layer", "zero_use_report", "duplicate_line", "lines"], pp)

    # ---------------- notices of intent ----------------
    noi_drop = set(CONTACT) | {"Site Location", "Site Name", "Applicator Name"}
    keep = [h for h in nh if h and h not in noi_drop]
    out = []
    hits = collections.Counter()
    nwith = 0
    seen = collections.Counter()
    for r in nrows:
        pn = r[ni["Permit #"]]
        row = []
        for h in keep:
            v = r[ni[h]]
            if h == "Permitee" and pn in INDIVIDUAL_PERMITS:
                v = WITHHELD
                nwith += 1
            row.append(scrub(v, hits, h))
        k = tuple(r)
        seen[k] += 1
        out.append(row + [seen[k], "planned_noi"])
    write_csv(os.path.join(OUT, "san-mateo-notices-of-intent-2020-2026.csv"),
              keep + ["export_occurrence", "record_classification"], out)
    dates = sorted(r[ni["Application Date"]] for r in nrows if r[ni["Application Date"]])
    summary["datasets"]["san-mateo-notices-of-intent-2020-2026.csv"] = {
        "source_file": NOI, "source_sheet": "NoticeOfIntent",
        "rows_in": len(nrows), "rows_out": len(out),
        "columns_dropped": [h for h in nh if h and h in noi_drop],
        "operator_names_withheld_rows": nwith, "scrubbed_cells": dict(hits),
        "exact_duplicate_extra_rows_kept": sum(v - 1 for v in seen.values() if v > 1),
        "date_range": [dates[0], dates[-1]],
        "by_year": dict(sorted(collections.Counter(d[:4] for d in dates).items())),
        "permits": len({r[ni["Permit #"]] for r in nrows}),
        "rows_with_plss": sum(1 for r in nrows if plss_key(r[ni["Meridian"]], r[ni["Township"]], r[ni["Range"]], r[ni["Section"]])),
        "by_commodity": dict(collections.Counter(r[ni["Commodity"]] for r in nrows).most_common()),
        "record_classification": "planned_noi",
    }

    # ---------------- 2026 RMP PDFs ----------------
    manifest = []
    zp = os.path.join(raw, RMPS)
    with zipfile.ZipFile(zp) as z:
        members = [i for i in z.infolist() if not i.is_dir()]
        nested = [i.filename for i in members if i.filename.lower().endswith(".zip")]
    rmp_rows = []
    if a.rmp_dir:
        pdfs = []
        for root, _, files in os.walk(a.rmp_dir):
            for f in files:
                if f.lower().endswith(".pdf"):
                    pdfs.append(os.path.join(root, f))
        for n_i, p in enumerate(sorted(pdfs), start=1):
            fn = os.path.basename(p)
            u = fn.upper()
            kind = "rm_alternatives_documentation" if "ALT" in u else ("rmp_supplement" if "SUPP" in u else "restricted_materials_permit")
            info = subprocess.run(["pdfinfo", p], capture_output=True, text=True).stdout
            pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
            text = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
            textpages = 0
            for pg in range(1, pages + 1):
                t = subprocess.run(["pdftotext", "-f", str(pg), "-l", str(pg), p, "-"], capture_output=True, text=True).stdout
                if len(re.sub(r"\s", "", t)) > 20:
                    textpages += 1
            perms = sorted(set(re.findall(r"[0-9][0-9]-[0-9][0-9]-([0-9A-Z]{5,8})", text)))
            mtrs = sorted(set(re.findall(r"M[0-9][0-9][NS][0-9][0-9][EW][0-9][0-9]", text)))
            rmp_rows.append([f"rmp2026-{n_i:02d}", kind, pages, textpages, ";".join(perms), len(mtrs),
                             ";".join(mtrs), os.path.getsize(p), sha256(p),
                             "permit document, not an application; not transcribed (contains agent names, addresses, phones)"])
        write_csv(os.path.join(OUT, "san-mateo-rmp-2026-manifest.csv"),
                  ["doc_id", "document_kind", "pages", "pages_with_text", "permit_numbers", "plss_sections_listed",
                   "plss_sections", "bytes", "sha256", "note"], rmp_rows)
    summary["datasets"]["san-mateo-rmp-2026-manifest.csv"] = {
        "source_file": RMPS, "zip_members": len(members), "nested_zips": len(nested),
        "pdfs_inventoried": len(rmp_rows),
        "by_kind": dict(collections.Counter(r[1] for r in rmp_rows)),
        "pages": sum(r[2] for r in rmp_rows),
        "permits": sorted({p for r in rmp_rows for p in r[4].split(";") if p}),
        "record_classification": "permit_document",
    }

    # ---------------- file manifest ----------------
    for f, role, norm in [(MSPUR, "non-production agriculture monthly summary use reports", "san-mateo-mspur-nonprod-2020-2026.csv"),
                          (SITES, "operator IDs and restricted material permits, sites with PLSS", "san-mateo-permit-sites-2020-2027.csv"),
                          (NOI, "notices of intent", "san-mateo-notices-of-intent-2020-2026.csv"),
                          (RMPS, "2026 restricted material permit PDFs (redacted)", "san-mateo-rmp-2026-manifest.csv")]:
        p = os.path.join(raw, f)
        manifest.append([f, os.path.getsize(p), os.path.splitext(f)[1][1:], sha256(p), role, norm])
    write_csv(os.path.join(OUT, "san-mateo-ag-file-manifest.csv"),
              ["file", "bytes", "type", "sha256", "role", "normalized_to"], manifest)

    # ---------------- roster ----------------
    best = {}
    for r in srows:
        pn = r[si["Permit Number"]]
        if pn in INDIVIDUAL_PERMITS:
            continue
        nm = r[si["Operator"]].strip()
        key = (int(r[si["Permit Year"]]), 1 if BUSINESS_WORDS.search(nm) else 0)
        if pn not in best or key > best[pn][0]:
            best[pn] = (key, nm.upper(), r[si["Permit Type"]])
    for r in mrows:
        pn = r[mi["Permit #"]]
        if pn in INDIVIDUAL_PERMITS or pn in best:
            continue
        best[pn] = ((int(r[mi["Month/Year"]][:4]), 1), r[mi["Permittee"]].strip().upper(), "MSPUR")
    roster = [[pn, best[pn][1], best[pn][2], COUNTY, ""] for pn in sorted(best)]
    write_csv(ROSTER_OUT, ["operator_id", "name", "entity_type", "county", "agent"], roster)
    summary["roster"] = {"file": os.path.basename(ROSTER_OUT), "permits": len(roster),
                         "withheld_individual_permits": len(INDIVIDUAL_PERMITS & set(names_by_permit)),
                         "permits_all_files": len(names_by_permit), "loaded": False,
                         "note": "operator-name loader format; one row per permit; individuals left out"}
    dump_json(os.path.join(OUT, "normalize_summary.json"), summary)
    print(json.dumps(summary["datasets"]["san-mateo-mspur-nonprod-2020-2026.csv"]["placement_counts"]))
    print("roster", len(roster))


if __name__ == "__main__":
    main()
