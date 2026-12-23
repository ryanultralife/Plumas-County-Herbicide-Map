#!/usr/bin/env python3
"""Normalize NCDA&CS closed pesticide investigation & citizen inquiry export (2020-2026).

Produces strictly aggregate, PII-free CSVs (by year, by county, by county x year,
and by structured category) plus normalize_summary.json.

All personal identifiers and free-text fields (complainant names, addresses, cities,
ZIP codes, phone numbers, inspector names, violator/company names and addresses,
license numbers, remarks, initial allegations, summaries, lab notes, and action text)
are ignored and never written to output.

Usage:
    python3 data/incoming/2026-12/normalize_ncda_cs_investigations.py \
        --input <path-to-IRtbl2020toPresentClosed.xlsx> \
        --out-dir data/incoming/2026-12/ncda-cs-investigations
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime
import hashlib
import json
import os
import re
from pathlib import Path

import openpyxl

COUNTY_TYPOS = {
    "Cabarras": "Cabarrus",
    "Clevland": "Cleveland",
    "Edgecomb": "Edgecombe",
    "Johnson": "Johnston",
    "Yancy": "Yancey",
    "New Brunswick": "Brunswick",
    "Hertford/ Be": "Hertford / Bertie",
    "Surry/ Alleg": "Surry / Alleghany",
    "Greene/ Wilkes": "Greene / Wilkes",
    "Guilford/Alamance": "Guilford / Alamance",
    "Wayne/Duplin": "Wayne / Duplin",
}

METHOD_MAP = {
    "ground": "Ground",
    "aerial": "Aerial",
    "n/a": "N/A",
    "na": "N/A",
    "spill": "Spill",
    "disposal": "Disposal",
    "storage": "Storage",
    "vandalism": "Vandalism",
    "baiting": "Baiting",
    "uknown": "Unknown",
    "unknown": "Unknown",
}

AG_MAP = {
    "ag": "Ag",
    "non-ag": "Non-Ag",
    "n/a": "N/A",
    "dlr": "Dealer (DLR)",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_year_from_ir(ir: str) -> int | None:
    m = re.match(r"^(20\d{2})-", ir)
    if m:
        return int(m.group(1))
    m = re.match(r"^CI-(\d{2})-", ir, re.I)
    if m:
        return 2000 + int(m.group(1))
    return None


def parse_year_from_date(val) -> int | None:
    if val is None:
        return None
    if isinstance(val, (datetime.datetime, datetime.date)):
        return val.year if 2000 <= val.year <= 2030 else None
    s = str(val).strip()
    if not s:
        return None
    m = re.match(r"^(20\d{2})\d{4}$", s)
    if m:
        return int(m.group(1))
    m = re.match(r"^(20\d{2})[-/]", s)
    if m:
        return int(m.group(1))
    m = re.match(r"^\d{1,2}[-/]\d{1,2}[-/](\d{2,4})$", s)
    if m:
        y = int(m.group(1))
        if y < 100:
            y += 2000
        if 2000 <= y <= 2030:
            return y
    return None


def parse_dollars(val) -> float:
    if val is None:
        return 0.0
    s = str(val).strip()
    if not s or s.lower() in ("n/a", "na", "none", "0", "$0", "$0.00"):
        return 0.0
    nums = re.findall(r"\$?([0-9][0-9,]*(?:\.\d{1,2})?)", s)
    total = 0.0
    for n in nums:
        v = float(n.replace(",", ""))
        if v > 0:
            total += v
    return total


def normalize_county(raw: str) -> str:
    s = raw.strip()
    if not s:
        return "(blank)"
    return COUNTY_TYPOS.get(s, s)


def normalize_classification(raw: str) -> str:
    s = raw.strip()
    if not s:
        return "(blank)"
    low = s.lower()
    if low in ("n/a", "na"):
        return "N/A"
    if low in ("unknown", "uknown"):
        return "Unknown"
    if low == "other":
        return "Other"
    if "," in s or ";" in s or "/" in s:
        parts = [p.strip().title() for p in re.split(r"[,;/]+", s) if p.strip()]
        return " + ".join(sorted(set(parts)))
    return s.title() if s.islower() or s.isupper() else s


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description="Normalize NCDA&CS closed pesticide investigations to PII-free aggregates.")
    ap.add_argument("--input", required=True, help="Path to IRtbl2020toPresentClosed.xlsx")
    ap.add_argument("--out-dir", required=True, help="Output directory for aggregate CSVs and summary JSON")
    args = ap.parse_args()

    in_path = Path(args.input)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    file_sha256 = sha256_file(in_path)
    file_bytes = in_path.stat().st_size

    wb = openpyxl.load_workbook(in_path, read_only=True, data_only=True)
    ws = wb["Irtbl"]
    raw_rows = list(ws.iter_rows(values_only=True))
    wb.close()

    headers = [str(h).strip() if h is not None else "" for h in raw_rows[0]]
    idx = {h: i for i, h in enumerate(headers)}

    by_year = collections.defaultdict(lambda: {
        "total_cases": 0,
        "investigations": 0,
        "citizen_inquiries": 0,
        "herbicide_cases": 0,
        "cases_with_samples": 0,
        "cases_with_civil_penalty": 0,
        "civil_penalty_usd": 0.0,
    })
    by_county = collections.defaultdict(lambda: {
        "total_cases": 0,
        "investigations": 0,
        "citizen_inquiries": 0,
        "herbicide_cases": 0,
        "cases_with_civil_penalty": 0,
        "civil_penalty_usd": 0.0,
    })
    by_county_year = collections.defaultdict(lambda: {
        "total_cases": 0,
        "investigations": 0,
        "citizen_inquiries": 0,
        "herbicide_cases": 0,
    })
    cat_counts: dict[str, collections.Counter] = {
        "classification": collections.Counter(),
        "method_of_application": collections.Counter(),
        "complaint_type": collections.Counter(),
        "ag_non_ag": collections.Counter(),
        "use_site": collections.Counter(),
        "investigation_type": collections.Counter(),
        "reason": collections.Counter(),
    }

    total_rows = 0
    date_fallback_count = 0
    total_investigations = 0
    total_citizen_inquiries = 0
    total_herbicide = 0
    total_samples_cases = 0
    total_penalty_cases = 0
    total_penalty_usd = 0.0

    for r in raw_rows[1:]:
        total_rows += 1
        ir = str(r[idx["IRNUMBER"]] or "").strip()
        is_ci = ir.upper().startswith("CI")
        if is_ci:
            total_citizen_inquiries += 1
        else:
            total_investigations += 1

        ir_year = parse_year_from_ir(ir)
        date_year = parse_year_from_date(r[idx["DATEINIATE"]])
        # Use IRNUMBER year when raw DATEINIATE is malformed or off-range (e.g. '01/06/201', '08/24/206')
        if date_year is not None and 2019 <= date_year <= 2026:
            year = date_year
        else:
            year = ir_year if ir_year is not None else 0
            date_fallback_count += 1

        county = normalize_county(str(r[idx["COINVEST"]] or ""))
        cls_raw = str(r[idx["CLASSIFIC"]] or "").strip()
        cls_norm = normalize_classification(cls_raw)
        is_herb = "herbicid" in cls_raw.lower()
        if is_herb:
            total_herbicide += 1

        meth_raw = str(r[idx["METHOFAPPL"]] or "").strip()
        meth_norm = METHOD_MAP.get(meth_raw.lower(), meth_raw if meth_raw else "(blank)")

        comp_raw = str(r[idx["TYPECOMPL"]] or "").strip()
        comp_norm = comp_raw.upper() if comp_raw.lower() == "ground" else (comp_raw if comp_raw else "(blank)")

        ag_raw = str(r[idx["AGNONAG"]] or "").strip()
        ag_norm = AG_MAP.get(ag_raw.lower(), ag_raw if ag_raw else "(blank)")

        us_raw = str(r[idx["USE SITE"]] or "").strip()
        us_norm = "N/A" if us_raw.lower() in ("n/a", "na") else (us_raw if us_raw else "(blank)")

        it_raw = str(r[idx["INVESTTYPE"]] or "").strip()
        it_norm = it_raw if it_raw else "(blank)"

        re_raw = str(r[idx["REASON"]] or "").strip()
        re_norm = re_raw if re_raw else "(blank)"

        ns_raw = r[idx["NOFSAMPLES"]]
        has_samples = False
        try:
            if ns_raw is not None and int(str(ns_raw).strip()) > 0:
                has_samples = True
        except ValueError:
            pass
        if has_samples:
            total_samples_cases += 1

        cp = parse_dollars(r[idx["CIVILPENAL"]])
        has_pen = cp > 0
        if has_pen:
            total_penalty_cases += 1
            total_penalty_usd += cp

        # Accumulate
        for bucket in (by_year[year], by_county[county], by_county_year[(county, year)]):
            bucket["total_cases"] += 1
            if is_ci:
                bucket["citizen_inquiries"] += 1
            else:
                bucket["investigations"] += 1
            if is_herb:
                bucket["herbicide_cases"] += 1

        if has_samples:
            by_year[year]["cases_with_samples"] += 1
        if has_pen:
            by_year[year]["cases_with_civil_penalty"] += 1
            by_year[year]["civil_penalty_usd"] += cp
            by_county[county]["cases_with_civil_penalty"] += 1
            by_county[county]["civil_penalty_usd"] += cp

        cat_counts["classification"][cls_norm] += 1
        cat_counts["method_of_application"][meth_norm] += 1
        cat_counts["complaint_type"][comp_norm] += 1
        cat_counts["ag_non_ag"][ag_norm] += 1
        cat_counts["use_site"][us_norm] += 1
        cat_counts["investigation_type"][it_norm] += 1
        cat_counts["reason"][re_norm] += 1

    # Write CSVs
    year_rows = []
    for y in sorted(by_year):
        d = by_year[y]
        year_rows.append({
            "year": y,
            "total_cases": d["total_cases"],
            "investigations": d["investigations"],
            "citizen_inquiries": d["citizen_inquiries"],
            "herbicide_cases": d["herbicide_cases"],
            "cases_with_samples": d["cases_with_samples"],
            "cases_with_civil_penalty": d["cases_with_civil_penalty"],
            "civil_penalty_usd": f"{d['civil_penalty_usd']:.2f}",
        })
    write_csv(
        out_dir / "ncda-cs-counts-by-year.csv",
        ["year", "total_cases", "investigations", "citizen_inquiries", "herbicide_cases", "cases_with_samples", "cases_with_civil_penalty", "civil_penalty_usd"],
        year_rows,
    )

    county_rows = []
    for c in sorted(by_county, key=lambda k: (-by_county[k]["total_cases"], k)):
        d = by_county[c]
        county_rows.append({
            "county": c,
            "total_cases": d["total_cases"],
            "investigations": d["investigations"],
            "citizen_inquiries": d["citizen_inquiries"],
            "herbicide_cases": d["herbicide_cases"],
            "cases_with_civil_penalty": d["cases_with_civil_penalty"],
            "civil_penalty_usd": f"{d['civil_penalty_usd']:.2f}",
        })
    write_csv(
        out_dir / "ncda-cs-counts-by-county.csv",
        ["county", "total_cases", "investigations", "citizen_inquiries", "herbicide_cases", "cases_with_civil_penalty", "civil_penalty_usd"],
        county_rows,
    )

    cy_rows = []
    for (c, y) in sorted(by_county_year):
        d = by_county_year[(c, y)]
        cy_rows.append({
            "county": c,
            "year": y,
            "total_cases": d["total_cases"],
            "investigations": d["investigations"],
            "citizen_inquiries": d["citizen_inquiries"],
            "herbicide_cases": d["herbicide_cases"],
        })
    write_csv(
        out_dir / "ncda-cs-counts-by-county-year.csv",
        ["county", "year", "total_cases", "investigations", "citizen_inquiries", "herbicide_cases"],
        cy_rows,
    )

    cat_rows = []
    for dim, counter in cat_counts.items():
        for val, cnt in counter.most_common():
            cat_rows.append({"dimension": dim, "value": val, "count": cnt})
    write_csv(
        out_dir / "ncda-cs-counts-by-category.csv",
        ["dimension", "value", "count"],
        cat_rows,
    )

    summary = {
        "source_file": in_path.name,
        "source_sha256": file_sha256,
        "source_bytes": file_bytes,
        "sheet": "Irtbl",
        "total_cases": total_rows,
        "investigations": total_investigations,
        "citizen_inquiries": total_citizen_inquiries,
        "herbicide_mentioning_cases": total_herbicide,
        "cases_with_samples": total_samples_cases,
        "cases_with_civil_penalty": total_penalty_cases,
        "civil_penalty_usd_total": round(total_penalty_usd, 2),
        "distinct_counties_normalized": len(by_county),
        "date_year_fallbacks_to_irnumber": date_fallback_count,
        "years": [r["year"] for r in year_rows],
        "mappable_rows": 0,
        "staged_rows": 0,
        "status": "document_only_not_mappable",
        "reason_not_mappable": (
            "Enforcement investigation and citizen inquiry case log; contains no pesticide "
            "application quantities (lbs, gallons, or acres), no application coordinates or "
            "sections, and includes unsubstantiated complaints, no-detects, withdrawals, "
            "licensing, storage, and disposal cases. Only PII-free aggregate counts are committed."
        ),
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
