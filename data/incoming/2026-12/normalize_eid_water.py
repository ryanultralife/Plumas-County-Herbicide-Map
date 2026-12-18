#!/usr/bin/env python3
"""El Dorado Irrigation District (EID): PRR-2026-272 (10 PDFs, released 2026-12-18).

Inputs (raw folder, kept out of the repo):
  * 9 BSK Associates Triennial Testing drinking-water analytical reports (2022 & 2025)
    for three EID water treatment plants:
      - RAWTP (Reservoir A WTP)
      - EDHWTP (El Dorado Hills WTP)
      - R1WTP (Reservoir 1 WTP)
  * 1 email PDF regarding a June 22, 2026 EID Board meeting on USFS Caldor Fire restoration
    activities in the Tahoe Basin (manifest only; notes EID's statement that source-water
    herbicide residue testing across all 5 WTPs showed non-detect).

Outputs (data/incoming/2026-12/eid-water/):
  eid-water-file-manifest.csv                   sha256, pages, WTP site, sample date, category
  eid-water-triennial-soc-results-2022-2025.csv all SOC / herbicide / pesticide analytical results
  normalize_summary.json

Privacy:
  * Sampler names (Sampled By), Report To staff names, and all email addresses, phone numbers,
    and street addresses are excluded. Every written cell is checked against email/phone/street regexes.
  * Classification: reference_or_monitoring_only (0 herbicide applications; drinking water monitoring only).

Usage (from repo root):
    python data/incoming/2026-12/normalize_eid_water.py <raw folder>
"""
import os
import sys
import re
import csv
import json
import hashlib
import warnings
import subprocess
import collections

warnings.filterwarnings("ignore", category=FutureWarning)
import pymupdf as fitz

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "eid-water")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
STREET = re.compile(
    r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z]*\s+){0,3}"
    r"(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Way|Court|Ct)\b\.?",
    re.I,
)

# SOC / Herbicide / Pesticide EPA drinking water methods
SOC_METHODS = {
    "EPA 504.1", "EPA 505", "EPA 515.4", "EPA 525.2", "EPA 525.3",
    "EPA 531.2", "EPA 547", "EPA 548.1", "EPA 549.2", "EPA 1613B",
}

ROW_RE = re.compile(
    r"^\s*(?P<analyte>.+?)\s{2,}(?P<method>EPA\s+\d+(?:\.\d+)?[A-Z]?)\s+"
    r"(?P<result>ND|[<>]?\d+(?:\.\d+)?)\s+(?P<rl>\d+(?:\.\d+)?)\s+(?P<units>\S+)\s+"
    r"(?P<mult>\d+(?:\.\d+)?)(?:\s+(?P<mcl>\d+(?:\.\d+)?))?"
)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def clean(s):
    return " ".join(str(s or "").replace("\u00a0", " ").split()).strip()


def write_csv(filename, rows, cols=None):
    if not rows:
        return
    cols = cols or list(rows[0].keys())
    for r in rows:
        for k, v in r.items():
            sv = str(v or "")
            assert not EMAIL.search(sv), f"Email leak in {filename}.{k}: {sv}"
            assert not PHONE.search(sv), f"Phone leak in {filename}.{k}: {sv}"
            assert not STREET.search(sv), f"Street leak in {filename}.{k}: {sv}"
    outp = os.path.join(OUT, filename)
    with open(outp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def parse_bsk_pdf(fp, fn):
    doc = fitz.open(fp)
    n_pages = len(doc)
    coa_pages = [
        i + 1 for i in range(n_pages)
        if "Certificate of Analysis" in doc[i].get_text("text") and "Sample ID:" in doc[i].get_text("text")
    ]
    doc.close()
    if not coa_pages:
        return n_pages, []

    txt = subprocess.run(
        ["pdftotext", "-layout", "-f", str(min(coa_pages)), "-l", str(max(coa_pages)), fp, "-"],
        capture_output=True, text=True, check=True,
    ).stdout

    results = []
    sample_id = ""
    sample_desc = ""
    sample_date = ""
    matrix = ""
    m_fn = re.match(r"^(\d{4})_(\d{2})_(\d{2})_([A-Z0-9]+)_", fn)
    wtp_site = m_fn.group(4) if m_fn else ""
    fn_date = f"{m_fn.group(1)}-{m_fn.group(2)}-{m_fn.group(3)}" if m_fn else ""

    for line in txt.splitlines():
        m_sid = re.search(r"Sample ID:\s*(\S+)", line)
        if m_sid:
            sample_id = m_sid.group(1)
        m_dt = re.search(r"Sample Date\s*-\s*Time:\s*(\d{2})/(\d{2})/(\d{4})", line)
        if m_dt:
            sample_date = f"{m_dt.group(3)}-{m_dt.group(1)}-{m_dt.group(2)}"
        m_sd = re.search(r"Sample Description:\s*([A-Za-z0-9_\-\s]+?)(?:\s{2,}|Sample Type:|$)", line)
        if m_sd:
            sample_desc = clean(m_sd.group(1))
        m_mx = re.search(r"Matrix:\s*(.+)$", line)
        if m_mx:
            matrix = clean(m_mx.group(1))

        if "Surrogate:" in line:
            continue
        m = ROW_RE.match(line)
        if not m:
            continue
        method = clean(m.group("method"))
        if method not in SOC_METHODS:
            continue
        res = clean(m.group("result"))
        results.append({
            "wtp_site": wtp_site,
            "sample_description": sample_desc,
            "sample_id": sample_id,
            "sample_date": sample_date or fn_date,
            "matrix": matrix,
            "method": method,
            "analyte": clean(m.group("analyte")),
            "result": res,
            "is_detect": "false" if res.upper() == "ND" else "true",
            "rl": clean(m.group("rl")),
            "units": clean(m.group("units")),
            "mcl_primary": clean(m.group("mcl") or ""),
            "source_file": fn,
        })
    return n_pages, results


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    all_results = []

    for fn in sorted(os.listdir(raw)):
        if not fn.lower().endswith(".pdf"):
            continue
        fp = os.path.join(raw, fn)
        if "Triennial" in fn:
            n_pages, rows = parse_bsk_pdf(fp, fn)
            all_results.extend(rows)
            m_fn = re.match(r"^(\d{4})_(\d{2})_(\d{2})_([A-Z0-9]+)_", fn)
            manifest.append({
                "filename": fn,
                "sha256": sha256_file(fp),
                "size_bytes": os.path.getsize(fp),
                "pages": n_pages,
                "wtp_site": m_fn.group(4) if m_fn else "",
                "sample_date": f"{m_fn.group(1)}-{m_fn.group(2)}-{m_fn.group(3)}" if m_fn else "",
                "soc_analyte_rows": len(rows),
                "category": "drinking_water_triennial_lab_report",
                "privacy_status": "extracted_sampler_and_staff_names_removed",
            })
        else:
            doc = fitz.open(fp)
            n_pages = len(doc)
            doc.close()
            manifest.append({
                "filename": fn,
                "sha256": sha256_file(fp),
                "size_bytes": os.path.getsize(fp),
                "pages": n_pages,
                "wtp_site": "",
                "sample_date": "2026-06-17",
                "soc_analyte_rows": 0,
                "category": "correspondence_board_meeting_invitation",
                "privacy_status": "manifest_only_staff_emails_and_phones_withheld",
            })

    all_results.sort(key=lambda r: (r["sample_date"], r["wtp_site"], r["method"], r["analyte"]))
    write_csv("eid-water-file-manifest.csv", manifest)
    write_csv("eid-water-triennial-soc-results-2022-2025.csv", all_results)

    detects = [r for r in all_results if r["is_detect"] == "true"]
    summary = {
        "agency": "El Dorado Irrigation District (EID)",
        "request_id": "PRR-2026-272",
        "classification": "reference_or_monitoring_only",
        "loaded": False,
        "files_total": len(manifest),
        "lab_reports": 9,
        "correspondence_files": 1,
        "wtp_sites": sorted(set(r["wtp_site"] for r in all_results)),
        "sample_dates": sorted(set(r["sample_date"] for r in all_results)),
        "methods_parsed": dict(sorted(collections.Counter(r["method"] for r in all_results).items())),
        "soc_analyte_rows_total": len(all_results),
        "soc_detects_total": len(detects),
        "soc_detects": detects[:10],
        "location_precision": "water_treatment_plant_intake",
        "confidence": "high",
        "privacy_withheld": [
            "BSK lab Report To and Sampled By staff names",
            "All email addresses, phone numbers, and staff names from the June 2026 USFS/EID board meeting invitation email",
        ],
    }
    with open(os.path.join(OUT, "normalize_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {os.path.basename(sys.argv[0])} <raw folder>")
    main(sys.argv[1])
