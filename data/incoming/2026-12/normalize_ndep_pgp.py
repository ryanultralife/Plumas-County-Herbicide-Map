#!/usr/bin/env python3
"""Nevada Division of Environmental Protection (NDEP) 2026-12-17 PRA reply:
PGP.xlsx (4 approved Pesticide General Permits that may be in the Tahoe Basin)
-> normalized CSV + summary JSON. Not loaded.

Usage (from repo root):
    python3 data/incoming/2026-12/normalize_ndep_pgp.py <path to PGP.xlsx>

Privacy & scope:
- Raw PGP.xlsx is not committed.
- Workbook author metadata (creator/lastModifiedBy) and the PERMIT WRITER column
  (agency staff names) are stripped and never written to committed outputs.
- SprayMap California maps California's 58 counties; Nevada-only permits (including
  Washoe County, NV and Douglas County, NV) are flagged out of scope for CA loads.
- PGP-82 (Carson and Bridgeport Ranger Districts, Humboldt-Toiyabe National Forest)
  spans NV and CA and is flagged for possible CA overlap pending permit PDF review.
- Full permit files live in NDEP's interactive OnBase Public Access portal
  (https://ndep-onbase.nv.gov/, document type "NDEP - BWPC - Pesticide General Permit")
  and were not retrieved.
"""
import csv
import datetime
import hashlib
import json
import os
import sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "ndep")
OUT_CSV = os.path.join(OUT_DIR, "ndep-pgp-permits.csv")
OUT_JSON = os.path.join(OUT_DIR, "normalize_summary.json")

EXPECTED_SHA256 = "5b2166853d1e1a51296f649a8ce25f32190c178f5a224da4e5b90b8211aef7f4"

SCOPE_MAP = {
    "PGP-82": (
        "Carson and Bridgeport Ranger Districts (Humboldt-Toiyabe National Forest)",
        "NV/CA",
        "possible_ca_overlap",
        "NDEP permit covers NV jurisdiction, but Carson and Bridgeport Ranger Districts span NV and CA (Lake Tahoe Basin / Alpine / El Dorado / Mono / Sierra counties); source typo 'Carso'; OnBase permit PDF not yet retrieved to verify whether permitted treatment areas touch CA.",
    ),
    "PGP-84": (
        "Douglas County Weed Control",
        "NV",
        "nv_only_out_of_scope",
        "Nevada county agency (Douglas County, NV borders Lake Tahoe NV side); out of scope for California 58-county map loads.",
    ),
    "PGP-91": (
        "Washoe County Health District",
        "NV",
        "nv_only_out_of_scope",
        "Washoe County, NV is out of scope for SprayMap California.",
    ),
    "PGP-93": (
        "Douglas County Mosquito Abatement",
        "NV",
        "nv_only_out_of_scope",
        "Nevada county agency (Douglas County, NV); out of scope for California 58-county map loads.",
    ),
}

FIELDNAMES = [
    "permit_number",
    "permit_status",
    "submittal_date",
    "begin_date",
    "site_name_raw",
    "site_name_normalized",
    "city",
    "state",
    "ca_scope",
    "onbase_retrieved",
    "mappable",
    "confidence",
    "loaded",
    "scope_note",
]


def fmt_date(val):
    if val is None:
        return ""
    if isinstance(val, (datetime.datetime, datetime.date)):
        return val.strftime("%Y-%m-%d")
    return str(val).strip()


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 normalize_ndep_pgp.py <path to PGP.xlsx>")
    xlsx_path = sys.argv[1]
    if not os.path.isfile(xlsx_path):
        sys.exit(f"File not found: {xlsx_path}")
    actual_sha = hashlib.sha256(open(xlsx_path, "rb").read()).hexdigest()
    if actual_sha != EXPECTED_SHA256:
        sys.exit(f"SHA-256 mismatch for PGP.xlsx: got {actual_sha}, expected {EXPECTED_SHA256}")

    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb["GerPermitsRpt"]

    # Header is row 3: PERMIT NUMBER | PERMIT STATUS | SUBMITTAL DATE | BEGIN DATE | SITE NAME | None | CITY | PERMIT WRITER
    # PERMIT WRITER (col 8) and workbook author metadata are deliberately stripped.
    rows = []
    for r in range(4, ws.max_row + 1):
        pnum = ws.cell(r, 1).value
        if not pnum:
            continue
        pnum = str(pnum).strip()
        status = str(ws.cell(r, 2).value or "").strip()
        sub_date = fmt_date(ws.cell(r, 3).value)
        beg_date = fmt_date(ws.cell(r, 4).value)
        site_raw = str(ws.cell(r, 5).value or "").strip()
        city = str(ws.cell(r, 7).value or "").strip()
        if pnum not in SCOPE_MAP:
            sys.exit(f"Unexpected permit number in PGP.xlsx: {pnum}")
        site_norm, state, ca_scope, scope_note = SCOPE_MAP[pnum]
        rows.append({
            "permit_number": pnum,
            "permit_status": status,
            "submittal_date": sub_date,
            "begin_date": beg_date,
            "site_name_raw": site_raw,
            "site_name_normalized": site_norm,
            "city": city,
            "state": state,
            "ca_scope": ca_scope,
            "onbase_retrieved": "false",
            "mappable": "false",
            "confidence": "low",
            "loaded": "false",
            "scope_note": scope_note,
        })

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDNAMES)
        w.writeheader()
        w.writerows(rows)

    summary = {
        "release": "NDEP 2026-12-17 reply: PGP.xlsx (Tahoe-area Pesticide General Permits)",
        "source_sha256": EXPECTED_SHA256,
        "report_print_date": "2026-12-16",
        "rows": len(rows),
        "possible_ca_overlap": sum(1 for r in rows if r["ca_scope"] == "possible_ca_overlap"),
        "nv_only_out_of_scope": sum(1 for r in rows if r["ca_scope"] == "nv_only_out_of_scope"),
        "mappable_rows": 0,
        "chemical_or_application_rows": 0,
        "onbase_retrieved": False,
        "onbase_portal": "https://ndep-onbase.nv.gov/",
        "onbase_document_type": "NDEP - BWPC - Pesticide General Permit",
        "withheld_fields": ["PERMIT WRITER (staff names)", "workbook author metadata (creator/lastModifiedBy)"],
        "loaded": False,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    print(f"Wrote {len(rows)} permits to {OUT_CSV}")
    print(f"Wrote summary to {OUT_JSON}")


if __name__ == "__main__":
    main()
