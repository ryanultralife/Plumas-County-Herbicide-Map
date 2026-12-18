#!/usr/bin/env python3
"""Normalize Nevada Irrigation District (NID) 2020-2025 Aquatic Pesticide Monitoring Results.

Parses all 6 single-page landscape PDFs (2020-2025) into a clean water-quality
monitoring CSV. COMPLETELY STRIPS the 'Employee' column (staff surnames) and
excludes the PRA response letter correspondence from tabular output.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_pages(path: Path) -> int:
    out = subprocess.check_output(["pdfinfo", str(path)], stderr=subprocess.DEVNULL, text=True)
    for line in out.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    return 0


def parse_nid_pdf(path: Path, year: int) -> list[dict]:
    txt = subprocess.check_output(
        ["pdftotext", "-layout", str(path), "-"], stderr=subprocess.DEVNULL, text=True
    )
    rows = []
    for line in txt.splitlines():
        if not re.match(r"^\s*\d{4,6}-\d+", line):
            continue
        toks = re.split(r"\s{2,}", line.strip())
        if len(toks) < 10:
            continue
        sample_id = toks[0].strip()
        sample_date_raw = toks[1].strip()
        # toks[2] is Employee -> INTENTIONALLY DROPPED FOR PRIVACY
        # Find county token (Nevada/Placer/Sierra/Yuba)
        cnty_idx = -1
        for i in range(3, min(8, len(toks))):
            if toks[i].strip() in {"Nevada", "Placer", "Sierra", "Yuba"}:
                cnty_idx = i
                break
        if cnty_idx < 0:
            continue
        facility_no = toks[3].strip() if cnty_idx >= 4 else ""
        facility = " ".join(toks[4:cnty_idx]).strip() if cnty_idx > 4 else ""
        county = toks[cnty_idx].strip()

        # Find Latitude/Longitude DMS tokens after county
        lat_idx = -1
        for i in range(cnty_idx + 1, min(cnty_idx + 6, len(toks))):
            if "°" in toks[i]:
                lat_idx = i
                break
        if lat_idx < 0 or lat_idx + 1 >= len(toks):
            continue
        mid = toks[cnty_idx + 1 : lat_idx]
        water_body = mid[0].strip() if len(mid) >= 1 else ""
        location = " ".join(mid[1:]).strip() if len(mid) >= 2 else ""
        lat_dms = toks[lat_idx].strip()
        lon_dms = toks[lat_idx + 1].strip()
        tokens = toks[lat_idx + 2 :]

        active_ing = ""
        analyte = ""
        conc_ppb = ""
        analysis_date = ""
        method = ""
        lab = ""
        sample_type = ""

        for idx, tok in enumerate(tokens):
            tl = tok.lower()
            if not active_ing and tl in {"copper", "acrolein", "glyphosate", "endothall", "flumioxazin", "imazapyr", "triclopyr", "diquat", "2,4-d"}:
                active_ing = tok
                for k in range(idx + 1, min(idx + 4, len(tokens))):
                    if re.search(r"(copper|acrolein|glyphosate|endothall|dissolved|total|none)", tokens[k], re.I):
                        analyte = tokens[k]
                        break
            if re.match(r"^(Pre|Event|Post|Background|Compliance)", tok, re.I) and not sample_type:
                sample_type = tok
            if re.match(r"^(EPA|SM|ASTM)\s*[0-9]", tok, re.I) and not method:
                method = tok
            if re.match(r"^\d{1,2}/\d{1,2}/\d{2,4}$", tok) and not analysis_date:
                analysis_date = tok
            if re.match(r"^(ND|<\s*[0-9.]+|[0-9]+(?:\.[0-9]+)?)$", tok):
                if idx >= len(tokens) - 3:
                    conc_ppb = tok

        if tokens and re.search(r"(Lab|Babcock|Sierra|Cranmer|Alpha|Eurofins|TestAmerica|PACE|BSK|NID|Weck|Enthalpy|BC)", tokens[-1], re.I):
            lab = tokens[-1]
        elif len(tokens) >= 2 and re.search(r"(Lab|Babcock|Sierra|Cranmer|Alpha|Eurofins|TestAmerica|PACE|BSK|NID|Weck|Enthalpy|BC)", tokens[-2], re.I):
            lab = tokens[-2]

        dm = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})", sample_date_raw)
        if dm:
            mo, dy, yr = dm.group(1).zfill(2), dm.group(2).zfill(2), dm.group(3)
            if len(yr) == 2:
                yr = "20" + yr
            sample_date = f"{yr}-{mo}-{dy}"
        else:
            sample_date = sample_date_raw

        rows.append(
            {
                "agency": "Nevada Irrigation District",
                "report_year": str(year),
                "sample_id": sample_id,
                "sample_date": sample_date,
                "facility_no": facility_no,
                "facility_name": facility,
                "county": county,
                "water_body": water_body,
                "location_code_or_desc": location,
                "latitude_dms_raw": lat_dms,
                "longitude_dms_raw": lon_dms,
                "active_ingredient": active_ing,
                "analyte": analyte,
                "sample_type": sample_type,
                "analysis_date": analysis_date,
                "analytical_method": method,
                "concentration_ppb": conc_ppb,
                "laboratory": lab,
                "record_type": "aquatic_pesticide_water_monitoring",
                "confidence": "high",
                "source_file": path.name,
            }
        )
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True)
    ap.add_argument("--output-dir", required=True)
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    manifest = []
    for p in sorted(in_dir.glob("*.pdf")):
        m = re.match(r"^(20\d{2})_AquaticPesticideMonitoringResults\.pdf$", p.name)
        if m:
            yr = int(m.group(1))
            parsed = parse_nid_pdf(p, yr)
            rows.extend(parsed)
            doc_type = "aquatic_pesticide_monitoring_table"
            rows_extracted = len(parsed)
        else:
            doc_type = "pra_response_letter"
            rows_extracted = 0
        manifest.append(
            {
                "filename": p.name,
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
                "pages": pdf_pages(p),
                "doc_type": doc_type,
                "classification": "reference_or_monitoring_only",
                "rows_extracted": rows_extracted,
            }
        )

    rows.sort(key=lambda r: (r["report_year"], r["sample_date"], r["sample_id"]))

    with (out_dir / "nid-aquatic-pesticide-monitoring-2020-2025.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    with (out_dir / "nid-file-manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
        w.writeheader()
        w.writerows(manifest)

    summary = {
        "agency": "Nevada Irrigation District",
        "counties": sorted({r["county"] for r in rows if r["county"]}),
        "loaded": False,
        "total_pdfs": len(manifest),
        "monitoring_rows_extracted": len(rows),
        "rows_by_year": dict(sorted(Counter(r["report_year"] for r in rows).items())),
        "rows_by_county": dict(sorted(Counter(r["county"] for r in rows).items())),
        "classification_overall": "reference_or_monitoring_only",
        "note": "Water-quality monitoring results under the NPDES Aquatic Pesticide Permit (not application records for public.applications). Source PDFs contain a known latitude typo (54 deg N instead of 38 deg N) on some Sailors Ravine rows in 2022-2025; raw DMS strings are preserved verbatim without alteration.",
        "privacy_redactions": [
            "Employee surname column completely stripped from all 2020-2025 monitoring rows",
            "PRA response letter correspondence excluded from tabular output",
        ],
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
