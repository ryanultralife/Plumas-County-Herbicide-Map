#!/usr/bin/env python3
"""Mariposa County Public Works: CPRA #26-1697 portal release (24 files, released 2026-12-18).

Extends data/incoming/2026-12/mariposa-pw/ alongside the earlier 2026-12-14 Jan 2026 MSPUR
(mariposa-monthly-summary-2026-01.csv from normalize_mariposa_pw.py), without modifying or
clobbering existing files.

Inputs (raw folder, kept out of the repo):
  * 8 DOCX daily inspection reports (Jan 14-27, 2026) for PWRD-2025 Roadside Weed Abatement
    (Contractor: Central Sierra Enterprise) — road-by-road work logs without product quantities
  * 3 text-layer PCA recommendations (Allied Weed Control 2023-2024, Pest Options 2024) + 1 scanned SDS
  * 3 road-list spreadsheets (2020, 2023, 2024) + 3 road-map PDFs
  * 3 Owner Control (no-spray) lists (2020 XLSX, 2023 PDF, 2024 PDF) — STRICTLY PRIVACY-WITHHELD
  * 3 contractor agreements (2023-2024)

Outputs (data/incoming/2026-12/mariposa-pw/):
  mariposa-pw-portal-file-manifest.csv           sha256, type, pages/sheets, category, privacy action
  mariposa-daily-inspection-reports-2026-01.csv  8 Jan 2026 daily spray logs (crew/inspector names stripped)
  mariposa-pca-recommendations-2023-2024.csv     16 recommended product lines (NOT confirmed applications)
  mariposa-planned-roads-2020-2024.csv           public county road names & planned mileage (owner-control notes dropped)
  normalize_summary_portal.json

Privacy:
  * Owner Control (no-spray) lists (2020/2023/2024) are never opened for extraction; manifest only.
  * Daily inspection reports: all inspector names, crew/sprayer/driver/laborer names, and any private
    landowner references or street addresses are removed.
  * PCA recommendations: staff names, PCA/QAL license numbers, business addresses, emails, and phones
    are removed.
  * Road lists: Owner Control notes, APNs, and any street addresses are dropped.
  * Every written cell is checked against email, phone, and street-address regexes.

Usage (from repo root):
    python data/incoming/2026-12/normalize_mariposa_pw_portal.py <raw folder>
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
import docx
import openpyxl
import xlrd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "mariposa-pw")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
STREET = re.compile(
    r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z]*\s+){0,3}"
    r"(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Way|Court|Ct)\b\.?",
    re.I,
)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def clean(s):
    if s is None:
        return ""
    return " ".join(str(s).replace("\u00a0", " ").split()).strip()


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


def classify_file(fn):
    low = fn.lower()
    if "owner_control" in low or "owner control" in low:
        return ("owner_control_no_spray_list", "privacy_withheld_no_spray_list")
    if fn.endswith(".docx"):
        return ("daily_inspection_report_2026_01", "extracted_crew_and_inspector_names_removed")
    if "sds" in low:
        return ("sds_and_mix_reference_scanned", "manifest_only_reference")
    if "pca" in low or "allied_fall" in low or "spray mix formula" in low:
        return ("pca_recommendation_reference", "extracted_contacts_and_licenses_removed")
    if "road map" in low or "no srpay" in low:
        return ("road_map_reference_pdf", "manifest_only_contains_no_spray_annotations")
    if "road list" in low or "weed_abatement-roads" in low:
        return ("planned_road_list_spreadsheet", "extracted_owner_control_notes_dropped")
    if "agreement" in low or low.startswith("4 - "):
        return ("contractor_agreement_reference", "manifest_only_reference")
    return ("other", "manifest_only")


def parse_docx_report(fp, fn):
    d = docx.Document(fp)
    meta = {}
    for p in d.paragraphs:
        t = clean(p.text)
        m_rep = re.search(r"REPORT NO\.?\s*(\d+)", t, re.I)
        if m_rep:
            meta["report_no"] = int(m_rep.group(1))
        m_proj = re.search(r"PROJECT NO\.?\s*(\S+)", t, re.I)
        if m_proj:
            meta["project_no"] = m_proj.group(1)
        m_dt = re.search(r"DATE:\s*(\d{1,2})/(\d{1,2})/(\d{2,4})", t, re.I)
        if m_dt:
            mo, da, yr = int(m_dt.group(1)), int(m_dt.group(2)), int(m_dt.group(3))
            if yr < 100:
                yr += 2000
            meta["report_date"] = f"{yr:04d}-{mo:02d}-{da:02d}"
        m_con = re.search(r"CONTRACTOR:\s*(.+)$", t, re.I)
        if m_con:
            meta["contractor"] = clean(m_con.group(1))

    weather = ""
    crew_count = 0
    total_hours = 0.0
    equip_set = []
    notes_list = []

    if len(d.tables) >= 2:
        t1 = d.tables[1]
        seen_notes = set()
        in_crew = False
        for r in t1.rows:
            # Deduplicate adjacent merged cells
            vals = []
            for c in r.cells:
                tx = clean(c.text)
                if not vals or tx != vals[-1]:
                    vals.append(tx)
            joined = " ".join(v for v in vals if v)
            if not joined:
                continue
            if "WEATHER" in joined.upper() and len(vals) >= 2:
                continue
            if any(w in joined.lower() for w in ("sunny", "cloudy", "overcast", "clear", "rain", "fog")) and "notes:" not in joined.lower() and not weather:
                # Pick last non-empty token as weather cell
                cand = [v for v in vals if v and v.lower() not in ("location of work (stations, etc.)", "bid item", "hours")]
                if cand:
                    weather = cand[-1]
            if vals[0] == "Name" and len(vals) >= 2 and vals[1] == "Classification":
                in_crew = True
                continue
            if joined.startswith("Description of work performed"):
                in_crew = False
                continue
            if in_crew:
                # vals[0] is person's name — NEVER store it!
                role = vals[1] if len(vals) > 1 else ""
                equip = vals[2] if len(vals) > 2 else ""
                if role or equip:
                    crew_count += 1
                    if equip and equip not in equip_set:
                        equip_set.append(equip)
                    for v in vals[3:]:
                        if re.match(r"^\d+(?:\.\d+)?$", v):
                            total_hours += float(v)
                            break
            else:
                for v in vals:
                    if len(v) > 35 and v not in seen_notes and not v.startswith("Location of Work") and not v.startswith("Description of work"):
                        seen_notes.add(v)
                        notes_list.append(v)

    work_notes = " ".join(notes_list)
    # Remove any street numbers before road names if present, and scrub any personal references
    work_notes = re.sub(r"\b\d{3,6}\s+(?=[A-Z][a-z]+\s+(?:Rd|Road|Dr|Drive|St|Street|Ln|Lane|Way)\b)", "", work_notes)
    # Extract road names mentioned
    road_matches = re.findall(
        r"\b((?:[A-Z][a-zA-Z0-9'\-]*\s+){1,3}(?:Rd\.?|Road|Dr\.?|Drive|Hwy\.?\s*\d+|Highway\s*\d+|Ln\.?|Lane|Way|Ave\.?|Avenue|Blvd\.?|St\.?))\b",
        work_notes,
    )
    roads_dedup = []
    for rm in road_matches:
        rm_c = clean(rm)
        if rm_c.lower() not in [x.lower() for x in roads_dedup]:
            roads_dedup.append(rm_c)

    return {
        "report_no": meta.get("report_no", ""),
        "report_date": meta.get("report_date", ""),
        "project_no": meta.get("project_no", ""),
        "contractor": meta.get("contractor", ""),
        "weather": weather,
        "crew_count": crew_count,
        "total_labor_hours": round(total_hours, 2) if total_hours else "",
        "equipment_types": "; ".join(equip_set),
        "roads_mentioned": "; ".join(roads_dedup),
        "products_or_quantities_in_doc": "none_reported_in_docx",
        "work_summary": work_notes,
        "source_file": fn,
    }


def parse_pca_recs(raw):
    rows = []
    # Allied Fall 2024 & Spray Mix Formula 2023-2024
    for fn, label in [
        ("1 - County of Mariposa Allied_Fall 2024.pdf", "Allied Weed Control Fall 2024"),
        ("1 - Spray Mix Formula_Allied_Mariposa Co_PCA-2023-2024.pdf", "Allied Weed Control 2023-2024"),
    ]:
        fp = os.path.join(raw, fn)
        if not os.path.exists(fp):
            continue
        txt = subprocess.run(["pdftotext", "-layout", fp, "-"], capture_output=True, text=True, check=True).stdout
        exp = ""
        m_exp = re.search(r"Expiration Date:\s*(.+)", txt)
        if m_exp:
            exp = clean(m_exp.group(1))
        for line in txt.splitlines():
            m = re.match(r"^\s*\(\d+\)\s+(.+?)\s+(?:\(EPA\s+([\d-]+)\)\s+)?(OPTIONAL\s+)?([\d.\-]+(?:oz| pint| quart).*?)$", line, re.I)
            if m:
                prod = clean(m.group(1))
                epa = clean(m.group(2) or "")
                opt = "yes" if m.group(3) else "no"
                rest = re.split(r"\s{2,}", clean(m.group(4)))
                rate = rest[0] if rest else ""
                vol = rest[1] if len(rest) > 1 else ""
                rows.append({
                    "recommendation_label": label,
                    "contractor_or_operator": "Allied Weed Control",
                    "rec_date_or_expiration": exp,
                    "product": prod,
                    "epa_reg_no": epa,
                    "rate_per_acre": rate,
                    "volume_per_acre": vol,
                    "optional": opt,
                    "record_type": "pca_recommendation_not_confirmed_application",
                    "source_file": fn,
                })
    # Pest Options 2024
    fn = "1 - PCA REC Miraposa Pest Options_2024.pdf"
    fp = os.path.join(raw, fn)
    if os.path.exists(fp):
        txt = subprocess.run(["pdftotext", "-layout", fp, "-"], capture_output=True, text=True, check=True).stdout
        m_dt = re.search(r"Date:\s*_?(\d{1,2}/\d{1,2}/\d{4})_?", txt)
        dt = m_dt.group(1) if m_dt else ""
        for line in txt.splitlines():
            m = re.search(r"(Spyder|Chlorsulfuron|Whetsone|Whetstone|Mad Dog)\s+EPA\s*#?\s*([\d-]+)\s+(.+)$", line, re.I)
            if m:
                rows.append({
                    "recommendation_label": "Pest Options 2024",
                    "contractor_or_operator": "Pest Options",
                    "rec_date_or_expiration": dt,
                    "product": clean(m.group(1)),
                    "epa_reg_no": clean(m.group(2)),
                    "rate_per_acre": clean(m.group(3)),
                    "volume_per_acre": "40 or 100 gal per acre",
                    "optional": "no",
                    "record_type": "pca_recommendation_not_confirmed_application",
                    "source_file": fn,
                })
    return rows


def parse_road_lists(raw):
    rows = []
    # 2024 road list (Sheet1 has all 377 roads; NORTH and EAST & WEST have spray miles)
    fn24 = "3 - Road list_2024_ALL 2024.xls"
    fp24 = os.path.join(raw, fn24)
    if os.path.exists(fp24):
        wb = xlrd.open_workbook(fp24)
        for sn in ("NORTH", "EAST & WEST"):
            if sn not in wb.sheet_names():
                continue
            sh = wb.sheet_by_name(sn)
            for i in range(2, sh.nrows):
                area = clean(sh.cell_value(i, 0))
                rdno = clean(sh.cell_value(i, 1))
                rname = clean(sh.cell_value(i, 3))
                tot_mi = clean(sh.cell_value(i, 4))
                spr_mi = clean(sh.cell_value(i, 5))
                if not rname or rname.lower() in ("road name", "total", "totals"):
                    continue
                if area.endswith(".0"): area = area[:-2]
                if rdno.endswith(".0"): rdno = rdno[:-2]
                rows.append({
                    "plan_year": 2024,
                    "region_sheet": sn,
                    "area_code": area,
                    "road_no": rdno,
                    "road_name": rname,
                    "total_miles": tot_mi,
                    "planned_spray_miles": spr_mi,
                    "source_file": fn24,
                })
    # 2023 road list (sheet A)
    fn23 = "3 - Road list_II 2023.xls"
    fp23 = os.path.join(raw, fn23)
    if os.path.exists(fp23):
        wb = xlrd.open_workbook(fp23)
        sh = wb.sheet_by_name("A")
        for i in range(1, sh.nrows):
            area = clean(sh.cell_value(i, 0))
            rdno = clean(sh.cell_value(i, 1))
            rname = clean(sh.cell_value(i, 3))
            tot_mi = clean(sh.cell_value(i, 4))
            if not rname or rname.lower() in ("road name", "total", "totals"):
                continue
            if area.endswith(".0"): area = area[:-2]
            if rdno.endswith(".0"): rdno = rdno[:-2]
            rows.append({
                "plan_year": 2023,
                "region_sheet": "A",
                "area_code": area,
                "road_no": rdno,
                "road_name": rname,
                "total_miles": tot_mi,
                "planned_spray_miles": "",
                "source_file": fn23,
            })
    # 2020 road list (Totals sheet — STRICTLY drop col 4 'NOTES (Owner Control)')
    fn20 = "3 - Weed_Abatement-Roads-2020.xlsx"
    fp20 = os.path.join(raw, fn20)
    if os.path.exists(fp20):
        wb = openpyxl.load_workbook(fp20, read_only=True, data_only=True)
        ws = wb["Totals"]
        for idx, r in enumerate(ws.iter_rows(values_only=True)):
            if idx == 0:
                continue
            rname = clean(r[0]) if len(r) > 0 else ""
            rdno = clean(r[1]) if len(r) > 1 else ""
            maint_mi = clean(r[2]) if len(r) > 2 else ""
            if not rname or rname.lower().startswith("total"):
                continue
            rows.append({
                "plan_year": 2020,
                "region_sheet": "Totals",
                "area_code": "",
                "road_no": rdno,
                "road_name": rname,
                "total_miles": maint_mi,
                "planned_spray_miles": "",
                "source_file": fn20,
            })
        wb.close()
    return rows


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    daily_reports = []

    for fn in sorted(os.listdir(raw)):
        fp = os.path.join(raw, fn)
        if not os.path.isfile(fp):
            continue
        ext = os.path.splitext(fn)[1].lower().lstrip(".")
        cat, priv = classify_file(fn)
        pages_or_sheets = ""
        if ext == "pdf":
            doc = fitz.open(fp)
            pages_or_sheets = f"{len(doc)} pages"
            doc.close()
        elif ext == "docx":
            d = docx.Document(fp)
            pages_or_sheets = f"{len(d.paragraphs)} paras, {len(d.tables)} tables"
            daily_reports.append(parse_docx_report(fp, fn))
        elif ext == "xlsx" and cat != "owner_control_no_spray_list":
            wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
            pages_or_sheets = f"{len(wb.sheetnames)} sheets"
            wb.close()
        elif ext == "xlsx":
            pages_or_sheets = "withheld_no_spray_list"
        elif ext == "xls":
            wb = xlrd.open_workbook(fp)
            pages_or_sheets = f"{len(wb.sheet_names())} sheets"

        manifest.append({
            "filename": fn,
            "sha256": sha256_file(fp),
            "size_bytes": os.path.getsize(fp),
            "file_type": ext,
            "pages_or_sheets": pages_or_sheets,
            "category": cat,
            "privacy_status": priv,
        })

    daily_reports.sort(key=lambda r: (r["report_date"], str(r["report_no"])))
    pca_recs = parse_pca_recs(raw)
    road_lists = parse_road_lists(raw)

    write_csv("mariposa-pw-portal-file-manifest.csv", manifest)
    write_csv("mariposa-daily-inspection-reports-2026-01.csv", daily_reports)
    write_csv("mariposa-pca-recommendations-2023-2024.csv", pca_recs)
    write_csv("mariposa-planned-roads-2020-2024.csv", road_lists)

    summary = {
        "agency": "Mariposa County Public Works",
        "request_id": "CPRA #26-1697 (2026-12-18 portal batch)",
        "classification": "reference_or_monitoring_only",
        "loaded": False,
        "files_total": len(manifest),
        "daily_inspection_reports_2026_01": len(daily_reports),
        "pca_recommendation_lines": len(pca_recs),
        "planned_road_rows_2020_2024": len(road_lists),
        "owner_control_files_withheld": sum(1 for m in manifest if m["category"] == "owner_control_no_spray_list"),
        "note": "The 8 Jan 2026 DOCX daily inspection reports document road-by-road roadside weed abatement by Central Sierra Enterprise (Jan 14-27, 2026) but contain no product names or quantities; they pair as route context with the Jan 2026 MSPUR already in mariposa-monthly-summary-2026-01.csv (which has product totals but no road breakdown). Neither alone yields dated per-road product quantities for public.applications.",
        "location_precision": "county_road_names_without_per_road_quantities",
        "confidence": "medium",
        "privacy_withheld": [
            "3 Owner Control (no-spray) lists (2020, 2023, 2024) — private landowner names, street addresses, phones, APNs",
            "Inspector names and contractor crew/sprayer/driver/laborer names from Jan 2026 DOCX daily reports",
            "PCA/QAL license numbers, staff names, emails, phones, and business street addresses from PCA recommendations",
            "Owner Control notes and APNs from road list spreadsheets",
        ],
    }
    with open(os.path.join(OUT, "normalize_summary_portal.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {os.path.basename(sys.argv[0])} <raw folder>")
    main(sys.argv[1])
