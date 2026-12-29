#!/usr/bin/env python3
"""Normalize Cass County ND Vector Control InspectionsAndApplications.xlsx.

Keeps actual applications only. Drops staff names, emails, certification numbers,
resident details, street addresses and free-text notes. The sheet has no coordinates,
Rows with a valid Cass County PLSS township/range/section are placed at the
section centre listed in cass_plss_section_centres.csv and labeled as approximate
section-level locations. Other rows stay unmapped. Addresses are not used.
The numeric site code is omitted because it can identify a site.
"""
import argparse, csv, json, collections, hashlib
from pathlib import Path
from datetime import datetime, timedelta

HERE = Path(__file__).resolve().parent
OUT = HERE / "nd_cass_vector_inspections_applications.csv"
SOURCE_KEY = "nd_cass_county_vector_inspections_applications"
# Product rows with zero or blank amount and acres, kept only because the note states treatment.
NOTE_EVIDENCED_IDS = {47553, 56555, 58353, 60942, 70182, 78333, 83308, 88031, 88195, 93612}
CENTRES = HERE / "cass_plss_section_centres.csv"
# Altosid XR briquet rows whose acres equal the material amount and exceed the other briquet acres (maximum 8).
IMPLAUSIBLE_BRIQUET_ACRES = {"41078", "41265", "41382", "41397", "44032"}
# Range 48 sections that exist on both the North Dakota and Minnesota PLSS.
# Workbook fields do not show which side of the Red River the rows are on.
SPLIT_RIVER_SECTIONS = {
    "13848-06", "13848-07", "13848-17", "13848-18", "13848-19", "13848-30", "13848-31",
    "13948-05", "13948-06", "13948-07", "13948-08", "13948-17", "13948-18", "13948-19",
    "13948-20", "13948-30", "13948-31",
    "14048-06", "14048-17", "14048-18", "14048-19", "14048-20", "14048-21", "14048-28",
    "14048-29", "14048-32",
}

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

def load_centres():
    centres = {}
    with open(CENTRES, newline="") as f:
        for row in csv.DictReader(f):
            centres[row["section_key"]] = (row["lat"], row["lon"], row["basis"], row.get("state_abbr") or "ND", row.get("county") or "Cass")
    return centres

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("workbook", help="InspectionsAndApplications.xlsx")
    args = parser.parse_args()
    import openpyxl
    centres = load_centres()
    wb = openpyxl.load_workbook(args.workbook, read_only=True, data_only=True)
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
            if nonzero(r[idx["field_MaterialAmount"]]) or nonzero(r[idx["field_AcresTreated"]]):
                apps.append((r, "product"))
            elif r[idx["ID"]] in NOTE_EVIDENCED_IDS:
                apps.append((r, "note"))
        elif nonzero(r[idx["field_MaterialAmount"]]) or nonzero(r[idx["field_AcresTreated"]]):
            if str(r[idx["field_MaterialCode"]] or "").strip() == "Test":
                continue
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
        if kind in ("product", "note"):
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
            "township_range": None if r[idx["field_TownshipRange"]] is None else str(int(r[idx["field_TownshipRange"]])),
            "section": None if r[idx["field_Section"]] is None else str(int(r[idx["field_Section"]])),
            "material_amount": amount,
            "application_basis": (
                "product and amount or acres recorded" if kind == "product"
                else "product recorded with no amount or acres; note states treatment" if kind == "note"
                else "amount or acres recorded, product not recorded"
            ),
        }
        if r[idx["Year"]] == 1900:
            props["source_year_field"] = 1900
        lat = lon = ""
        tr = props.get("township_range")
        sec = props.get("section")
        centre = None
        reason = "missing township/range/section"
        state = "ND"
        county = "Cass"
        if tr and sec:
            s = int(sec)
            if not 1 <= s <= 36:
                reason = "section is not a PLSS section 1-36"
            else:
                key = f"{int(tr)}-{s:02d}"
                centre = centres.get(key)
                if centre is None:
                    reason = "section centre is not a Cass County or Clay County PLSS section centre"
        if centre and tr and sec and f"{int(tr)}-{int(sec):02d}" in SPLIT_RIVER_SECTIONS:
            # Keep the earlier state label, but do not place the row.
            _, _, _, state, county = centre
            props["location"] = "unmapped; section is split by the Red River and the workbook does not show which side the rows are on"
            props["state_label"] = "previous geometric assignment; side not confirmed by workbook fields"
        elif centre:
            lat, lon, basis, state, county = centre
            props["location"] = "approximate section-level location: centre of the PLSS section"
            props["location_basis"] = basis
        else:
            props["location"] = "unmapped; " + reason
        acres_out = "" if acres is None or acres == 0 else (str(int(acres)) if acres == int(acres) else str(acres))
        if rid in IMPLAUSIBLE_BRIQUET_ACRES and acres_out:
            props["reported_acres"] = float(acres_out)
            props["acres_note"] = "reported acres equal the material amount and are implausible for Altosid XR briquet acres; acres left blank; no estimate"
            acres_out = ""
        props = {k: v for k, v in props.items() if v is not None}
        out.append({
            "state_abbr": state,
            "source_key": SOURCE_KEY,
            "record_id": rid,
            "year": "" if year is None else str(int(year)),
            "county": county,
            "operator": "Cass County Vector Control",
            "activity": activity,
            "chemical": chem,
            "helicopter": "false",
            "acres": acres_out,
            "lat": lat,
            "lon": lon,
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
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
