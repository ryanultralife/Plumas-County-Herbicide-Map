#!/usr/bin/env python3
"""Normalize Ventura County Public Works (#26-5484) herbicide records.

Extracts:
1. Activity P414 - Complete Log.cleaned.pdf (2020 to 2026-12-09):
   - Extracts ONLY 'part' (pesticide/material) rows joined with 'workqty' (acres)
     rows by (WorkOrder, Date, Project No, Mgmt Unit).
   - COMPLETELY DROPS all 'labor' rows (employee names/IDs), 'equip' rows, and costs.
2. Roundup Usage Report.pdf: annual Roundup gallons & acres summary (2020-2026).
3. Weed Spraying Log - All Worksheets.cleaned.pdf: road/ditch spray worksheet
   inventory by area/overhead code (no staff names).
4. Complete SHA-256 manifest of all 13 files in the Ventura release, noting that
   Current 2020-2026 opid & restricted materials.xlsx is already normalized in
   data/incoming/2026-12/ventura/ and the 7 scanned Monthly Pesticide Use Reports
   PDFs (238 pages) are summary_only_or_pur_duplicate / needs_transcription.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_pages(path: Path) -> int:
    try:
        out = subprocess.check_output(
            ["pdfinfo", str(path)], stderr=subprocess.DEVNULL, text=True
        )
        for line in out.splitlines():
            if line.startswith("Pages:"):
                return int(line.split(":", 1)[1].strip())
    except Exception:
        pass
    return 0


def pdf_text(path: Path) -> str:
    return subprocess.check_output(
        ["pdftotext", "-layout", str(path), "-"], stderr=subprocess.DEVNULL, text=True
    )


def norm_date(d: str) -> tuple[str, str]:
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(20\d{2})$", d.strip())
    if not m:
        return d.strip(), ""
    mo, dy, yr = m.group(1).zfill(2), m.group(2).zfill(2), m.group(3)
    return f"{yr}-{mo}-{dy}", yr


def parse_activity_p414(pdf_path: Path) -> list[dict]:
    txt = pdf_text(pdf_path)
    part_rows = []
    wq_map: dict[tuple[str, str, str, str], list[tuple[str, str]]] = defaultdict(list)

    for line in txt.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("workqty "):
            toks = re.split(r"\s{2,}", s)
            # Example: ['workqty', 'ACRES', 'ACRES', '13.54 2/18/2020', '0', '$0.00 153', 'P6076020', 'P414', ...remarks?, 'WP20200218']
            if len(toks) >= 8 and "ACRES" in toks[1]:
                dm = re.search(r"([0-9.,]+)\s+(\d{1,2}/\d{1,2}/20\d{2})", " ".join(toks[2:5]))
                if not dm:
                    continue
                acres = dm.group(1).replace(",", "")
                date_iso, _ = norm_date(dm.group(2))
                # Find P414 index
                try:
                    p_idx = toks.index("P414")
                except ValueError:
                    continue
                proj = toks[p_idx - 1] if p_idx >= 1 else ""
                mgmt_tok = toks[p_idx - 2] if p_idx >= 2 else ""
                mgmt = mgmt_tok.split()[-1] if mgmt_tok else ""
                tail = toks[p_idx + 1 :]
                wo = tail[-1] if tail else ""
                remarks = " ".join(tail[:-1]).strip() if len(tail) > 1 else ""
                wq_map[(date_iso, mgmt, proj, wo)].append((acres, remarks))
        elif s.startswith("part "):
            toks = re.split(r"\s{2,}", s)
            if len(toks) < 8:
                continue
            code_id = toks[1].strip()
            desc = toks[2].strip()
            # Locate date token (contains MM/DD/YYYY)
            date_idx = -1
            qty = ""
            date_iso = ""
            yr = ""
            for idx, tok in enumerate(toks):
                dm = re.search(r"([0-9.,]+)\s+(\d{1,2}/\d{1,2}/20\d{2})", tok)
                if dm:
                    qty = dm.group(1).replace(",", "")
                    date_iso, yr = norm_date(dm.group(2))
                    date_idx = idx
                    break
                if re.match(r"^\d{1,2}/\d{1,2}/20\d{2}$", tok) and idx > 0:
                    qty = toks[idx - 1].replace(",", "")
                    date_iso, yr = norm_date(tok)
                    date_idx = idx
                    break
            if date_idx < 0:
                continue
            # Material class and UOM are between desc (idx 2) and date_idx
            mid = toks[3:date_idx]
            if len(mid) >= 2:
                cls = mid[0].strip()
                uom = mid[1].strip()
            elif len(mid) == 1:
                cls = ""
                uom = mid[0].strip()
            else:
                cls = ""
                uom = ""
            # Locate activity token (P414)
            try:
                p_idx = toks.index("P414")
            except ValueError:
                continue
            proj = toks[p_idx - 1] if p_idx >= 1 else ""
            mgmt_tok = toks[p_idx - 2] if p_idx >= 2 else ""
            mgmt = mgmt_tok.split()[-1] if mgmt_tok else ""
            tail = toks[p_idx + 1 :]
            wo = tail[-1] if tail else ""
            remarks = " ".join(tail[:-1]).strip() if len(tail) > 1 else ""
            part_rows.append(
                {
                    "code_id": code_id,
                    "product_name": desc,
                    "material_class": cls,
                    "quantity_used": qty,
                    "quantity_unit": uom,
                    "application_date": date_iso,
                    "application_year": yr,
                    "mgmt_unit": mgmt,
                    "project_no": proj,
                    "activity": "P414",
                    "part_remarks": remarks,
                    "work_order": wo,
                }
            )

    out = []
    for r in part_rows:
        key = (r["application_date"], r["mgmt_unit"], r["project_no"], r["work_order"])
        wqs = wq_map.get(key, [])
        acres_vals = [a for a, _ in wqs if a]
        wq_remarks = [rm for _, rm in wqs if rm]
        remarks_all = "; ".join(dict.fromkeys([x for x in [r["part_remarks"], *wq_remarks] if x]))
        yr_int = int(r["application_year"]) if r["application_year"].isdigit() else 0
        pur_overlap = (
            "pur_2020_2025_overlap_no_plss"
            if 2020 <= yr_int <= 2025
            else "post_pur_2025_confirmed_needs_geocoding"
        )
        out.append(
            {
                "agency": "Ventura County Public Works Agency (Roads & Transportation)",
                "county": "Ventura",
                "county_code": "56",
                "application_date": r["application_date"],
                "application_year": r["application_year"],
                "work_order": r["work_order"],
                "project_no": r["project_no"],
                "mgmt_unit": r["mgmt_unit"],
                "activity_code": r["activity"],
                "material_code": r["code_id"],
                "product_name": r["product_name"],
                "material_class": r["material_class"],
                "quantity_used": r["quantity_used"],
                "quantity_unit": r["quantity_unit"],
                "acres_treated_workorder": acres_vals[0] if len(acres_vals) == 1 else ";".join(acres_vals),
                "location_remarks": remarks_all,
                "record_type": "confirmed_workorder_pesticide_log",
                "pur_overlap_status": pur_overlap,
                "confidence": "high",
                "source_file": pdf_path.name,
            }
        )

    out.sort(key=lambda x: (x["application_date"], x["work_order"], x["project_no"], x["product_name"]))
    return out


def parse_roundup_summary(pdf_path: Path) -> list[dict]:
    txt = pdf_text(pdf_path)
    rows = []
    for m in re.finditer(
        r"(20\d{2})\s*=\s*([0-9.,]+)\s*gallons?\s*/\s*([0-9.,]+)\s*acres?", txt, re.I
    ):
        yr = m.group(1)
        rows.append(
            {
                "agency": "Ventura County Public Works Agency (Roads & Transportation)",
                "county": "Ventura",
                "year": yr,
                "product_name": "Roundup (reported annual total)",
                "quantity_used": m.group(2).replace(",", ""),
                "quantity_unit": "GALLON",
                "acres_treated": m.group(3).replace(",", ""),
                "record_type": "annual_summary",
                "confidence": "high",
                "source_file": pdf_path.name,
            }
        )
    return rows


def parse_road_worksheets(pdf_path: Path) -> list[dict]:
    txt = pdf_text(pdf_path)
    pages = txt.split("\x0c")
    rows = []
    for pg_idx, pg in enumerate(pages[1:], start=2):
        lines = [l for l in pg.splitlines() if l.strip()]
        if not lines:
            continue
        area_name = lines[0].strip()
        overhead = ""
        for l in lines[1:4]:
            m_ov = re.match(r"^\s*(\d{5})\b", l)
            if m_ov:
                overhead = m_ov.group(1)
                break
        in_table = False
        for l in lines:
            if "Road Name" in l and "Acres" in l:
                in_table = True
                continue
            if not in_table:
                continue
            s = l.strip()
            if not s or s.upper().startswith(("TOTAL", "PAGE ")):
                continue
            # Split road name and trailing numeric/date columns if present
            parts = re.split(r"\s{3,}", s)
            road = parts[0].strip()
            if not road or len(road) < 3:
                continue
            rows.append(
                {
                    "agency": "Ventura County Public Works Agency (Roads & Transportation)",
                    "county": "Ventura",
                    "area_name": area_name,
                    "overhead_code": overhead,
                    "road_segment": road,
                    "trailing_fields": " | ".join(parts[1:]) if len(parts) > 1 else "",
                    "source_page": pg_idx,
                    "record_type": "road_spray_worksheet_segment",
                    "confidence": "medium",
                    "source_file": pdf_path.name,
                }
            )
    return rows


def classify_file(fn: str) -> tuple[str, str]:
    low = fn.lower()
    if "monthly pesticide use reports" in low:
        return "monthly_pur_scan", "summary_only_or_pur_duplicate"
    if "activity p414" in low:
        return "activity_p414_workorder_log", "loadable_applications_after_geocoding_2026_only"
    if "weed spraying log" in low:
        return "road_spray_worksheets", "reference_or_monitoring_only"
    if "roundup usage report" in low:
        return "annual_roundup_summary", "summary_only_or_pur_duplicate"
    if "opid & restricted materials" in low:
        return "ag_commissioner_permits_xlsx_already_in_ventura_dir", "reference_or_monitoring_only"
    return "vegetation_management_practice_doc", "reference_or_monitoring_only"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True)
    ap.add_argument("--output-dir", required=True)
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    p414_rows = parse_activity_p414(in_dir / "Activity P414 - Complete Log.cleaned.pdf")
    roundup_rows = parse_roundup_summary(in_dir / "Roundup Usage Report.pdf")
    road_rows = parse_road_worksheets(in_dir / "Weed Spraying Log - All Worksheets.cleaned.pdf")

    manifest = []
    for p in sorted(in_dir.iterdir()):
        if not p.is_file():
            continue
        doc_type, cls = classify_file(p.name)
        pages = pdf_pages(p) if p.suffix.lower() == ".pdf" else 0
        manifest.append(
            {
                "filename": p.name,
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
                "pages": pages,
                "doc_type": doc_type,
                "classification": cls,
            }
        )

    with (out_dir / "ventura-pw-activity-p414-pesticide-log-2020-2026.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(p414_rows[0].keys()))
        w.writeheader()
        w.writerows(p414_rows)

    with (out_dir / "ventura-pw-roundup-annual-summary-2020-2026.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(roundup_rows[0].keys()))
        w.writeheader()
        w.writerows(roundup_rows)

    with (out_dir / "ventura-pw-road-worksheets.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(road_rows[0].keys()))
        w.writeheader()
        w.writerows(road_rows)

    with (out_dir / "ventura-pw-file-manifest.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
        w.writeheader()
        w.writerows(manifest)

    p414_by_yr = dict(sorted(Counter(r["application_year"] for r in p414_rows).items()))
    summary = {
        "agency": "Ventura County Public Works Agency (Roads & Transportation)",
        "request_id": "#26-5484",
        "county": "Ventura",
        "loaded": False,
        "total_files": len(manifest),
        "activity_p414_pesticide_rows": len(p414_rows),
        "activity_p414_rows_by_year": p414_by_yr,
        "activity_p414_2026_post_pur_rows": p414_by_yr.get("2026", 0),
        "roundup_annual_summary_rows": len(roundup_rows),
        "road_worksheet_segment_rows": len(road_rows),
        "monthly_pur_scanned_pdfs_pages": sum(m["pages"] for m in manifest if m["doc_type"] == "monthly_pur_scan"),
        "classification_overall": "summary_only_or_pur_duplicate (2020-2025 P414 & monthly PURs + Roundup summary) + loadable_applications_after_geocoding (2026 P414 confirmed dated pesticide rows lack PLSS/lat-lon coordinates)",
        "privacy_redactions": [
            "All 1,413 labor rows (employee names and employee IDs) completely excluded from Activity P414 extraction",
            "Equipment IDs and internal labor/unit cost columns excluded",
        ],
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
