#!/usr/bin/env python3
"""South Tahoe Public Utility District (STPUD): 2018-to-present drinking water monitoring
(36 PDFs, 1,666 pages, released 2026-12-18).

Inputs (raw folder, kept out of the repo):
  * 36 text-layer Title 22 drinking-water well SOC analytical lab reports (2019-2025,
    PWSID CA0910002), plus a companion .zip containing the exact same 36 PDFs.
  * Two lab report formats appear:
      - 2019-2021 Eurofins Eaton Analytical ("Laboratory Data")
      - 2024-2025 Eurofins TestAmerica ("Client Sample Results")

Outputs (data/incoming/2026-12/stpud-water/):
  stpud-water-file-manifest.csv          sha256, pages, duplicate flag, lab format, SOC row count
  stpud-water-soc-results-2019-2025.csv  SOC / herbicide / pesticide analytical results
  normalize_summary.json

Privacy:
  * Staff names (Attn lines), lab/client street addresses, phone numbers, and fax numbers are
    never read into outputs. Every written cell is checked against email/phone/street regexes.
  * Classification: reference_or_monitoring_only (0 herbicide applications; drinking water monitoring only).

Usage (from repo root):
    python data/incoming/2026-12/normalize_stpud_water.py <raw folder>
"""
import os
import sys
import re
import csv
import json
import hashlib
import warnings
import collections

warnings.filterwarnings("ignore", category=FutureWarning)
import pymupdf as fitz

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stpud-water")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
STREET = re.compile(
    r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z]*\s+){0,3}"
    r"(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Way|Court|Ct)\b\.?",
    re.I,
)

SOC_METHOD_RE = re.compile(
    r"(?:EPA(?:-DW)?\s*(?:504\.1|505|515\.4|525\.2|525\.3|531\.2|547|548\.1|549\.2|1613B)|Modified\s+EPA\s+1613B)",
    re.I,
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


def words_to_word_lines(page, y_tol=3.5):
    words = page.get_text("words")
    words.sort(key=lambda w: (w[1], w[0]))
    lines = []
    for w in words:
        if not lines or abs(w[1] - lines[-1][0][1]) > y_tol:
            lines.append([w])
        else:
            lines[-1].append(w)
    for ln in lines:
        ln.sort(key=lambda w: w[0])
    return lines


def parse_eurofins_2024_2025(doc, fn):
    """Parse 'Client Sample Results' pages (2024-2025 Eurofins TestAmerica format)."""
    rows = []
    for page in doc:
        if "Client Sample Results" not in page.get_text("text"):
            continue
        wlines = words_to_word_lines(page)
        well = ""
        sample_date = ""
        job_id = ""
        cur_method = ""
        in_surrogate = False

        for wln in wlines:
            ln = " ".join(w[4] for w in wln)
            m_job = re.search(r"Job ID:\s*([\d-]+)", ln)
            if m_job:
                job_id = m_job.group(1).strip("-")
            m_cs = re.search(r"Client\s+Sample\s+ID:\s*(.+?)(?:\s+Lab\s+Sample\s+ID:|$)", ln)
            if m_cs:
                well = clean(m_cs.group(1))
            m_dc = re.search(r"Date\s+Collected:\s*(\d{2})\s*/\s*(\d{2})\s*/\s*(\d{2,4})", ln)
            if m_dc:
                yr = int(m_dc.group(3))
                if yr < 100: yr += 2000
                sample_date = f"{yr:04d}-{int(m_dc.group(1)):02d}-{int(m_dc.group(2)):02d}"
            if ln.startswith("Method:"):
                m_m = SOC_METHOD_RE.search(ln)
                cur_method = clean(m_m.group(0)).upper() if m_m else ""
                in_surrogate = False
                continue
            if ln.startswith("Surrogate") or ln.startswith("General Chemistry"):
                in_surrogate = True
                continue
            if not cur_method or in_surrogate:
                continue
            if ln.startswith("Analyte"):
                continue

            # Column bands on 612pt portrait page:
            # x < 200: analyte (sometimes prefixed with "<dil>ND" from PDF export quirk)
            # 200 <= x < 285: result (and optional qualifier)
            # 285 <= x < 355: RL
            # 355 <= x < 425: units
            an_toks = [w[4] for w in wln if w[0] < 200]
            res_toks = [w[4] for w in wln if 200 <= w[0] < 285]
            rl_toks = [w[4] for w in wln if 285 <= w[0] < 355]
            unit_toks = [w[4] for w in wln if 355 <= w[0] < 425]

            unit = clean("".join(unit_toks))
            if unit not in ("ug/L", "ng/L", "mg/L", "pg/L", "MFL"):
                continue
            rl = clean(" ".join(rl_toks))
            if not re.match(r"^\d+(?:\.\d+)?$", rl):
                continue

            analyte = clean(" ".join(an_toks))
            res = clean(" ".join(res_toks))

            # Handle Eurofins PDF text quirk: leading "<dil>ND" glued onto analyte
            m_nd = re.match(r"^\d+ND\s*(.*)$", analyte)
            if m_nd:
                analyte = clean(m_nd.group(1))
                if not res:
                    res = "ND"
            # Handle qualifier tokens like "^ 3+" or "J" glued
            if "ND" in res.upper():
                res = "ND"
            if not analyte or not res or "surr" in analyte.lower():
                continue
            # Exclude non-SOC chemistry that occasionally follows EPA 1613B on same page
            if any(k in analyte.lower() for k in ("fluoride", "bromide", "asbestos", "mbas", "cyanide", "gross alpha")):
                continue

            rows.append({
                "well_or_sample_id": well,
                "pwsid": "CA0910002",
                "sample_date": sample_date,
                "lab_job_id": job_id,
                "method": cur_method,
                "analyte": analyte,
                "result": res,
                "is_detect": "false" if res.upper() == "ND" else "true",
                "rl_or_mrl": rl,
                "units": unit,
                "source_file": fn,
            })
    return rows


def parse_eurofins_2019_2021(doc, fn):
    """Parse 'Laboratory Data' pages (2019-2021 Eurofins Eaton Analytical format)."""
    rows = []
    cur_well = ""
    cur_date = ""
    cur_report = ""

    for page in doc:
        if "Laboratory Data" not in page.get_text("text"):
            continue
        wlines = words_to_word_lines(page)
        for wln in wlines:
            ln = " ".join(w[4] for w in wln)
            m_rep = re.search(r"Report:\s*(\d{5,})", ln)
            if m_rep:
                cur_report = m_rep.group(1)
            m_w = re.match(r"^([A-Z0-9][A-Z0-9\s\-#/]+?)\s*\(\d{8,}\)", ln)
            if m_w and "Sampled on" in ln:
                cur_well = clean(m_w.group(1))
            m_sd = re.search(r"Sampled on\s*(\d{2})\s*/\s*(\d{2})\s*/\s*(\d{4})", ln)
            if m_sd:
                cur_date = f"{m_sd.group(3)}-{m_sd.group(1)}-{m_sd.group(2)}"

            # Data lines have Method at x=215..275, Analyte at x=275..420, Dil+Result at x=420..480, Units at x=480..540, MRL at x>=540
            meth_toks = [w[4] for w in wln if 215 <= w[0] < 275]
            meth_raw = clean(" ".join(meth_toks)).strip("()")
            m_m = SOC_METHOD_RE.search(meth_raw)
            if not m_m:
                continue
            meth = clean(m_m.group(0)).upper()
            analyte = clean(" ".join(w[4] for w in wln if 275 <= w[0] < 420))
            res_raw = clean(" ".join(w[4] for w in wln if 420 <= w[0] < 480))
            unit_raw = clean(" ".join(w[4] for w in wln if 480 <= w[0] < 540)).rstrip("(")
            mrl_raw = clean(" ".join(w[4] for w in wln if w[0] >= 540))

            if not analyte or "surr" in analyte.lower() or "%(" in analyte or not unit_raw:
                continue
            if "ND" in res_raw.upper() or "LE)" in res_raw:
                res_raw = "ND"
            if "(" in unit_raw:
                parts_u = unit_raw.split("(", 1)
                unit_raw = parts_u[0].strip()
                if not mrl_raw or mrl_raw == "(":
                    mrl_raw = parts_u[1].strip()
            # Strip leading dilution factor glued to ND (e.g. "1ND", "10ND")
            if re.match(r"^\d*ND$", res_raw):
                res = "ND"
            elif re.match(r"^\d+\s+ND$", res_raw):
                res = "ND"
            elif not res_raw:
                # Some wrapped lines have ND on the line; check if line has ND anywhere
                res = "ND" if "ND" in ln else ""
            else:
                # e.g. "1 0.05" -> take last token
                parts = res_raw.split()
                res = parts[-1] if parts else res_raw
            if not res:
                continue

            rows.append({
                "well_or_sample_id": cur_well,
                "pwsid": "CA0910002",
                "sample_date": cur_date,
                "lab_job_id": cur_report,
                "method": meth,
                "analyte": analyte,
                "result": res,
                "is_detect": "false" if res.upper() == "ND" else "true",
                "rl_or_mrl": mrl_raw,
                "units": unit_raw,
                "source_file": fn,
            })
    return rows


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    pdf_paths = []
    for root, dirs, files in os.walk(raw):
        for fn in sorted(files):
            if fn.lower().endswith(".pdf"):
                pdf_paths.append(os.path.join(root, fn))
    pdf_paths.sort()

    manifest = []
    all_rows = []
    seen_sha = {}

    for fp in pdf_paths:
        fn = os.path.basename(fp)
        digest = sha256_file(fp)
        is_dup = digest in seen_sha
        dup_of = seen_sha.get(digest, "")
        if not is_dup:
            seen_sha[digest] = fn

        doc = fitz.open(fp)
        n_pages = len(doc)
        if is_dup:
            rows = []
            fmt = "duplicate_pdf_skipped"
        else:
            sample_txt = " ".join(doc[i].get_text("text") for i in range(min(25, n_pages)))
            if "Client Sample Results" in sample_txt:
                fmt = "eurofins_testamerica_2024_2025"
                rows = parse_eurofins_2024_2025(doc, fn)
            elif "Laboratory Data" in sample_txt:
                fmt = "eurofins_eaton_2019_2021"
                rows = parse_eurofins_2019_2021(doc, fn)
            else:
                fmt = "other_water_lab_report"
                rows = parse_eurofins_2024_2025(doc, fn) or parse_eurofins_2019_2021(doc, fn)
        doc.close()
        all_rows.extend(rows)

        manifest.append({
            "filename": fn,
            "sha256": digest,
            "size_bytes": os.path.getsize(fp),
            "pages": n_pages,
            "is_duplicate_sha256": "true" if is_dup else "false",
            "duplicate_of": dup_of,
            "lab_format": fmt,
            "soc_analyte_rows": len(rows),
            "privacy_status": "extracted_staff_attn_and_addresses_removed",
        })

    all_rows.sort(key=lambda r: (r["sample_date"], r["well_or_sample_id"], r["method"], r["analyte"], r["source_file"]))
    write_csv("stpud-water-file-manifest.csv", manifest)
    write_csv("stpud-water-soc-results-2019-2025.csv", all_rows)

    detects = [r for r in all_rows if r["is_detect"] == "true"]
    summary = {
        "agency": "South Tahoe Public Utility District (STPUD)",
        "pwsid": "CA0910002",
        "classification": "reference_or_monitoring_only",
        "loaded": False,
        "pdfs_total": len(manifest),
        "unique_pdfs": sum(1 for m in manifest if m["is_duplicate_sha256"] == "false"),
        "duplicate_pdfs": [m["filename"] for m in manifest if m["is_duplicate_sha256"] == "true"],
        "total_pages": sum(m["pages"] for m in manifest),
        "unique_wells_or_samples": len(set(r["well_or_sample_id"] for r in all_rows if r["well_or_sample_id"])),
        "date_range": [
            min((r["sample_date"] for r in all_rows if r["sample_date"]), default=""),
            max((r["sample_date"] for r in all_rows if r["sample_date"]), default=""),
        ],
        "methods_parsed": dict(sorted(collections.Counter(r["method"] for r in all_rows).items())),
        "soc_analyte_rows_total": len(all_rows),
        "soc_detects_total": len(detects),
        "soc_detects_sample": detects[:15],
        "location_precision": "drinking_water_well_name",
        "confidence": "high",
        "privacy_withheld": [
            "Staff Attn names on laboratory cover pages and data sheets",
            "Client and laboratory street addresses, phone numbers, and fax numbers",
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
