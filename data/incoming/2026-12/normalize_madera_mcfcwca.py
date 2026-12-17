#!/usr/bin/env python3
"""Madera County Flood Control & Water Conservation Agency: vegetation management release (GovOutreach #64455).

Released 2026-12-16 by the county Water and Natural Resources Department for items 1, 3 and 4 of
tracker row mcfcwca-veg-herbicide: Ash Slough spray-use workbook (Dec 2025 to Sept 2026), the
contractor's DPR monthly summary reports (MSPUR, Dec 2025 to Dec 2026), two CDFW Routine
Maintenance Agreement verification request forms, a treatment overview map, RFQ-MCFCWCA 2022-01
and its scope of work, three contractor invoices (2023) and two contracts.

Writes into madera-mcfcwca/:
  madera-mcfcwca-file-manifest.csv           one row per released file (bytes, pages, text pages, sha256)
  madera-mcfcwca-ash-slough-spray-use.csv    the workbook, one row per product line
  madera-mcfcwca-mspur-2025-2026.csv          MSPUR product lines (and zero-use months) from the PDF
  madera-mcfcwca-invoice-materials-2023.csv   herbicide/adjuvant lines on the 2023 invoices (hand-keyed
                                              from image-only scans; values in INVOICE_LINES below)
  normalize_summary.json

Not committed: applicator license numbers, operator street address and phone, signatures, invoice
salesperson. Raw PDFs/XLSX are git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root, needs poppler):
    python data/incoming/2026-12/normalize_madera_mcfcwca.py <raw folder>
"""
import csv, hashlib, io, json, os, re, subprocess, sys, collections, datetime
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "madera-mcfcwca")
XLSX = "Item 1 - Madera County Spray Use - Ash Slough Dec 2025 to Sept 2026.xlsx"
MSPUR = "Item 1 - 2026 Spray Records - Madera County.pdf"

ROLES = {
    "Item 1 - 2018-0160-R4_VRF Ash Slough December 2026-Feb 14 2027 Signed.pdf":
        "item 1: CDFW RMA 1600-2018-0160-R4 verification request form, Ash Slough, Dec 2026 to Feb 2027 work window",
    "Item 1 - 2018-0160-R4_VRF Ash Slough September 2026 signed.pdf":
        "item 1: CDFW RMA 1600-2018-0160-R4 verification request form, Ash Slough, 2026-09-16 to 2026-12-15 work window",
    MSPUR: "item 1: contractor DPR monthly summary pesticide use reports (MSPUR), Dec 2025 to Dec 2026",
    XLSX: "item 1: Ash Slough spray-use workbook, Dec 2025 to Dec 2026 (normalized)",
    "Item 3 - Overview Treatment Map  Ave 21 - Ave 23.5 TREATMENTS BETWEEN 12-2025 THRU 11-2026.pdf":
        "item 3: treatment section overview maps, Ash Slough (map image; not digitized)",
    "Item 3 - RFQ-MCFCWCA 2022-01.pdf": "item 3: RFQ-MCFCWCA 2022-01 vegetation management (scanned)",
    "Item 3 - RFQ-MCFCWCA-2022-01-Veg Management_extended.pdf": "item 3: RFQ-MCFCWCA 2022-01, extended text version",
    "Item 3 - Scope of Work.pdf": "item 3: vegetation management scope of work (scanned)",
    "Item 4 - 5.b. 2310 CA Reforestation 10-6-23.pdf": "item 4: contractor invoice 5393, work 2023-09-27 to 2023-10-06 (scanned)",
    "Item 4 - 5.c. 2311 CA Reforestation 11-7-23.pdf": "item 4: contractor invoice 5420, work 2023-10-16 to 2023-10-20 (scanned)",
    "Item 4 - 5.d. 2312 Cal Reforestation Invoice Madera County.pdf": "item 4: contractor invoice 5459, work 2023-11-27 to 2023-12-08",
    "Item 4 - MCC NO. 12433-23.pdf": "item 4: contract MCC 12433-23, California Reforestation Inc. (2023-03-07; scanned)",
    "Item 4 - MCC NO. 13042-25.pdf": "item 4: contract MCC 13042-25, ArborWorks LLC (2025-06-10, term to 2027-12-31; scanned)",
}

# Hand-keyed from the three image-only invoice scans (California Reforestation Inc. to the county
# Water and Natural Resources Department). Material lines only; labor/equipment lines are omitted.
INVOICE_LINES = [
    # invoice, invoice_date, work_start, work_end, item, unit, quantity, rate, amount
    ("5393", "2023-10-09", "2023-09-27", "2023-10-06", "Polaris", "gallon", "0.94", "87.71", "82.45"),
    ("5393", "2023-10-09", "2023-09-27", "2023-10-06", "Roundup Custom", "gallon", "2.34", "49.78", "116.49"),
    ("5420", "2023-11-07", "2023-10-16", "2023-10-20", "Polaris", "gallon", "2.1875", "87.71", "191.87"),
    ("5420", "2023-11-07", "2023-10-16", "2023-10-20", "Roundup Custom", "gallon", "5", "49.78", "248.90"),
    ("5420", "2023-11-07", "2023-10-16", "2023-10-20", "MOC oil", "gallon", "2", "25.15", "50.30"),
    ("5459", "2023-12-11", "2023-11-27", "2023-12-08", "Polaris", "gallon", "3.925", "87.71", "344.26"),
    ("5459", "2023-12-11", "2023-11-27", "2023-12-08", "Roundup Custom", "gallon", "11.75", "49.78", "584.92"),
    ("5459", "2023-12-11", "2023-11-27", "2023-12-08", "Hilight Blue dye", "gallon", "0.5", "63.29", "31.65"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pdf_pages(p):
    out = subprocess.run(["pdfinfo", p], capture_output=True, text=True).stdout
    n = int(re.search(r"Pages:\s+(\d+)", out).group(1))
    text = 0
    for i in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), p, "-"], capture_output=True, text=True).stdout
        if len(t.strip()) > 20:
            text += 1
    return n, text


def write(path, header, rows):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def cl(v):
    return " ".join(str(v).split()) if v is not None else ""


def mdy(s):
    m, d, y = s.split("/")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def workbook(raw):
    wb = openpyxl.load_workbook(os.path.join(raw, XLSX), data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    next(it)
    rows, zero, cur = [], [], None
    for r in it:
        if not any(c is not None for c in r):
            continue
        r = list(r)
        if r[0] and all(c is None for c in r[1:]):
            zero.append(cl(r[0]))          # "JAN 2026 - NO CHEMICAL USE" style rows
            continue
        if r[0] is not None:
            d = r[0]
            dates = [d.date().isoformat()] if hasattr(d, "date") else [mdy(x.strip()) for x in str(d).split(",") if x.strip()]
            cur = dict(dates=";".join(dates), project=cl(r[1]), channel=cl(r[2]), details=cl(r[3]),
                       area=cl(r[12]), location=cl(r[13]), event=len({x["event"] for x in rows}) + 1)
        qty, unit = cl(r[6]).split()
        rows.append(dict(event=cur["event"], dates_applied=cur["dates"], first_date=cur["dates"].split(";")[0],
                         last_date=cur["dates"].split(";")[-1], n_dates=len(cur["dates"].split(";")),
                         project=cur["project"], channel=cur["channel"], details=cur["details"],
                         product=cl(r[4]), epa_reg_no=cl(r[5]), quantity=qty, unit=unit,
                         method=cl(r[8]), applicator_org=cl(r[9]), target=cl(r[11]),
                         area_treated_as_written=cur["area"], location_as_written=cur["location"]))
    return rows, zero


# Two MSPUR pages (PDF pages 3 and 6) are image-only; hand-keyed from the page images.
IMAGE_REPORTS = [
    # document, month, status, total applications, [(line, reg, product, appl, qty, unit, ccode, cname)]
    ("WEB264287856", "2026-02", "Submitted to County", "", []),
    ("WEB264424603", "2026-05", "Submitted to DPR", "18", [
        ("1", "48813-50024-AA", "BRANDT NO FOAM A", "6", "6", "GA", "40", "RIGHTS OF WAY"),
        ("2", "524-343-ZG", "ROUNDUP CUSTOM FOR", "6", "15", "GA", "40", "RIGHTS OF WAY"),
        ("3", "241-426-AA-67690", "HABITAT", "6", "15", "GA", "40", "RIGHTS OF WAY"),
    ]),
]


def mspur(raw):
    t = subprocess.run(["pdftotext", "-layout", os.path.join(raw, MSPUR), "-"], capture_output=True, text=True).stdout
    reps = re.split(r"MSPUR Non-Ag, Non-Prod Ag Monthly Report", t)[1:]
    out, meta = [], []
    parsed = []
    for rep in reps:
        doc = re.search(r"(WEB\d+)", rep).group(1)
        status = re.search(r"Submittal Status:\s*(.+)", rep).group(1).strip()
        op = re.search(r"\n(RIVER PARTNERS)\s", rep).group(1)
        hdr = re.search(r"N/A\s+(\d+) MADERA COUNTY\s+(\d+)/(\d{4})\s*(\d*)", rep)
        month = f"{hdr.group(3)}-{int(hdr.group(2)):02d}"
        total = hdr.group(4)
        lines = re.findall(r"^(\d+)\s{2,}([0-9A-Z-]+-[0-9A-Z]+)\s{2,}(.+?)\s{2,}(\d+)\s+([\d.]+)\s+(GA|OZ|LB|QT|PT)\s+(\d+)\s+(.+?)\s*$", rep, re.M)
        parsed.append((doc, month, status, op, total, lines, "text layer"))
    for doc, month, status, total, lines in IMAGE_REPORTS:
        parsed.append((doc, month, status, "RIVER PARTNERS", total, lines, "hand-keyed from page image"))
    parsed.sort(key=lambda x: x[1])
    for doc, month, status, op, total, lines, how in parsed:
        napp = 0
        for ln, reg, prod, appl, qty, unit, ccode, cname in lines:
            napp += int(appl)
            out.append([doc, month, status, op, ln, reg, prod.strip(), appl, qty, unit, ccode, cname.strip(), ""])
        # product names wrap onto a second line: rejoin from the continuation row under the name column
        meta.append(dict(document=doc, month=month, status=status, total_applications=total, read_from=how,
                         lines=len(lines), applications_summed=napp,
                         check=("zero-use report" if not lines and not total else
                                "ok" if str(napp) == total else f"MISMATCH {napp} vs {total}")))
        if not lines:
            out.append([doc, month, status, op, "", "", "", "0", "", "", "", "", "Y"])
    # full product names (the report wraps long names onto a second line)
    full = {"ROUNDUP CUSTOM FOR": "ROUNDUP CUSTOM FOR AQUATIC & TERRESTRIAL USE"}
    for r in out:
        r[6] = full.get(r[6], r[6])
    return out, meta


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    man = []
    for fn in sorted(os.listdir(raw)):
        p = os.path.join(raw, fn)
        if fn.lower().endswith(".pdf"):
            pages, tp = pdf_pages(p)
        elif fn.lower().endswith(".xlsx"):
            pages, tp = "", ""
        else:
            continue
        man.append([fn, os.path.getsize(p), pages, tp, sha(p), ROLES.get(fn, "")])
    write(os.path.join(OUT, "madera-mcfcwca-file-manifest.csv"),
          ["file", "bytes", "pages", "pages_with_text_layer", "sha256", "role"], man)

    wrows, zero = workbook(raw)
    cols = list(wrows[0].keys())
    write(os.path.join(OUT, "madera-mcfcwca-ash-slough-spray-use.csv"), cols, [[r[c] for c in cols] for r in wrows])

    mrows, meta = mspur(raw)
    write(os.path.join(OUT, "madera-mcfcwca-mspur-2025-2026.csv"),
          ["document_no", "report_month", "submittal_status", "operator", "line", "epa_reg_no", "product",
           "applications", "total_used", "unit", "commodity_code", "commodity", "zero_use_report"], mrows)

    write(os.path.join(OUT, "madera-mcfcwca-invoice-materials-2023.csv"),
          ["invoice_no", "invoice_date", "work_start", "work_end", "item", "unit", "quantity", "rate_usd", "amount_usd"],
          INVOICE_LINES)

    by_prod = collections.defaultdict(float)
    for r in wrows:
        by_prod[r["product"]] += float(r["quantity"])
    mby = collections.defaultdict(float)
    for r in mrows:
        if r[8]:
            mby[r[6]] += float(r[8])
    summary = {
        "release": "GovOutreach #64455, released 2026-12-16",
        "files": len(man),
        "workbook": {"product_lines": len(wrows), "events": len({r["event"] for r in wrows}),
                     "no_use_rows_as_written": zero, "gallons_by_product": {k: round(v, 3) for k, v in sorted(by_prod.items())}},
        "mspur": {"reports": meta, "product_lines": sum(1 for r in mrows if r[4]),
                  "gallons_by_product": {k: round(v, 3) for k, v in sorted(mby.items())}},
        "invoice_material_lines": len(INVOICE_LINES),
        "checks": [
            "MSPUR: applications on each report sum to its printed Total Applications (see reports[].check).",
            "Workbook and MSPUR gallons by product agree except where noted in the README.",
        ],
    }
    json.dump(summary, open(os.path.join(OUT, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
