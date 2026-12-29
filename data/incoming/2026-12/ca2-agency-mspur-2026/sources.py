"""Read the CA-2 agency monthly summary files into one line shape."""
import csv, re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

def rows(rel):
    with (BASE / rel).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def num(v):
    v = str(v or "").replace(",", "").strip()
    try:
        return float(v)
    except ValueError:
        return None

def epa(v):
    p = [x for x in str(v or "").strip().split("-") if x]
    if len(p) >= 4:
        a, b, c, d = p[:4]
        out = f"{int(a)}-{int(b)}-{c}"
        return out + (f"-{int(d)}" if d.isdigit() and int(d) else "")
    return "-".join(p)

def split_comm(v):
    m = re.match(r"\s*(\d+)(?:-\d+)?:?\s*(.*)", v or "")
    return (m.group(1), m.group(2).strip()) if m else ("", v or "")

def line(item, idx, **k):
    d = dict(item=item, src_line=idx, permit="", doc="", lineno="", year=0, month=0, product="",
             reg="", qty=None, unit="", n_appl="", code="", comm="", acres="", status="", drop="")
    d.update(k)
    d["reg"] = epa(d["reg"])
    if not d["drop"] and (not d["qty"] or d["qty"] <= 0):
        d["drop"] = "zero_use"
    if not d["drop"] and "INERT" in d["product"].upper():
        d["drop"] = "inert"
    st = d["status"].upper()
    if not d["drop"] and ("REJ" in st or "REJECT" in st):
        d["drop"] = "rejected"
    if not d["drop"] and ("DRAFT" in st or "DFT" in st):
        d["drop"] = "draft"
    return d

def calag(item, rel, ym="Month/Year"):
    out = []
    seen = {}
    for i, r in enumerate(rows(rel), 2):
        doc = r.get("Document #", "")
        key = doc or r[ym]
        seen[key] = seen.get(key, 0) + 1
        tu = (r.get("Treated Units") or "").upper()
        out.append(line(item, i, permit=r["Permit #"], doc=doc, lineno=str(seen[key]),
            year=int(r[ym][:4]), month=int(r[ym][5:7]), product=r["Product"].strip(), reg=r["EPA Reg No"],
            qty=num(r["Quantity Used"]), unit=r["Quantity Units"], n_appl=r.get("# Appl.", ""),
            code=r["Commodity Code"].split("-")[0], comm=r["Commodity"],
            acres=r.get("Treated Amount", "") if tu.startswith("AC") else "",
            status="/".join(x for x in (r.get("Rpt Status", ""), r.get("Sub Status", "")) if x),
            drop="zero_use" if r.get("Zero Use", "U") not in ("U", "") else ""))
    return out

def mspur_std(item, rel):
    out = []
    for i, r in enumerate(rows(rel), 2):
        c, cm = split_comm(r["commodity_treated"])
        out.append(line(item, i, permit=r["permit_number"], doc=r["document_number"], lineno=r["line_number"],
            year=int(r["report_month"][:4]), month=int(r["report_month"][5:7]), product=r["product_name"].strip(),
            reg=r["epa_reg_no"], qty=num(r["quantity_used"]), unit=r["quantity_unit"], n_appl=r["num_applications"],
            code=c, comm=cm, acres=r["area_treated"] if r["area_unit"] == "A" else "", status=r["submittal_status"],
            drop="zero_use" if r["record_type"].endswith("zero_use") else ""))
    return out

def load_all():
    L = {}
    L["amador-pw-roadside"] = calag("amador-pw-roadside", "amador/amador-monthly-summary-2022-2026.csv")
    L["kings-pw-herbicide"] = calag("kings-pw-herbicide", "kings-pw/kings-pw-mspur-2021-2026.csv")
    L["sac-dot-roadside"] = calag("sac-dot-roadside", "sacramento-dot/sacramento-dot-monthly-summary-2021-2026-accepted.csv")
    L["sd-dpw-roadside"] = calag("sd-dpw-roadside", "san-diego-pw/san-diego-pw-monthly-summary-2021-2026.csv")
    L["shasta-ag"] = calag("shasta-ag", "shasta/shasta-26-2510-ag-mspurs-2020-2026.csv")
    L["shasta-rss"] = calag("shasta-rss", "shasta/shasta-26-2510-redding-spray-service-mspurs-2020-2026.csv")
    L["midpen-herbicide"] = mspur_std("midpen-herbicide", "midpen/midpen-mspur-first-batch.csv")
    L["sac-dwr-drainage"] = mspur_std("sac-dwr-drainage", "sacramento-dwr/sacramento-dwr-mspur-2020-2026.csv")

    def add(item, rel, fn):
        seen = {}
        out = []
        for i, r in enumerate(rows(rel), 2):
            k = fn(r)
            if "ym" in k:
                ym = k.pop("ym"); k["year"] = int(ym[:4]); k["month"] = int(ym[5:7])
            k.setdefault("qty", None)
            if not k.get("lineno"):
                key = (k.get("doc") or f"{k['year']}-{k['month']}")
                seen[key] = seen.get(key, 0) + 1
                k["lineno"] = str(seen[key])
            out.append(line(item, i, **k))
        L[item] = out

    add("butte-pw-roadside", "butte/butte-r007350-monthly-pur-lines.csv", lambda r: dict(
        permit="0405016", doc=r["document"], lineno=r["line"], year=int(r["year"]), month=int(r["month"]),
        product=r["product"], reg=r["reg_no"], qty=num(r["amount"]), unit=r["unit"], n_appl=r["n_appl"],
        code=split_comm(r["commodity"])[0], comm=split_comm(r["commodity"])[1], status=r["submittal_status"]))
    add("glenn-pw-roadside", "glenn-pw/glenn-pw-mspur-monthly-lines.csv", lambda r: dict(
        permit=r["permit"], ym=r["month"], lineno=r["line"], product=r["product"], reg=r["reg_no"],
        qty=num(r["amount"]), unit=r["unit"], n_appl=r["n_applications"], code=r["commodity_code"],
        comm=r["commodity"], status=r["report_status"] + "/" + r["submittal_status"]))
    add("mariposa-pw-roadside", "mariposa-pw/mariposa-monthly-summary-2026-01.csv", lambda r: dict(
        doc=r["document_no"], ym=r["month_year"], lineno=r["line"], product=r["product"], reg=r["epa_reg_no"],
        qty=num(r["quantity_used"]), unit=r["quantity_units"], n_appl=r["n_appl"], code=r["commodity_code"],
        comm=r["commodity"], status="Accepted by DPR"))
    add("paradise-roadside", "paradise-pw/paradise-pw-fall-2026-contractor-mspur.csv", lambda r: dict(
        doc=r["telus_doc_id"], ym=r["month_year"], product=r["product"].split(" (")[0], reg=r["epa_reg_no"],
        qty=num(r["quantity_used"]), unit=r["quantity_units"], n_appl=r["n_appl"], code=r["commodity_code"],
        comm="RIGHTS OF WAY", status="Sent"))
    add("rcfcwcd-herbicide", "rcfcwcd/rcfcwcd-mspur-2020-2026.csv", lambda r: dict(
        permit=r["permit"], doc=r["document"], ym=r["report_month"], lineno=r["line"], product=r["product"],
        reg=r["reg_no"], qty=num(r["quantity"]), unit=r["unit"], n_appl=r["n_appl"], code=r["commodity_code"],
        comm=r["commodity"], status=r["submittal_status"]))
    add("sj-pw-roadside", "san-joaquin-pw/san-joaquin-pw-channel-maintenance-mspur-2021-2026.csv", lambda r: dict(
        permit=r["permit_number"], doc=r["document_number"], ym=r["report_month"], product=r["product_name"],
        reg=r["epa_reg_no"], qty=num(r["quantity_used"]), unit=r["quantity_unit"], n_appl=r["num_applications"],
        code=r["commodity_code"].split("-")[0], comm=r["commodity"],
        acres=r["treated_amount"] if r["treated_units"].upper().startswith("AC") else "",
        status=r["report_status"] + "/" + r["submittal_status"]))
    add("stanislaus-pw-roadside", "stanislaus-pw/stanislaus-pw-monthly-summary-combined-2020-2026.csv", lambda r: dict(
        permit=r["permit_no"], doc="p" + r["source_page"], ym=r["report_month"], lineno=r["line_no"],
        product=r["product_name"], reg=r["epa_reg_no"], qty=num(r["quantity_used"]), unit=r["quantity_units"],
        n_appl=r["num_applications"], code=split_comm(r["commodity"])[0], comm=split_comm(r["commodity"])[1]))
    add("yuba-water-herbicide", "yuba-water/yuba-water-monthly-use-2025-2026.csv", lambda r: dict(
        permit=r["permit_no"], doc=r["document_no"], ym=r["report_month"], lineno=r["line"], product=r["product"],
        reg=r["epa_reg_no"], qty=num(r["quantity_used"]), unit=r["quantity_units"], n_appl=r["n_appl"],
        code=r["commodity_code"], comm=r["commodity"], status=r["submittal_status"]))

    # Yolo: the monthly summary export first, then PUR-form lines, then workbook-only lines.
    y = calag("yolo-ag-roadside", "yolo-ag/yolo-roadside-monthly-summary-2020-2021.csv")
    forms = rows("yolo-ag/yolo-roadside-pur-forms-2020-2022.csv")
    for i, r in enumerate(forms, 2):
        y.append(line("yolo-ag-roadside", i, permit=r["permit_number"], doc=f"form{r['month'][:4]}p{r['source_page']}",
            lineno=str(i - 1), year=int(r["month"][:4]), month=int(r["month"][5:7]), product=r["product"],
            reg=r["epa_reg_number_as_written"], qty=num(r["quantity"]), unit=r["unit"], n_appl=r["number_of_applications"],
            code=r["code"], comm="RIGHTS OF WAY"))
    L["yolo-ag-roadside"] = y
    L["yolo-workbook"] = [line("yolo-workbook", i, permit=r["permit_number"], year=int(r["month"][:4]),
        month=int(r["month"][5:7]), product=r["product"], reg=r["epa_reg_number"], qty=num(r["quantity"]),
        unit=r["unit"], code="40", comm="RIGHTS OF WAY") for i, r in enumerate(rows("yolo-ag/yolo-roadside-right-of-way-2020-2022.csv"), 2)]
    add("sbcwd-canal-herbicide", "san-benito-cwd/sbcwd-completion-notice-2026-03-20.csv", lambda r: dict(
        permit=r["permit"], doc=r["document"], ym=r["application_date"], lineno=r["line"], product=r["product"],
        reg=r["reg_no"], qty=num(r["quantity"]), unit=r["unit"], n_appl="1", code=r["commodity_code"],
        comm=r["commodity"], acres=r["acres"], status="",
        drop="" if r["reg_no"] else "no_registration_fertilizer"))
    for x in L["yolo-workbook"]:
        if (x["year"], x["month"], x["reg"]) == (2021, 12, "432-1528"):
            y2 = dict(x, item="yolo-ag-roadside", doc="rowbook2021", lineno=str(x["src_line"]))
            L["yolo-ag-roadside"].append(y2)
    del L["yolo-workbook"]
    return L
