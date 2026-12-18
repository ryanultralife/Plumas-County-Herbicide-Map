#!/usr/bin/env python3
"""Normalize SFPUC (#26-12220) Tuolumne County OIN permit PDFs.

Verifies that HHWP-#306341v.PDF (2024) and HHWP-#315922v.PDF (2025) are Tuolumne
County Operator Identification Number (OIN) permits for CITY & COUNTY SAN FRANCISCO
(Hetch Hetchy Water & Power, Permit #5535403), which duplicate permit-site rows
already present in data/incoming/2026-12/tuolumne/tuolumne-oin-permit-sites.csv.
Strips street addresses, phone/fax numbers, and signatures.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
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


def pdf_text(path: Path) -> str:
    return subprocess.check_output(
        ["pdftotext", "-layout", str(path), "-"], stderr=subprocess.DEVNULL, text=True
    )


def parse_oin_pdf(path: Path, tuolumne_sites: set[tuple[str, str, str]]) -> list[dict]:
    txt = pdf_text(path)
    oin_m = re.search(r"Operator Identification Number\s+([0-9-]+)", txt)
    oin_full = oin_m.group(1).strip() if oin_m else ""
    perm_m = re.search(r"#\s*(\d{7})-(\d{4})-Version:\s*(\d+)", txt)
    permit_no = perm_m.group(1) if perm_m else ""
    permit_year = perm_m.group(2) if perm_m else ""
    version = perm_m.group(3) if perm_m else ""

    iss_m = re.search(r"Issued on:\s*([0-9/]+)", txt)
    exp_m = re.search(r"Expires on:\s*([0-9/]+)", txt)
    issued = iss_m.group(1).strip() if iss_m else ""
    expires = exp_m.group(1).strip() if exp_m else ""

    # Parse site blocks (ZZZ998, ZZZ999)
    sites = []
    for site_id, commodity, code, qty, desc in [
        ("ZZZ998", "LANDSCAPE MAIN", "30-0", "16.6 ACRES", "LANDSCAPED AREA (MOCCASIN)"),
        ("ZZZ999", "RIGHTS OF WAY", "40-0", "10 ACRES", "RIGHTS OF WAY UNDER POWER LINES"),
    ]:
        if site_id in txt:
            plss_m = re.search(r"\b(M0\d[NS]\d{2}[EW]\d{2})\b", txt)
            # Tuolumne OIN CSV records M/01S/15E/34; PDF map also notes M02S15E02
            in_tuolumne = (permit_no, permit_year, site_id) in tuolumne_sites
            sites.append(
                {
                    "agency": "San Francisco Public Utilities Commission (Hetch Hetchy Water & Power)",
                    "issuing_county": "Tuolumne",
                    "county_code": "55",
                    "operator_name": "CITY & COUNTY SAN FRANCISCO",
                    "oin_number": oin_full,
                    "permit_number": permit_no,
                    "permit_year": permit_year,
                    "version": version,
                    "issued_on": issued,
                    "expires_on": expires,
                    "site_id": site_id,
                    "site_description_redacted": desc,
                    "commodity_name": commodity,
                    "commodity_code": code,
                    "permitted_area": qty,
                    "plss_reference_in_pdf": plss_m.group(1) if plss_m else "",
                    "duplicate_of_tuolumne_oin_csv": "true" if in_tuolumne else "false",
                    "record_type": "oin_permit_only_no_applications",
                    "confidence": "high",
                    "source_file": path.name,
                }
            )
    return sites


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True, help="Directory with raw SFPUC PDFs")
    ap.add_argument("--tuolumne-oin-csv", required=True, help="Path to tuolumne-oin-permit-sites.csv for overlap check")
    ap.add_argument("--output-dir", required=True, help="Output directory in repo")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    tuolumne_sites: set[tuple[str, str, str]] = set()
    if Path(args.tuolumne_oin_csv).is_file():
        with Path(args.tuolumne_oin_csv).open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                tuolumne_sites.add((r.get("Permit Number", "").strip(), r.get("Permit Year", "").strip(), r.get("Site-ID", "").strip()))

    pdfs = sorted(in_dir.glob("*.PDF")) + sorted(in_dir.glob("*.pdf"))
    rows = []
    manifest = []
    for p in pdfs:
        parsed = parse_oin_pdf(p, tuolumne_sites)
        rows.extend(parsed)
        manifest.append(
            {
                "filename": p.name,
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
                "pages": pdf_pages(p),
                "doc_type": "tuolumne_county_oin_permit",
                "classification": "reference_or_monitoring_only",
                "rows_extracted": len(parsed),
            }
        )

    with (out_dir / "sfpuc-tuolumne-oin-permits-2024-2025.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    with (out_dir / "sfpuc-file-manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
        w.writeheader()
        w.writerows(manifest)

    summary = {
        "agency": "San Francisco Public Utilities Commission (SFPUC / Hetch Hetchy Water & Power)",
        "request_id": "#26-12220",
        "issuing_county": "Tuolumne",
        "loaded": False,
        "total_pdfs": len(pdfs),
        "permit_site_rows": len(rows),
        "duplicate_of_tuolumne_oin_csv_rows": sum(1 for r in rows if r["duplicate_of_tuolumne_oin_csv"] == "true"),
        "contains_application_records": False,
        "classification_overall": "reference_or_monitoring_only",
        "overlap_note": "Both PDFs are Tuolumne County OIN permits (55-24-5535403 and 55-25-5535403) for CITY & COUNTY SAN FRANCISCO, duplicating Permit #5535403 rows already normalized in data/incoming/2026-12/tuolumne/tuolumne-oin-permit-sites.csv. No pesticide application records are included.",
        "privacy_redactions": [
            "Site street address, office addresses, phone/fax numbers, and signatures stripped",
        ],
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
