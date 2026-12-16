#!/usr/bin/env python3
"""Oakdale Irrigation District PRA release (letter dated 2026-12-14): manifest, page
inventory and the 2023 DPR monthly summary (MSPUR) tables. Not loaded.

Usage: python3 normalize_oid.py RELEASE_DIR

RELEASE_DIR holds the seven released PDFs. They are not in git (19-41 MB scans each).
Needs poppler (pdfinfo, pdftotext). Only pages with a text layer are parsed; scanned
pages are inventoried, not transcribed.
"""
import csv, hashlib, json, os, re, subprocess, sys
from collections import Counter, defaultdict

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oid")
YEARS = ["2020", "2021", "2022", "2023", "2024", "2025"]
LETTER = "12-14-2026_PRA Responsive Documents Letter.pdf"

# Appendix layout of each annual report (page numbers in the PDF, 1-based), read from the
# appendix divider pages. A divider page is the first page of each range.
APPENDICES = {
    "2020": [("A", "aquatic pesticide application logs (handwritten forms, maps)", 1, 217),
             ("B", "DPR monthly summary pesticide use reports (MSPUR)", 218, 244),
             ("C", "field reports of sampling events", 245, 285),
             ("D", "analytical reports and results", 286, 347),
             ("E", "APAP training log", 348, 349),
             ("F", "APAP (plan for the following year)", 350, 373)],
    "2021": [("A", "aquatic pesticide application logs (handwritten forms, maps)", 1, 218),
             ("B", "DPR monthly summary pesticide use reports (MSPUR)", 219, 244),
             ("C", "field reports of sampling events", 245, 265),
             ("D", "analytical reports and results", 266, 323),
             ("E", "APAP training log", 324, 325),
             ("F", "APAP (plan for the following year)", 326, 349)],
    "2022": [("A", "aquatic pesticide application logs (handwritten forms, maps)", 1, 166),
             ("B", "DPR monthly summary pesticide use reports (MSPUR)", 167, 193),
             ("C", "field reports of sampling events", 194, 204),
             ("D", "analytical reports and results", 205, 211),
             ("E", "APAP training log", 212, 213),
             ("F", "APAP (plan for the following year)", 214, 237)],
    "2023": [("A", "aquatic pesticide application logs (handwritten forms, maps)", 1, 277),
             ("B", "DPR monthly summary pesticide use reports (MSPUR)", 278, 304),
             ("C", "field reports of sampling events", 305, 334),
             ("D", "analytical reports and results", 335, 360),
             ("E", "APAP training log", 361, 362),
             ("F", "APAP (plan for the following year)", 363, 386)],
    "2024": [("A", "aquatic pesticide application logs (handwritten forms, maps)", 1, 284),
             ("B", "DPR monthly summary pesticide use reports (MSPUR)", 285, 285),
             ("C", "field reports of sampling events", 286, 286),
             ("D", "analytical reports and results", 287, 287),
             ("E", "APAP training log", 288, 289),
             ("F", "APAP (plan for the following year)", 290, 313)],
    "2025": [("A", "aquatic pesticide application logs (handwritten forms, maps)", 1, 193),
             ("B", "DPR monthly summary pesticide use reports (MSPUR)", 194, 194),
             ("C", "field reports of sampling events", 195, 195),
             ("D", "analytical reports and results", 196, 196),
             ("E", "APAP training log", 197, 198),
             ("F", "APAP (plan for the following year)", 199, 222)],
}

ROW = re.compile(r'^(\d+)\s{2,}(\d+-\d+(?:-[A-Z]+)?)\s{2,}(.+?)\s+(\d+)\s+([\d,]*\.?\d+)\s+([A-Z]+)\s+(\d+)\s+(.+?)'
                 r'(?:\s{2,}([\d,]*\.?\d+)\s+([A-Z]+))?\s*$')
HDR = re.compile(r'\n(\S+)\s+(\d{7})\s+(\d+) ([A-Za-z]+(?: [A-Za-z]+)*)\s+(\d{1,2})/(\d{4})\s+(\d+)\s*\n')


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True, errors="ignore").stdout


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def text_pages(path):
    return sh("pdftotext", "-layout", path, "-").split("\f")


def parse_mspur(pages, first, last, src):
    rows, problems = [], []
    for pn in range(first, last + 1):
        t = pages[pn - 1]
        if "MSPUR" not in t:
            continue
        m = HDR.search(t)
        if not m:
            problems.append(f"{src} p{pn}: header not parsed")
            continue
        st = re.search(r'Report Status:\s+(\S+ \S+ [AP]M)', t)
        doc = re.search(r'Document #\s*\n\s*(\S+)', t)
        L = t.split("\n")
        seen = []
        for i, line in enumerate(L):
            s = line.strip()
            if not re.match(r'^\d+\s{2,}\d+-', s):
                continue
            r = ROW.match(s)
            if not r:
                problems.append(f"{src} p{pn}: row not parsed: {s}")
                continue
            g = list(r.groups())
            nxt = L[i + 1] if i + 1 < len(L) else ""
            if nxt.startswith(" " * 20) and nxt.strip() and nxt.strip().isupper() and "MSPUR" not in nxt:
                g[2] = g[2] + " " + nxt.strip()
            seen.append(int(g[0]))
            rows.append({
                "source_file": src, "page": pn,
                "county_code": m.group(3), "county": m.group(4), "permit_no": m.group(2),
                "report_month": f"{m.group(6)}-{int(m.group(5)):02d}",
                "document_no": doc.group(1) if doc else "",
                "report_status_time": st.group(1) if st else "",
                "total_applications_reported": int(m.group(7)),
                "line": int(g[0]), "epa_reg_no": g[1], "product_name": g[2],
                "n_applications": int(g[3]), "amount": g[4].replace(",", ""), "amount_unit": g[5],
                "commodity_code": g[6], "commodity": g[7].strip(),
                "area_treated": (g[8] or "").replace(",", ""), "area_unit": g[9] or "",
                "active_ingredient": "", "duplicate_of_page": "", "load_status": "not loaded",
            })
        if seen != list(range(1, len(seen) + 1)):
            problems.append(f"{src} p{pn}: line numbers not sequential {seen}")
    # per-report check: sum of applications equals the report's Total Applications
    by_page = defaultdict(list)
    for r in rows:
        by_page[r["page"]].append(r)
    for pn, rs in by_page.items():
        if sum(r["n_applications"] for r in rs) != rs[0]["total_applications_reported"]:
            problems.append(f"{src} p{pn}: applications do not sum to Total Applications")
    # the same document printed twice: keep the later page, point the earlier one at it
    first_page = {}
    for pn in sorted(by_page, reverse=True):
        d = by_page[pn][0]["document_no"]
        if d in first_page:
            for r in by_page[pn]:
                r["duplicate_of_page"] = first_page[d]
        else:
            first_page[d] = pn
    return rows, problems


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rel = sys.argv[1]
    os.makedirs(HERE, exist_ok=True)
    manifest, inventory, rows, problems = [], [], [], []
    for name in [LETTER] + [f"{y} APAP Annual Reporting.pdf" for y in YEARS]:
        p = os.path.join(rel, name)
        info = sh("pdfinfo", p)
        npages = int(re.search(r'Pages:\s+(\d+)', info).group(1))
        pages = text_pages(p)
        tl = [i + 1 for i, pg in enumerate(pages[:npages]) if len(pg.strip()) > 50]
        manifest.append({"file": name, "bytes": os.path.getsize(p), "pages": npages,
                         "pages_with_text_layer": len(tl), "sha256": sha256(p),
                         "role": "responsive-documents letter" if name == LETTER else
                                 f"APAP annual report {name[:4]} (scanned)"})
        y = name[:4]
        if y in APPENDICES:
            for app, what, a, b in APPENDICES[y]:
                n_text = sum(1 for q in tl if a <= q <= b)
                if b == a:
                    status = "divider page only; no pages in this release"
                elif app == "B" and n_text:
                    status = "extracted from text layer (oid-mspur-2023.csv)"
                elif n_text == b - a + 1 or (app == "F" and n_text):
                    status = "text layer; plan text, no application rows"
                elif app == "A":
                    status = "scanned handwritten forms; transcription pending"
                elif app == "B":
                    status = "scanned printouts; transcription pending (OCR not reliable)"
                else:
                    status = "scanned; not transcribed (no application rows expected)"
                inventory.append({"source_file": name, "appendix": app, "content": what,
                                  "first_page": a, "last_page": b, "pages": b - a + 1,
                                  "pages_with_text_layer": n_text, "status": status})
                if app == "B" and n_text:
                    r, pr = parse_mspur(pages, a, b, name)
                    rows += r
                    problems += pr
    def w(fn, recs):
        with open(os.path.join(HERE, fn), "w", newline="") as f:
            cw = csv.DictWriter(f, fieldnames=list(recs[0].keys()), lineterminator="\n")
            cw.writeheader()
            cw.writerows(recs)
    w("oid-file-manifest.csv", manifest)
    w("oid-page-inventory.csv", inventory)
    w("oid-mspur-2023.csv", rows)
    kept = [r for r in rows if not r["duplicate_of_page"]]
    summary = {
        "release": "Oakdale Irrigation District PRA response, letter dated 2026-12-14, received 2026-12-16",
        "load_status": "not loaded",
        "files": len(manifest), "bytes_total": sum(m["bytes"] for m in manifest),
        "pages_total": sum(m["pages"] for m in manifest),
        "mspur_rows": len(rows), "mspur_rows_excluding_duplicate_page": len(kept),
        "mspur_reports": len({r["page"] for r in rows}),
        "mspur_reports_by_county": dict(Counter(r["county"] for r in rows if r["line"] == 1 and not r["duplicate_of_page"])),
        "mspur_months": sorted({r["report_month"] for r in rows}),
        "mspur_products": dict(sorted(Counter(f'{r["epa_reg_no"]} {r["product_name"]}' for r in kept).items())),
        "water_area_rows": [{k: r[k] for k in ("report_month", "county", "product_name", "n_applications", "amount", "amount_unit", "commodity", "area_treated", "area_unit", "page")}
                            for r in kept if r["commodity_code"] != "40"],
        "checks": problems or ["all reports parsed; line numbers sequential; applications sum to each report's Total Applications"],
    }
    with open(os.path.join(HERE, "normalize_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")
    print(json.dumps({k: summary[k] for k in ("files", "pages_total", "mspur_rows", "mspur_rows_excluding_duplicate_page", "checks")}, indent=2))


if __name__ == "__main__":
    main()
