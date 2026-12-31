#!/usr/bin/env python3
"""Find late-filed Sonoma 2020-2025 permit use reports that are absent from CDPR PUR.

Uses the Madera tests (../madera-ag-2026-12-29/README.md): a line qualifies when it is
accepted, no CDPR row matches it, no line of its document matches, the permit has no
CDPR rows that month, it was filed more than 150 days after the application, and no
nearby CDPR rows could be the same use. Qualifying rows are written for
staging.pending_applications only.

Usage: python3 late_filed_sonoma.py <release_dir> <cdpr_dir>
"""
import csv, datetime, json, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scraper"))
sys.path.insert(0, str(HERE))
import lib
import normalize_sonoma_ag as N

RAW = ROOT / "data" / "raw" / "county-pur" / "sonoma"
csv.field_size_limit(10**9)


def days(a, b):
    try:
        return (datetime.date.fromisoformat(a[:10]) - datetime.date.fromisoformat(b[:10])).days
    except ValueError:
        return None


def qeq(a, b):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= max(0.011, 0.005 * max(abs(a), abs(b)))


def cdpr_uses(cdpr, y):
    prod = {}
    for r in csv.DictReader(open(cdpr / "PRODUCT_2023.txt", encoding="latin-1")):
        prod[r["prodno"].strip()] = r["show_regno"].strip().upper()
    uses = {}
    MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}

    def dus(v):
        v = v.strip()
        if not v:
            return ""
        m, d, yy = v.split("/")
        return f"{yy}-{int(m):02d}-{int(d):02d}"

    if y < 2025:
        for r in csv.DictReader(open(cdpr / f"udc{str(y)[2:]}_49.txt", encoding="latin-1")):
            u = r["use_no"]
            if u in uses:
                continue
            dt = r["applic_dt"].strip()
            if dt and "/" not in dt:
                d, m, yy = dt.split("-")
                dt = f"{yy}-{MON[m.upper()]:02d}-{int(d):02d}"
            else:
                dt = dus(dt)
            comtrs = r["comtrs"].strip()
            gid = r["grower_id"].strip()
            uses[u] = {"use_no": u, "rec": r["record_id"].strip(), "date": dt, "sec": comtrs if len(comtrs) == 11 else "",
                       "site": N.h(r["site_loc_id"]), "reg": prod.get(r["prodno"].strip(), ""), "qty": N.fnum(r["amt_prd_used"]),
                       "unit": r["unit_of_meas"].strip(), "treated": N.fnum(r["acre_treated"]), "permit_h": N.h(gid[4:]) if gid else ""}
    else:
        for r in csv.DictReader(open(cdpr / "pur2025_49.csv", encoding="utf-8", errors="replace")):
            u = r["USE_NO"]
            if u in uses:
                continue
            comtrs = r["COMTRS"].strip()
            gid = r["GROWER_ID"].strip()
            uses[u] = {"use_no": u, "rec": r["RECORD_ID"].strip(), "date": dus(r["APPLIC_START_DT"]) or dus(r["APPLIC_END_DT"]),
                       "sec": comtrs if len(comtrs) == 11 else "", "site": "", "reg": r["REG_NO"].strip().upper(),
                       "qty": N.fnum(r["AMT_PRD_USED"]), "unit": r["UNIT_OF_MEAS"].strip(), "treated": N.fnum(r["AREA_TREATED"]),
                       "permit_h": N.h(gid[4:]) if gid else ""}
    return list(uses.values())


def county(release, y):
    out = []
    for r in N.read_xlsx(release / f"PURs {y}.xlsx", "PermitUseReport"):
        date = N.app_date(r, str(y))
        sec = ("49" + (N.s(r.get("Meridian")) or "M") + N.s(r.get("Township")) + N.s(r.get("Range")) + N.s(r.get("Section"))) if (N.s(r.get("Township")) and N.s(r.get("Range")) and N.s(r.get("Section"))) else ""
        sd, ed = N.s(r.get("Application Start Date"))[:10], N.s(r.get("Application End Date"))[:10]
        alt = ed if (ed and ed != date) else (sd if (sd and sd != date) else "")
        unit = N.s(r.get("Quantity Units"))
        out.append({"src_row": r["_row"], "date": date, "alt": alt, "sec": sec, "reg": N.s(r.get("EPA Reg No")).upper(),
                    "qty": N.fnum(r.get("Quantity Used")), "unit": N.UNIT.get(unit, unit), "treated": N.fnum(r.get("Treated Amount")),
                    "site": N.h(r.get("Site ID")), "status": N.status(r), "permit_h": N.h(r.get("Permit #")),
                    "doc": N.s(r.get("Document#")), "raw": r})
    return out


def match(C, D):
    used, res = set(), {}
    passes = [
        (lambda c: (c["date"], c["sec"], c["reg"], c["unit"]), lambda d: (d["date"], d["sec"], d["reg"], d["unit"]), lambda c, d: qeq(c["qty"], d["qty"]) and qeq(c["treated"], d["treated"])),
        (lambda c: (c["date"], c["sec"], c["reg"], c["unit"]), lambda d: (d["date"], d["sec"], d["reg"], d["unit"]), lambda c, d: qeq(c["qty"], d["qty"])),
        (lambda c: (c["date"], c["sec"], c["reg"]), lambda d: (d["date"], d["sec"], d["reg"]), lambda c, d: qeq(c["treated"], d["treated"])),
        (lambda c: (c["date"], c["reg"], c["site"]), lambda d: (d["date"], d["reg"], d["site"]), lambda c, d: bool(d["site"]) and qeq(c["qty"], d["qty"])),
        (lambda c: (c["alt"], c["sec"], c["reg"]), lambda d: (d["date"], d["sec"], d["reg"]), lambda c, d: bool(c["alt"]) and qeq(c["qty"], d["qty"])),
        (lambda c: (c["date"], c["reg"], c["permit_h"]), lambda d: (d["date"], d["reg"], d["permit_h"]), lambda c, d: bool(c["permit_h"]) and qeq(c["qty"], d["qty"])),
        (lambda c: (c["date"], c["sec"], c["reg"]), lambda d: (d["date"], d["sec"], d["reg"]), lambda c, d: True),
    ]
    for kc, kd, ok in passes:
        ix = defaultdict(list)
        for d in D:
            ix[kd(d)].append(d)
        for c in C:
            if c["src_row"] in res:
                continue
            for d in ix.get(kc(c), []):
                if d["use_no"] in used:
                    continue
                if ok(c, d):
                    res[c["src_row"]] = d["use_no"]
                    used.add(d["use_no"])
                    break
    return res


def main():
    release, cdpr = Path(sys.argv[1]), Path(sys.argv[2])
    rates, obs, obs25, mfg, names = N.load_rates(cdpr)
    result, pending, pend_input = {}, [], []
    for y in range(2020, 2026):
        C = county(release, y)
        Dall = cdpr_uses(cdpr, y)
        D = [d for d in Dall if d["rec"] in ("A", "B")]
        M = match(C, D)
        byrow = {c["src_row"]: c for c in C}
        matched_keys = Counter((c["permit_h"], c["site"], c["date"], c["reg"], c["qty"], c["unit"], c["treated"], c["sec"]) for c in C if c["src_row"] in M)
        byp = defaultdict(list)
        for d in Dall:
            byp[d["permit_h"]].append(d)
        docs = defaultdict(list)
        for c in C:
            docs[(c["permit_h"], c["doc"])].append(c)
        cls = Counter()
        unmatched_acc = 0
        for c in C:
            if c["src_row"] in M or c["status"] != "ACC/DPR":
                continue
            unmatched_acc += 1
            key = (c["permit_h"], c["site"], c["date"], c["reg"], c["qty"], c["unit"], c["treated"], c["sec"])
            if matched_keys[key]:
                cls["copy_of_matched_line"] += 1
                continue
            same = [d for d in byp.get(c["permit_h"], []) if d["reg"] == c["reg"] and qeq(d["qty"], c["qty"])]
            if any(days(d["date"], c["date"]) is not None and abs(days(d["date"], c["date"])) <= 45 for d in same):
                cls["same_permit_product_qty_within_45_days"] += 1
                continue
            raw = c["raw"]
            filed = (N.s(raw.get("Submitted Date")) or N.s(raw.get("Time Stamp Date")))[:10]
            lag = days(filed, c["date"])
            pm = [d for d in byp.get(c["permit_h"], []) if d["date"][:7] == c["date"][:7]]
            doclines = docs[(c["permit_h"], c["doc"])] if c["doc"] else [c]
            near_prod = [d for d in byp.get(c["permit_h"], []) if d["reg"] == c["reg"] and days(d["date"], c["date"]) is not None and abs(days(d["date"], c["date"])) <= 45]
            near_qty = [d for d in byp.get(c["permit_h"], []) if qeq(d["qty"], c["qty"]) and d["unit"] == c["unit"] and d["sec"] == c["sec"] and days(d["date"], c["date"]) is not None and abs(days(d["date"], c["date"])) <= 7]
            if pm:
                k = "unresolved_permit_has_cdpr_rows_that_month"
            elif any(x["src_row"] in M for x in doclines):
                k = "unresolved_document_partly_in_cdpr"
            elif lag is None:
                k = "unresolved_no_filing_date"
            elif lag <= 150:
                k = "unresolved_filed_within_150_days"
            elif near_prod or near_qty:
                k = "unresolved_nearby_cdpr_rows"
            else:
                k = "qualifies_late_filed"
            cls[k] += 1
            if k != "qualifies_late_filed":
                continue
            lbs, basis, ai = N.pounds(rates, obs, obs25, c["reg"], N.s(raw.get("Quantity Units")), raw.get("Quantity Used"))
            plss = c["sec"][2:] if c["sec"] else ""
            lat = lon = None
            if plss:
                lat, lon, src = N.centroid(plss)
            date = c["date"]
            permit = N.s(raw.get("Permit #"))
            row = {"app_id": f"{N.PENDING_SOURCE}:{y}-{date[5:7]}:pur{y}:{c['src_row']}", "source": N.PENDING_SOURCE,
                   "region": N.REGION, "date": f"{date[5:7]}/{date[8:10]}/{date[:4]}", "year": str(y),
                   "lat": "" if lat is None else lat, "lon": "" if lon is None else lon, "county": N.COUNTY,
                   "land_type": lib.classify(site=N.s(raw.get("Commodity"))) or "ag", "product": N.s(raw.get("Product Name")),
                   "active_ingredient": ai, "amount": "" if lbs is None else lbs, "unit": "lbs",
                   "method": lib.applic_method(N.s(raw.get("Appl. Method"))) or "",
                   "activity": N.s(raw.get("Commodity Code")).split("-")[0],
                   "project": "Permit use report (filed late, absent from CDPR PUR)", "status": "completed",
                   "acres": N.s(raw.get("Treated Amount")) if N.s(raw.get("Treated Units")) == "ACRES" else "",
                   "loc_quality": "section-centroid" if lat is not None else "unmapped-countywide",
                   "file": f"PURs {y}.xlsx", "source_row": c["src_row"], "reg_no": c["reg"],
                   "product_qty": N.s(raw.get("Quantity Used")), "product_unit": c["unit"], "plss": c["sec"],
                   "source_status": c["status"], "filed": filed, "rate_basis": basis}
            pending.append(row)
            pend_input.append(dict(row, owner=f"{N.CC}{str(y)[2:]}{permit}" if permit else ""))
        result[str(y)] = {"county_lines": len(C), "cdpr_permit_uses": len(D), "matched": len(M),
                          "accepted_unmatched": unmatched_acc, "classes": dict(sorted(cls.items()))}
    cols = list(pending[0].keys()) if pending else []
    with (RAW / "sonoma-late-filed-rows.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(pending)
    with (RAW / "sonoma-pending-input.tsv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["owner"], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(pend_input)
    result["pending_rows"] = len(pending)
    result["pending_lbs_ai"] = round(sum(float(r["amount"]) for r in pending if r["amount"] != ""), 2)
    result["pending_by_year"] = {y: {"rows": sum(1 for r in pending if r["year"] == y),
                                    "lbs_ai": round(sum(float(r["amount"]) for r in pending if r["year"] == y and r["amount"] != ""), 2),
                                    "section_centroid": sum(1 for r in pending if r["year"] == y and r["loc_quality"] == "section-centroid")}
                                for y in sorted({r["year"] for r in pending})}
    summ = json.load(open(HERE / "normalize_summary.json"))
    summ["late_filed"] = result
    json.dump(summ, open(HERE / "normalize_summary.json", "w"), indent=2)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
