#!/usr/bin/env python3
"""Prepare Sonoma County Agricultural Commissioner 2026 use reports for loading.

Follows ../madera-ag-2026-12-29/normalize_madera_ag.py and the status rules in
../ca1-county-ag-2026/README.md.

Inputs (kept outside git):
  PURs 2026.xlsx, MSPURs 2026.xlsx     the county release
  PURs 2025.xlsx                      county 2025 export, used only for the rate-per-acre screen
  CDPR Sonoma files 2020-2025 and the CDPR product table, used only for rates and
  the manufacturing-use flag (see README)

Outputs go to the git-ignored data/raw/county-pur/sonoma/:
  sonoma-2026-rows.csv        rows for public.applications (source cpra-sonoma-ag)
  sonoma-late-filed-rows.csv  late-filed 2020-2024 rows for staging.pending_applications
  sonoma-load-input.tsv       2026 rows with owner ids, for make_load_sql.py only
  sonoma-pending-input.tsv    late-filed rows with owner ids, for make_load_sql.py only
The committed outputs beside this script hold no names, permit numbers, license
numbers or site ids: normalize_summary.json, line-decisions.json,
sonoma-2026-monthly-summary.json, card_data.json, amount-withheld.csv,
outliers_for_county.md.

Usage: python3 normalize_sonoma_ag.py <release_dir> <cdpr_dir>
"""
import csv, datetime, glob, hashlib, json, os, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scraper"))
import lib

SOURCE = "cpra-sonoma-ag"
PENDING_SOURCE = "cpra-sonoma-ag-late-filed"
CC, COUNTY, REGION = "49", "Sonoma", "bay-area"
RAW = ROOT / "data" / "raw" / "county-pur" / "sonoma"
csv.field_size_limit(10**9)

UNIT = {"Ounce": "OZ", "Ounces": "OZ", "Pounds": "LB", "Pound": "LB", "Gallon": "GA", "Gallons": "GA",
        "Quart": "QT", "Pint": "PT", "Milliliters": "ML", "Grams": "GR", "Liters": "LI", "Kilograms": "KG",
        "Tons": "TN", "": ""}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
NOT_YET = {"OK/SUB", "OK/CTY", "OK/DPR"}
OUTLIER_RATIO = 20  # product per acre at least 20x the 2025 county median for the same registration and unit


def h(v):
    v = "" if v is None else str(v).strip().upper()
    return hashlib.sha1(("sonoma-sd141|" + v).encode()).hexdigest()[:12] if v else ""


def s(v):
    if v is None:
        return ""
    if isinstance(v, datetime.datetime):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, (datetime.date,)):
        return v.isoformat()
    return str(v).strip()


def read_xlsx(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet]
    it = ws.iter_rows(values_only=True)
    header = [s(c) for c in next(it)]
    out = []
    for i, row in enumerate(it, start=2):
        if row is None or all(c is None or str(c).strip() == "" for c in row):
            continue
        d = {header[j]: row[j] for j in range(min(len(header), len(row))) if header[j]}
        d["_row"] = i
        out.append(d)
    wb.close()
    return out


def fnum(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return None


def app_date(r, year):
    sd, ed = s(r.get("Application Start Date"))[:10], s(r.get("Application End Date"))[:10]
    if sd and sd[:4] == year:
        return sd
    if ed and ed[:4] == year:
        return ed
    return sd or ed


def status(r):
    return f"{s(r.get('Rpt Status'))}/{s(r.get('Sub Status'))}"


# ---------- rates ----------
def load_rates(cdpr):
    rates = {}
    for f in sorted(glob.glob(str(HERE.parent / "*" / "dpr-ai-rates.csv"))):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            rates.setdefault((r["reg_no"].strip().upper(), r["unit"].strip()),
                             {"rate": fnum(r["lbs_ai_per_unit"]), "ai": r["active_ingredient"].strip(),
                              "product": r["product"].strip(), "basis": r["basis"].strip()})
    products = {}
    for r in csv.DictReader(open(cdpr / "PRODUCT_2023.txt", encoding="latin-1")):
        products[r["prodno"].strip()] = (r["show_regno"].strip().upper(), r["product_name"].strip(), r["mfg_ref_sw"].strip())
    mfg = {v[0]: v[2] for v in products.values()}
    obs, obs25 = defaultdict(list), defaultdict(list)
    names = {}

    def add(reg, unit, qty, lbs, year, name):
        q = fnum(qty)
        if q and q > 0:
            obs[(reg, unit)].append(lbs / q)
            if year == "2025":
                obs25[(reg, unit)].append(lbs / q)
        names.setdefault(reg, name)

    for y in range(2020, 2025):
        uses = {}
        for r in csv.DictReader(open(cdpr / f"udc{str(y)[2:]}_49.txt", encoding="latin-1")):
            u = r["use_no"]
            cc = fnum(r["chem_code"])
            lbs = fnum(r["lbs_chm_used"]) or 0.0
            if cc is None or cc <= 0:
                lbs = 0.0
            if u not in uses:
                p = products.get(r["prodno"].strip(), ("", "", ""))
                uses[u] = [p[0], r["unit_of_meas"].strip(), r["amt_prd_used"], 0.0, p[1]]
            uses[u][3] += lbs
        for reg, unit, qty, lbs, name in uses.values():
            add(reg, unit, qty, lbs, str(y), name)
    uses = {}
    for r in csv.DictReader(open(cdpr / "pur2025_49.csv", encoding="utf-8", errors="replace")):
        u = r["USE_NO"]
        cc = fnum(r["CHEM_CODE"])
        lbs = fnum(r["LBS_CHM_USED"]) or 0.0
        if cc is None or cc <= 0:
            lbs = 0.0
        if u not in uses:
            uses[u] = [r["REG_NO"].strip().upper(), r["UNIT_OF_MEAS"].strip(), r["AMT_PRD_USED"], 0.0, r["PRODUCT_NAME"].strip()]
        uses[u][3] += lbs
    for reg, unit, qty, lbs, name in uses.values():
        add(reg, unit, qty, lbs, "2025", name)
    return rates, obs, obs25, mfg, names


def pounds(rates, obs, obs25, reg, unit, qty):
    """Returns (lbs or None, basis, ingredient)."""
    k = (reg.upper(), UNIT.get(unit, unit))
    q = fnum(qty)
    if q is None:
        return None, "no_quantity", ""
    if k in rates:
        rt = rates[k]
        if not rt["ai"] or not rt["rate"]:
            return None, "adjuvant_no_active_ingredient", ""
        return round(rt["rate"] * q, 6), rt["basis"], rt["ai"]
    for table, basis in ((obs25, "cdpr2025_sonoma_observed"), (obs, "cdpr2020_2024_sonoma_observed")):
        if k in table:
            m = statistics.median(table[k])
            if m <= 0:
                return None, "adjuvant_no_active_ingredient", ""
            return round(m * q, 6), basis, ""
    return None, "no_rate", ""


def product_name(rates, names, reg):
    for (r, _), v in rates.items():
        if r == reg.upper() and v["product"]:
            return v["product"]
    return names.get(reg.upper(), "")


def centroid(plss):
    m = re.fullmatch(r"([A-Z])(\d{2})([NS])(\d{2})([EW])(\d{2})", plss)
    if not m:
        return None, None, None
    return lib.plss_centroid(CC, *m.groups())


def main():
    release, cdpr = Path(sys.argv[1]), Path(sys.argv[2])
    RAW.mkdir(parents=True, exist_ok=True)
    rates, obs, obs25, mfg, names = load_rates(cdpr)
    decisions = {}

    # ---------- 2026 permit use reports ----------
    pur = read_xlsx(release / "PURs 2026.xlsx", "PermitUseReport")
    decisions["pur_2026_lines"] = len(pur)
    keys_no_time = ["Permit #", "Violation Permit", "Site ID", "Site District", "Block ID", "Source", "Meridian",
                    "Township", "Range", "Section", "Application Start Date", "Application End Date", "Commodity Code",
                    "Commodity", "EPA Reg No", "Product Name", "Restricted", "Registration Expired", "Quantity Used",
                    "Quantity Units", "Treated Amount", "Treated Units", "Appl. Method", "Document#", "Submitted Date",
                    "Time Stamp Date", "Rpt Status", "Sub Status"]
    seen, dup = set(), set()
    for r in pur:
        k = tuple(s(r.get(c)) for c in keys_no_time)
        if k in seen:
            dup.add(r["_row"])
        seen.add(k)

    groups = defaultdict(list)
    for r in pur:
        if s(r.get("Rpt Status")) == "ACC" and r["_row"] not in dup:
            groups[(h(r.get("Permit #")), h(r.get("Site ID")), app_date(r, "2026"), s(r.get("EPA Reg No")),
                    s(r.get("Quantity Used")), s(r.get("Treated Amount")))].append(r)
    reentered, unsettled = set(), set()
    for v in groups.values():
        if len(v) < 2:
            continue
        v.sort(key=lambda r: r["_row"])
        for i, r in enumerate(v[1:], 1):
            same = [p for p in v[:i] if s(p.get("Document#")) == s(r.get("Document#"))
                    and s(p.get("Application Start Time")) == s(r.get("Application Start Time"))
                    and s(p.get("Application End Time")) == s(r.get("Application End Time"))]
            if not same:
                continue
            diffs = {c for c in keys_no_time if c not in ("Permit #", "Site ID") and s(same[0].get(c)) != s(r.get(c))}
            if diffs <= {"Time Stamp Date"}:
                reentered.add(r["_row"])
            elif diffs <= {"Commodity Code", "Commodity", "Time Stamp Date"}:
                unsettled.add(r["_row"])

    acc_pm = {(h(r.get("Permit #")), app_date(r, "2026")[:7]) for r in pur
              if s(r.get("Rpt Status")) == "ACC" and r["_row"] not in dup}
    dec = {}
    for r in pur:
        st = status(r)
        if r["_row"] in dup:
            dec[r["_row"]] = "duplicate_resubmission"
        elif r["_row"] in reentered:
            dec[r["_row"]] = "duplicate_same_document_reentered"
        elif s(r.get("Rpt Status")) == "ACC":
            dec[r["_row"]] = "load_unsettled_repeat_commodity" if r["_row"] in unsettled else "load_accepted"
        elif st in NOT_YET or st == "REJ/DPR":
            if (h(r.get("Permit #")), app_date(r, "2026")[:7]) in acc_pm:
                dec[r["_row"]] = "superseded_by_accepted_report"
            elif not s(r.get("Quantity Used")) or not s(r.get("EPA Reg No")) or not s(r.get("Quantity Units")):
                dec[r["_row"]] = "incomplete"
            else:
                dec[r["_row"]] = "load_rejected_no_accepted_report" if st == "REJ/DPR" else "load_not_yet_accepted"
        elif st.endswith("/DFT") or st.startswith("/"):
            dec[r["_row"]] = "draft"
        else:
            dec[r["_row"]] = "incomplete_or_error"

    # rate-per-acre screen against the county 2025 export
    ref = defaultdict(list)
    for r in read_xlsx(release / "PURs 2025.xlsx", "PermitUseReport"):
        if s(r.get("Rpt Status")) == "ACC" and s(r.get("Treated Units")) == "ACRES":
            q, t = fnum(r.get("Quantity Used")), fnum(r.get("Treated Amount"))
            if q and t and q > 0 and t > 0:
                ref[(s(r.get("EPA Reg No")).upper(), UNIT.get(s(r.get("Quantity Units")), s(r.get("Quantity Units"))))].append(q / t)

    out_rows, load_input, withheld, outliers = [], [], [], []
    placed = Counter()
    for r in pur:
        d = dec[r["_row"]]
        if not d.startswith("load"):
            continue
        date = app_date(r, "2026")
        reg = s(r.get("EPA Reg No"))
        unit = s(r.get("Quantity Units"))
        lbs, basis, ai = pounds(rates, obs, obs25, reg, unit, r.get("Quantity Used"))
        plss = (s(r.get("Meridian")) or "M") + s(r.get("Township")) + s(r.get("Range")) + s(r.get("Section"))
        lat = lon = None
        if s(r.get("Township")) and s(r.get("Range")) and s(r.get("Section")):
            lat, lon, src = centroid(plss)
            placed[src] += 1
        else:
            plss = ""
            placed["blank"] += 1
        flag = ""
        if s(r.get("Treated Units")) == "ACRES":
            q, t = fnum(r.get("Quantity Used")), fnum(r.get("Treated Amount"))
            k = (reg.upper(), UNIT.get(unit, unit))
            if q and t and q > 0 and t > 0 and len(ref[k]) >= 10:
                med = statistics.median(ref[k])
                ratio = (q / t) / med if med else 0
                if ratio >= OUTLIER_RATIO:
                    # A treated area of 0.1 acre or less makes the rate per acre look high
                    # while the reported amount itself is small. Those amounts stay in the
                    # totals and the rows are listed for the county as treated-area questions.
                    flag = "review_treated_area" if t <= 0.1 else "withheld_implausible_rate_per_acre"
                    outliers.append({"file": "PURs 2026.xlsx", "sheet": "PermitUseReport", "sheet_row": r["_row"],
                                     "date": date, "section": "49" + plss if plss else "", "product": s(r.get("Product Name")),
                                     "registration": reg, "amount": s(r.get("Quantity Used")), "unit": unit,
                                     "treated": s(r.get("Treated Amount")), "treated_units": "ACRES",
                                     "rate_per_acre": round(q / t, 3), "median_2025": round(med, 3),
                                     "times_median": round(ratio, 1), "lbs_ai_reported": None if lbs is None else round(lbs, 2),
                                     "status": status(r), "decision": d})
        if mfg.get(reg.upper()) == "X":
            flag = flag or "manufacturing_use"
        acres = s(r.get("Treated Amount")) if s(r.get("Treated Units")) == "ACRES" else ""
        permit = s(r.get("Permit #"))
        owner = f"{CC}26{permit}" if permit else ""
        code = s(r.get("Commodity Code")).split("-")[0]
        row = {"app_id": f"{SOURCE}:2026-{date[5:7]}:pur:{r['_row']}", "source": SOURCE, "region": REGION,
               "date": f"{date[5:7]}/{date[8:10]}/{date[:4]}", "year": "2026", "lat": "" if lat is None else lat,
               "lon": "" if lon is None else lon, "county": COUNTY,
               "land_type": lib.classify(site=s(r.get("Commodity"))) or "ag", "product": s(r.get("Product Name")),
               "active_ingredient": ai, "amount": "" if (lbs is None or flag.startswith("withheld")) else lbs, "unit": "lbs",
               "method": lib.applic_method(s(r.get("Appl. Method"))) or "", "activity": code,
               "project": "Permit use report" + (f" ({status(r)}, not yet accepted)" if d != "load_accepted" and d != "load_unsettled_repeat_commodity" else "")
                          + (" (amount withheld, implausible rate per acre)" if flag.startswith("withheld") else "")
                          + (" (treated area under review)" if flag == "review_treated_area" else ""),
               "status": "completed", "acres": acres,
               "loc_quality": "section-centroid" if lat is not None else "unmapped-countywide",
               "source_row": r["_row"], "decision": d, "source_status": status(r), "reg_no": reg,
               "product_qty": s(r.get("Quantity Used")), "product_unit": UNIT.get(unit, unit), "plss": ("49" + plss) if plss else "",
               "rate_basis": basis, "amount_flag": flag, "lbs_reported": "" if lbs is None else lbs}
        out_rows.append(row)
        load_input.append(dict(row, owner=owner))
        if flag.startswith("withheld"):
            withheld.append({"file": "PURs 2026.xlsx", "source_row": r["_row"], "reg_no": reg,
                             "product_qty": s(r.get("Quantity Used")), "product_unit": unit, "reason": flag})

    cols = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "product",
            "active_ingredient", "amount", "unit", "method", "activity", "project", "status", "acres", "loc_quality",
            "source_row", "decision", "source_status", "reg_no", "product_qty", "product_unit", "plss", "rate_basis",
            "amount_flag", "lbs_reported"]
    with (RAW / "sonoma-2026-rows.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(out_rows)
    with (RAW / "sonoma-load-input.tsv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["owner"], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(load_input)

    dec_counts = Counter(dec.values())
    by_status = defaultdict(Counter)
    for r in pur:
        by_status[status(r)][dec[r["_row"]]] += 1

    def summ(rows):
        amt = [x for x in rows if x["amount"] != ""]
        return {"rows": len(rows), "lbs_ai": round(sum(float(x["amount"]) for x in amt), 2),
                "rows_with_amount": len(amt), "rows_without_amount": len(rows) - len(amt),
                "section_centroid": sum(1 for x in rows if x["loc_quality"] == "section-centroid"),
                "amount_withheld": sum(1 for x in rows if x["amount_flag"].startswith("withheld")),
                "lbs_withheld": round(sum(float(x["lbs_reported"]) for x in rows if x["amount_flag"].startswith("withheld") and x["lbs_reported"] != ""), 2)}

    summary = {"pur_2026": {"lines": len(pur), "decisions": dict(sorted(dec_counts.items())),
                            "by_status": {k: dict(v) for k, v in sorted(by_status.items())},
                            "loaded_by_decision": {d: summ([x for x in out_rows if x["decision"] == d]) for d in sorted({x["decision"] for x in out_rows})},
                            "loaded_total": summ(out_rows), "placement": dict(placed),
                            "rate_basis": dict(Counter(x["rate_basis"] for x in out_rows))}}

    # ---------- 2026 monthly summaries ----------
    ms = read_xlsx(release / "MSPURs 2026.xlsx", "MonthySummaryResults")
    mdec = Counter()
    mrows = []
    ms_acc_om = {((h(r.get("License #")) or h(r.get("Permit #"))), s(r.get("Month/Year"))[:7]) for r in ms if s(r.get("Rpt Status")) == "ACC"}
    for r in ms:
        st = status(r)
        if s(r.get("Zero Use")) == "N":
            mdec["zero_use"] += 1
            continue
        if s(r.get("Rpt Status")) == "ACC":
            d = "summary_accepted"
        elif st in NOT_YET or st == "REJ/DPR":
            if ((h(r.get("License #")) or h(r.get("Permit #"))), s(r.get("Month/Year"))[:7]) in ms_acc_om:
                mdec["superseded_by_accepted_report"] += 1
                continue
            d = "summary_not_yet_accepted"
        elif st.endswith("/DFT"):
            mdec["draft"] += 1
            continue
        else:
            mdec["incomplete_or_error"] += 1
            continue
        if mfg.get(s(r.get("EPA Reg No")).upper()) == "X":
            mdec["manufacturing_use_screened_out"] += 1
            continue
        mdec[d] += 1
        lbs, basis, ai = pounds(rates, obs, obs25, s(r.get("EPA Reg No")), s(r.get("Quantity Units")), r.get("Quantity Used"))
        mrows.append({"month": s(r.get("Month/Year"))[:7], "decision": d, "lbs": lbs, "basis": basis,
                      "product": s(r.get("Product")), "commodity": s(r.get("Commodity")), "n_appl": fnum(r.get("# Appl.")) or 0,
                      "ai": ai})
    summary["mspur_2026"] = {"lines": len(ms), "decisions": dict(sorted(mdec.items()))}

    json.dump(summary, open(HERE / "normalize_summary.json", "w"), indent=2)
    json.dump({"pur_2026": {k: dict(v) for k, v in sorted(by_status.items())}, "mspur_2026": dict(sorted(mdec.items()))},
              open(HERE / "line-decisions.json", "w"), indent=1)
    with (HERE / "amount-withheld.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "source_row", "reg_no", "product_qty", "product_unit", "reason"], lineterminator="\n")
        w.writeheader()
        w.writerows(withheld)
    json.dump({"outliers": outliers, "mrows_count": len(mrows)}, open(RAW / "scratch_card_inputs.json", "w"))
    # monthly summary aggregates (no operator identifiers)
    def block(rows):
        amt = [x for x in rows if x["lbs"] is not None]
        months = sorted({x["month"] for x in rows})
        by_m = []
        for m in months:
            rr = [x for x in rows if x["month"] == m]
            by_m.append({"month": m, "label": MONTHS[int(m[5:7]) - 1], "rows": len(rr),
                         "lbs_ai": round(sum(x["lbs"] for x in rr if x["lbs"] is not None), 2),
                         "rows_without_amount": sum(1 for x in rr if x["lbs"] is None),
                         "applications_reported": int(sum(x["n_appl"] for x in rr))})
        prods = defaultdict(lambda: [0.0, 0])
        for x in rows:
            p = prods[x["product"]]
            p[0] += x["lbs"] or 0
            p[1] += 1
        top = sorted(prods.items(), key=lambda kv: -kv[1][0])[:10]
        total = sum(x["lbs"] for x in amt)
        return {"rows": len(rows), "lbs_ai": round(total, 2), "rows_without_amount": len(rows) - len(amt),
                "applications_reported": int(sum(x["n_appl"] for x in rows)),
                "months_covered": [months[0], months[-1]] if months else [], "by_month": by_m,
                "top_products": [{"name": k, "lbs_ai": round(v[0], 2), "share_pct": round(100 * v[0] / total, 1) if total else 0, "rows": v[1]} for k, v in top]}
    monthly = {"note": "Monthly summary reports of non-agricultural and licensed-operator use. Countywide only, never placed as points, and never added to application totals or map totals.",
               "accepted": block([x for x in mrows if x["decision"] == "summary_accepted"]),
               "not_yet_accepted": block([x for x in mrows if x["decision"] == "summary_not_yet_accepted"]),
               "left_out": dict(sorted(mdec.items()))}
    json.dump(monthly, open(HERE / "sonoma-2026-monthly-summary.json", "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
