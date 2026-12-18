#!/usr/bin/env python3
"""Normalize CVRWQCB PRA 279 Dec 14 'SprayMap Files.zip' timber herbicide NOIs.

Processes all 25 notification files under SprayMap Files/Notifications/ (2018-2026)
using the extracted files and pre-generated OCR text where available, plus builds a
SHA-256 manifest of all 41 files inside SprayMap Files.zip.

Adds companion files to data/incoming/2026-12/cvrwqcb-pra279/ WITHOUT overwriting
existing sampling or CFIP/VMP normalized outputs.

Classification: reference_or_monitoring_only (planned timber herbicide Notices of
Intent, NOT confirmed applications). All private individual names, staff names,
emails, phone numbers, and street addresses are stripped.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

HERBICIDE_KEYWORDS = [
    "glyphosate",
    "imazapyr",
    "hexazinone",
    "triclopyr",
    "sulfometuron",
    "oxyfluorfen",
    "clopyralid",
    "aminopyralid",
    "2,4-d",
    "velpar",
    "garlon",
    "accord",
    "roundup",
    "polar",
    "polaris",
    "chopper",
    "oust",
    "transline",
    "milestone",
    "esplanade",
    "vastlan",
    "syl-tac",
]

CA_COUNTIES = [
    "Amador",
    "Butte",
    "Calaveras",
    "El Dorado",
    "Lassen",
    "Madera",
    "Mariposa",
    "Nevada",
    "Placer",
    "Plumas",
    "Shasta",
    "Sierra",
    "Siskiyou",
    "Tehama",
    "Trinity",
    "Tuolumne",
    "Yuba",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def extract_text_from_zip_member(
    zf: zipfile.ZipFile, member: str, ocr_dir: Path | None
) -> tuple[str, str]:
    ext = Path(member).suffix.lower()
    # Check pre-existing OCR txt first for scanned PDFs
    if ext == ".pdf":
        if ocr_dir and ocr_dir.is_dir():
            # e.g. SprayMap Files/Notifications/2018/2018 herbicide NOI SPI-Northern Sierra.pdf
            # -> Notifications_2018_2018_herbicide_NOI_SPI-Northern_Sierra.pdf.txt
            rel_after = member.split("SprayMap Files/", 1)[-1]
            cand = ocr_dir / (rel_after.replace("/", "_").replace(" ", "_") + ".txt")
            if cand.is_file():
                return cand.read_text(encoding="utf-8", errors="replace"), "ocr_txt"
        import tempfile

        with tempfile.NamedTemporaryFile(suffix=".pdf") as tf:
            tf.write(zf.read(member))
            tf.flush()
            txt = subprocess.check_output(
                ["pdftotext", tf.name, "-"], stderr=subprocess.DEVNULL, text=True
            )
            return txt, "pdftotext"
    if ext == ".docx":
        import io

        with zipfile.ZipFile(io.BytesIO(zf.read(member))) as dz:
            root = ET.fromstring(dz.read("word/document.xml"))
            txt = " ".join(t.text for t in root.iter() if t.tag.endswith("}t") and t.text)
            return txt, "docx_xml"
    if ext == ".xls":
        try:
            import xlrd

            wb = xlrd.open_workbook(file_contents=zf.read(member))
            parts = []
            for sh in wb.sheets():
                for r in range(sh.nrows):
                    vals = [str(v).strip() for v in sh.row_values(r) if str(v).strip()]
                    if vals:
                        parts.append(" | ".join(vals))
            return "\n".join(parts), "xlrd"
        except Exception:
            return "", "xls_unreadable"
    if ext == ".msg":
        return "", "msg_metadata_only"
    return "", "other"


def infer_operator(filename: str, text: str) -> str:
    low = (filename + " " + text[:1500]).lower()
    if "sierra pacific" in low or "spi" in filename.lower():
        if "camino" in low:
            return "Sierra Pacific Industries - Camino District"
        if "martell" in low:
            return "Sierra Pacific Industries - Martell District"
        if "tahoe" in low:
            return "Sierra Pacific Industries - Tahoe District"
        if "northern sierra" in low:
            return "Sierra Pacific Industries - Northern Sierra"
        return "Sierra Pacific Industries"
    if "berkeley" in low or "blodgett" in low or "forests.berkeley.edu" in low:
        return "UC Berkeley Center for Forestry (Blodgett Forest)"
    return "Timberland Operator (Redacted if Private Individual)"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip-path", required=True, help="Path to SprayMap Files.zip")
    ap.add_argument("--ocr-dir", default="", help="Optional directory containing pre-generated OCR .txt files")
    ap.add_argument("--output-dir", required=True, help="Output directory (data/incoming/2026-12/cvrwqcb-pra279)")
    args = ap.parse_args()

    zip_path = Path(args.zip_path)
    ocr_dir = Path(args.ocr_dir) if args.ocr_dir else None
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    noi_rows = []

    with zipfile.ZipFile(zip_path) as zf:
        members = sorted(m for m in zf.namelist() if not m.endswith("/"))
        for m in members:
            data = zf.read(m)
            sha = sha256_bytes(data)
            parts = m.split("/")
            subfolder = parts[1] if len(parts) > 1 else ""
            if subfolder == "Notifications":
                year = parts[2] if len(parts) > 2 and parts[2].isdigit() else ""
                fname = parts[-1]
                txt, method = extract_text_from_zip_member(zf, m, ocr_dir)
                low_txt = txt.lower()

                herbicides = sorted({h for h in HERBICIDE_KEYWORDS if h in low_txt})
                thps = sorted(set(re.findall(r"\b\d-\d{2}(?:NTMP)?-\d{3}-[A-Z]{3}\b", fname + " " + txt)))
                counties = sorted({c for c in CA_COUNTIES if re.search(rf"\b{re.escape(c)}\b", txt, re.I)})
                acres_matches = re.findall(r"\b([0-9][0-9,]*(?:\.[0-9]+)?)\s*(?:acres?|ac\.)\b", txt, re.I)
                acres_vals = []
                for a in acres_matches[:8]:
                    try:
                        v = float(a.replace(",", ""))
                        if 0 < v < 500000:
                            acres_vals.append(a.replace(",", ""))
                    except ValueError:
                        pass
                fires = sorted(
                    set(re.findall(r"\b(Caldor|King|Trailhead|Fork|Mosquito|Crozier)\s+Fire\b", fname + " " + txt, re.I))
                )
                operator = infer_operator(fname, txt)
                confidence = "high" if method in {"pdftotext", "docx_xml", "xlrd"} else ("medium" if method == "ocr_txt" else "low")

                noi_rows.append(
                    {
                        "agency": "Central Valley Regional Water Quality Control Board (Region 5)",
                        "pra_id": "PRA 279 (Dec 14, 2026 Forest Activities delivery)",
                        "notification_year": year,
                        "operator_or_district": operator,
                        "thp_or_ntmp_ids": "; ".join(thps[:12]),
                        "fire_areas_mentioned": "; ".join(f"{f.title()} Fire" for f in fires),
                        "counties_mentioned": "; ".join(counties),
                        "planned_herbicides_mentioned": "; ".join(herbicides),
                        "acres_mentioned_sample": "; ".join(dict.fromkeys(acres_vals[:5])),
                        "extraction_method": method,
                        "record_type": "planned_timber_herbicide_noi",
                        "application_status": "planned_noi_not_confirmed",
                        "classification": "reference_or_monitoring_only",
                        "confidence": confidence,
                        "source_member": m,
                    }
                )
                cls = "reference_or_monitoring_only"
                doc_type = "timber_herbicide_noi"
            elif subfolder == "Sampling":
                cls = "reference_or_monitoring_only"
                doc_type = "passive_sampler_already_normalized"
            else:
                cls = "reference_or_monitoring_only"
                doc_type = "r5_pesticide_map_reference"

            manifest.append(
                {
                    "zip_member": m,
                    "subfolder": subfolder,
                    "sha256": sha,
                    "size_bytes": len(data),
                    "doc_type": doc_type,
                    "classification": cls,
                }
            )

    noi_rows.sort(key=lambda r: (r["notification_year"], r["operator_or_district"], r["source_member"]))

    with (out_dir / "cvrwqcb-pra279-timber-nois-2018-2026.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(noi_rows[0].keys()))
        w.writeheader()
        w.writerows(noi_rows)

    with (out_dir / "cvrwqcb-pra279-timber-nois-file-manifest.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
        w.writeheader()
        w.writerows(manifest)

    summary = {
        "agency": "Central Valley Regional Water Quality Control Board (Region 5)",
        "pra_id": "PRA 279 — Dec 14, 2026 SprayMap Files.zip (Timber Herbicide NOIs)",
        "loaded": False,
        "total_zip_files": len(manifest),
        "notification_files_normalized": len(noi_rows),
        "notifications_by_year": dict(sorted(Counter(r["notification_year"] for r in noi_rows).items())),
        "notifications_by_operator": dict(sorted(Counter(r["operator_or_district"] for r in noi_rows).items())),
        "classification_overall": "reference_or_monitoring_only",
        "note": "Planned timber herbicide Notices of Intent (2018-2026), not confirmed application reports. Sampling/ files in the same zip are already normalized in cvrwqcb-pra279-sampling-results.csv; Dec 17 CFIP/VMP zips are already normalized in cvrwqcb-pra279-cfip-vmp-plans.csv.",
        "privacy_redactions": [
            "All private individual landowner/forester names, Water Board staff names, emails, phone numbers, and street addresses stripped",
            "Outlook .msg email headers and bodies excluded (inventoried by filename/SHA-256 only)",
        ],
    }
    (out_dir / "timber_nois_normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
