#!/usr/bin/env python3
"""Normalize Cass County ND Vector Control InspectionsAndApplications.xlsx.

Keeps actual applications only. Drops staff names, emails, certification numbers,
resident details, street addresses and free-text notes. The sheet has no coordinates,
so staged rows are unmapped.
Review revision: the committed CSV keeps product rows with zero or blank amount and acres only when the note states treatment, and drops Test-material rows. This script is the earlier extraction and does not apply that filter.
"""
import csv, json, collections, hashlib
from datetime import datetime, timedelta

SRC = "/workspace/releases/backlog/nd-cass-county-herbicide/InspectionsAndApplications.xlsx"
OUT = "nd_cass_vector_inspections_applications.csv"
SOURCE_KEY = "nd_cass_county_vector_inspections_applications"

BARRIER = {"50 wisdom tc", "80 zenivex e4"}
PRODUCT = {
    "05 vectoprime fg": "Vectoprime FG",
    "9 aquabac 200 g": "Aquabac 200 G",
    "9 aquabac 200g": "Aquabac 200 G",
    "18 metalarv s-pt": "Metalarv S-PT",
    "35 altosid p35": "Altosid P35",
    "30 altosid xr briquet": "Altosid XR Briquet",
    "50 wisdom tc": "Wisdom TC",
    "80 zenivex e4": "Zenivex E4",
    "12 vectobac 12as": "Vectobac 12AS",
    "13 vectobac g": "Vectobac G",
}

def filled(r, idx):
    return r[idx["field_TreatmentDate"]] is not None or r[idx["field_SiteCode"]] is not None or r[idx["field_MaterialCode"]] is not None

def mat_real(m):
    return isinstance(m, str) and m.strip() not in ("", "(None)", "Test")

def nonzero(x):
    try:
        return x not in (None, "") and float(x) != 0
    except Exception:
        return False

def as_dt(v):
    if v is None:
        return None
    try:
        return datetime(1899, 12, 30) + timedelta(days=float(v))
    except Exception:
        return None

def num(x):
    if x in (None, ""):
        return None
    try:
        return float(x)
    except Exception:
        return None

def main():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb.active
    it = ws.iter_rows(values_only=True)
    hdr = list(next(it))
    data = [row for row in it]
    idx = {h: i for i, h in enumerate(hdr)}
    best = {}
    extra = []
    stub = 0
    for r in data:
        if not filled(r, idx):
            stub += 1
            continue
        k = r[idx["ID"]]
        if k is None:
            extra.append(r)
            continue
        ver = r[idx["{VersionNumber}"]] or 0
        mod = r[idx["Modified"]] or 0
        prev = best.get(k)
        if prev is None or (ver, mod) > (prev[0], prev[1]):
            best[k] = (ver, mod, r)
    rows = [v[2] for v in best.values()] + extra

    apps = []
    qty_only = 0
    for r in rows:
        if mat_real(r[idx["field_MaterialCode"]]):
            apps.append((r, "product"))
        elif nonzero(r[idx["field_MaterialAmount"]]) or nonzero(r[idx["field_AcresTreated"]]):
            apps.append((r, "quantity_without_product"))
            qty_only += 1

    # Same site, same treatment timestamp, same product and quantity, different list IDs:
    # treat as duplicate submissions and keep the lowest ID.
    groups = collections.defaultdict(list)
    for r, kind in apps:
        dt = as_dt(r[idx["field_TreatmentDate"]])
        key = (
            r[idx["field_SiteCode"]],
            dt.isoformat(timespec="seconds") if dt else None,
            str(r[idx["field_MaterialCode"]] or "").strip().lower(),
            r[idx["field_MaterialAmount"]],
            r[idx["field_AcresTreated"]],
            kind,
        )
        groups[key].append((r, kind))
    kept = []
    dropped_dups = 0
    for key, items in groups.items():
        items.sort(key=lambda it: (it[0][idx["ID"]] is None, it[0][idx["ID"]] or 0))
        kept.append(items[0])
        dropped_dups += len(items) - 1

    cols = ["state_abbr", "source_key", "record_id", "year", "county", "operator", "activity", "chemical", "helicopter", "acres", "lat", "lon", "raw_props"]
    out = []
    years = collections.Counter()
    products = collections.Counter()
    missing_date = 0
    for n, (r, kind) in enumerate(sorted(kept, key=lambda it: (it[0][idx["ID"]] is None, it[0][idx["ID"]] or 0, str(it[0][idx["field_TreatmentDate"]])))):
        dt = as_dt(r[idx["field_TreatmentDate"]])
        year = dt.year if dt else (r[idx["Year"]] if r[idx["Year"]] not in (None, 1900) else None)
        raw_mat = r[idx["field_MaterialCode"]]
        if kind == "product":
            chem = PRODUCT.get(str(raw_mat).strip().lower(), str(raw_mat).strip())
            barrier = str(raw_mat).strip().lower() in BARRIER
            activity = "Mosquito barrier spray application" if barrier else "Mosquito larvicide application"
        else:
            chem = ""
            activity = "Mosquito treatment application (product not recorded)"
        acres = num(r[idx["field_AcresTreated"]])
        amount = num(r[idx["field_MaterialAmount"]])
        rid = r[idx["ID"]]
        if rid is None:
            rid = "noid-" + hashlib.sha1(f"{r[idx['field_SiteCode']]}|{dt}|{raw_mat}|{amount}|{acres}".encode()).hexdigest()[:12]
        else:
            rid = str(int(rid))
        props = {
            "treatment_date": dt.date().isoformat() if dt else None,
            "site_code": None if r[idx["field_SiteCode"]] is None else str(int(r[idx["field_SiteCode"]])),
            "township_range": None if r[idx["field_TownshipRange"]] is None else str(int(r[idx["field_TownshipRange"]])),
            "section": None if r[idx["field_Section"]] is None else str(int(r[idx["field_Section"]])),
            "material_amount": amount,
            "application_basis": "product recorded" if kind == "product" else "amount or acres recorded, product not recorded",
            "location": "no coordinates in source; PLSS township/range/section only; unmapped",
        }
        if r[idx["Year"]] == 1900:
            props["source_year_field"] = 1900
        props = {k: v for k, v in props.items() if v is not None}
        out.append({
            "state_abbr": "ND",
            "source_key": SOURCE_KEY,
            "record_id": rid,
            "year": "" if year is None else str(int(year)),
            "county": "Cass",
            "operator": "Cass County Vector Control",
            "activity": activity,
            "chemical": chem,
            "helicopter": "false",
            "acres": "" if acres is None or acres == 0 else (str(int(acres)) if acres == int(acres) else str(acres)),
            "lat": "",
            "lon": "",
            "raw_props": json.dumps(props, ensure_ascii=False, separators=(",", ":")),
        })
        years[year] += 1
        products[chem or "(product not recorded)"] += 1
        if dt is None:
            missing_date += 1

    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    ids = [r["record_id"] for r in out]
    summary = {
        "sheet_rows": len(data),
        "stub_rows_without_treatment_fields": stub,
        "deduped_visit_rows": len(rows),
        "product_rows_before_near_dup": sum(1 for _, k in apps if k == "product"),
        "quantity_without_product": qty_only,
        "near_duplicate_submissions_dropped": dropped_dups,
        "staged": len(out),
        "distinct_record_id": len(set(ids)),
        "years": {str(k): v for k, v in sorted(years.items(), key=lambda kv: str(kv[0]))},
        "products": dict(products.most_common()),
        "missing_treatment_date": missing_date,
        "acres_sum": round(sum(float(r["acres"]) for r in out if r["acres"]), 3),
    }
    json.dump(summary, open("/var/tmp/spraymap-cass/out/summary.json", "w"), indent=2)
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
