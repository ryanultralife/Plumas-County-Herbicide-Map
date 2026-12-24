#!/usr/bin/env python3
"""Normalize the Los Alamos County, New Mexico public-records release (received 2026-12-23).

The release is one zip with 9 scanned PDFs (458 pages). Every page is an image; the only text
layer is the word REDACTED stamped over account numbers. Pages are rendered at 200 dpi and read
with tesseract (needs pdftoppm and tesseract on PATH).

What the release holds:
  * 73 monthly invoices (plus 1 one-page service-ticket invoice) from New Mexico Pest Control /
    Terminix (Rentokil) for structural pest control at County facilities: "Pest - Monthly Service",
    "Pest Control Maintenance", "PestFree365+ Maintenance", a few corrective services and
    "Resale Items".
  * 1 account statement dated 2024-11-01 listing open charges.
  * 1 services agreement AGR22-20 (pest control services, 2021-11-10 to 2028-11-09) with its
    compensation rate schedule.
None of these is a pesticide or herbicide application record: no product, active ingredient,
quantity of pesticide, area or method is given. The agreement (Section A.1.f) says the contractor
sends a service report after every service showing areas treated and the pesticide code,
percentage and amount of each pesticide; those service reports are not in the release.

Writes under the output folder (default data/incoming/2026-12/los-alamos-county-nm):
  los-alamos-county-nm-file-manifest.csv          one row per PDF: pages, SHA-256, content
  los-alamos-county-nm-documents.csv              one row per invoice / statement / agreement
  los-alamos-county-nm-pest-control-billing-lines.csv
                                                  one row per billed service line (billing, not applications)
  los-alamos-county-nm-applications.csv           header only: 0 application records in the release
  normalize_summary.json

Privacy: facility names only (street addresses dropped), no technician, staff or signatory names,
no account numbers, no free-text notes.

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_los_alamos_nm.py <folder with the 9 PDFs or the zip> [--out DIR]
"""
import argparse, csv, datetime, glob, hashlib, json, os, re, subprocess, sys, tempfile, zipfile
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "los-alamos-county-nm")

# Dates read by eye from the page image where the scan is hole-punched or the OCR misread it.
# Keyed by (file, page, service reference). Only used when the OCR date is missing.
EYE_DATES = {
    ("261222-ID00002.pdf", 11, "774952"): "2020-02-04",
    ("261222-ID00002.pdf", 24, "788510"): "2020-04-27",
    ("261222-ID00003.pdf", 7, "811948"): "2020-07-07",
    ("261222-ID00003.pdf", 9, "811965"): "2020-07-07",
    ("261222-ID00003.pdf", 11, "812068"): "2020-07-21",
    ("261222-ID00003.pdf", 27, "833548"): "2020-10-02",
    ("261222-ID00013.pdf", 14, "57874255"): "2024-01-31",
}
# The one-page service-ticket invoice: date and service read from the page image.
TICKET = dict(file="261222-ID00003.pdf", page=37, invoice="840573", date="2020-11-03",
              facility="Airport", desc="Pest - Monthly Service", amount="35.00")

FACILITY_RULES = [
    (r"golf course b\w*\.?\s*club", "Golf Course Bldg. Club House"),
    (r"golf course b\w*\.?\s*maint", "Golf Course Bldg. Maint. Shop"),
    (r"golf course", "Golf Course Bldg."),
    (r"fire station\s*#?\s*4\s*tanker", "Fire Station #4 Tanker Bay"),
    (r"fire station\s*#?\s*4", "Fire Station #4"),
    (r"fire station\s*#?\s*2", "Fire Station #2"),
    (r"fire station\s*#?\s*3", "Fire Station #3"),
    (r"fire station\s*#?\s*6", "Fire Station #6"),
    (r"fire annex", "LA County / Fire Annex"),
    (r"smart house", "Los Alamos County/The Smart House"),
    (r"airport", "Airport"),
    (r"ice rink new zam", "Ice Rink New Zam Shed"),
    (r"ice rink locker", "Ice Rink Locker 3&4 (old Zam Shed)"),
    (r"ice rink", "Ice Rink Main"),
    (r"mesa public", "Mesa Public Library"),
    (r"wr senior|white rock senior", "White Rock Senior Center"),
    (r"eco transfer", "Eco Transfer Station"),
    (r"eco station", "Eco Station"),
    (r"red cross", "Red Cross Building"),
    (r"town h", "White Rock Town Hall"),
    (r"animal shelter", "Animal Shelter"),
    (r"little theatre", "La Little Theatre"),
    (r"aquatic", "Los Alamos County Aquatic Center"),
    (r"historical museum", "Historical Museum"),
    (r"justice center", "Justice Center & Police Dept"),
    (r"ehart", "Betty Ehart Senior Center"),
    (r"community building", "Community Building"),
    (r"fuller lodge", "Fuller Lodge"),
    (r"overlook park", "White Rock Overlook Park Maintenance"),
    (r"waste & wa\w+ plant|waste & water", "Los Alamos Waste & Water Plant"),
    (r"waste water", "White Rock Waste Water Plant"),
    (r"youth activity", "White Rock Youth Activity Center"),
    (r"visitor", "White Rock Visitor Center"),
    (r"white rock activity", "White Rock Activity Center"),
    (r"white rock library", "White Rock Library"),
    (r"municipal complex", "Municipal Complex"),
    (r"civil defense", "Civil Defense Bldg."),
    (r"pajarito", "Pajarito Cliffs 1"),
    (r"p[ce]s-?\s*1c", "Pajarito Cliffs 1"),
    (r"p[ce]s-?\s*2h", "Pcs-2h (Pajarito Cliffs site)"),
    (r"p[ce]s-?\s*3e", "Pcs-3e (Pajarito Cliffs site)"),
    (r"p[ce]s-?\s*4b", "Pcs-4b (Pajarito Cliffs site)"),
    (r"p[ce]s-?\s*5s?d", "Pcs-5d (Pajarito Cliffs site)"),
    (r"transit trailer", "TA3 Transit Trailer"),
    (r"bays? waste", "Bayo Waste Water Plant"),
]
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ocr_pdf(pdf, workdir):
    b = os.path.splitext(os.path.basename(pdf))[0]
    d = os.path.join(workdir, b)
    os.makedirs(d, exist_ok=True)
    subprocess.run(["pdftoppm", "-r", "200", "-gray", "-png", pdf, os.path.join(d, "p")],
                   check=True, stderr=subprocess.DEVNULL)
    pages = []
    for png in sorted(glob.glob(os.path.join(d, "p-*.png")), key=lambda f: int(re.search(r"p-(\d+)", f).group(1))):
        txt = png[:-4] + ".txt"
        if not os.path.exists(txt):
            env = dict(os.environ, OMP_THREAD_LIMIT="1")
            subprocess.run(["tesseract", png, png[:-4], "--psm", "6"], check=True, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pages.append(open(txt, encoding="utf-8", errors="replace").read())
    return pages


def pd(s):
    s = re.sub(r"[^0-9/]", "", s or "")
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})$", s)
    if not m:
        m2 = re.match(r"^(\d)1(\d{2})/(\d{4})$", s)  # slash read as 1, e.g. 7131/2023
        if m2:
            s = f"{m2.group(1)}/{m2.group(2)}/{m2.group(3)}"
            m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})$", s)
    if not m:
        return None
    mo, da, yr = map(int, m.groups())
    if yr < 100:
        yr += 2000
    try:
        return datetime.date(yr, mo, da)
    except ValueError:
        return None


SVC = re.compile(r"(?i)(pest\s*-\s*monthly service|pest control maintenance|pestfree\S{0,4}\s*\+?\s*maintenance|resale items|(?:general pest control|carpenter ant treatment|pest service)\s*-?\s*corrective|pest service)")


def norm_desc(s):
    u = s.upper()
    if "RESALE" in u: return "Resale Items"
    if "CORRECTIVE" in u and "CARPENTER" in u: return "Carpenter Ant Treatment - Corrective"
    if "CORRECTIVE" in u and "GENERAL" in u: return "General Pest Control - Corrective"
    if "CORRECTIVE" in u: return "Pest Service Corrective"
    if "PESTFREE" in u: return "PestFree365+ Maintenance"
    if "MAINTENANCE" in u: return "Pest Control Maintenance"
    if "MONTHLY" in u: return "Pest - Monthly Service"
    return s.strip()


# Layout B lines that print only the street (July-August 2022 invoices). Street addresses are not
# stored in this repo, so the lookup is keyed on the SHA-256 of the normalized street string
# (leading "/" removed, upper case). Only strings that belong to exactly one facility elsewhere in
# the release are listed; any other street-only string is left as "Facility name not legible".
STREET_HASH_TO_FACILITY = {
    "619369006f7b01acc8b275c073c0b6c733cf0cd3c2ecb94d1054f5e1ebe58a18": "Community Building",
    "8bb74a3af59f15cc1e467d3952f8e85af71c51f578d1c9abb07cdb222223f4cc": "Justice Center & Police Dept",
    "5c96acbee9b76747fe1f090839aeee9455e250bf866cbf6ba3f9a5cf3a40b356": "Golf Course Bldg. Maint. Shop",
    "faec6b2a004c72fc3fc6e867b0aa4795e24d46eb148da41ac7bd25e2f47eb47b": "Golf Course Bldg. Club House",
    "3383de5d4d7835375264f751b25f3025a9210d90fee1c7a516f100d49448721f": "Airport",
    "542e76113ee1e2d22ab8ed3c2eb1678b08209a8527087b59ed8e2c4323da51fe": "Mesa Public Library",
    "16907f47da16483d5cd02613a4fdbf64e8a6460eb3b1a935c409c845827ddb06": "Fire Station #2",
    "42e935b87303bef1ae522c04faf759bad3d4c284e806e59748046a0cc016c149": "Fire Station #6",
    "c981b5b3335312ac32344490a70798652b50a210a5316575d7cd6525f12e998a": "White Rock Senior Center",
    "f917cd9c0d8c9c4976b9a226b573a9790ebd40e53c7f6e5b69039e17e6851ca3": "Red Cross Building",
    "f9603ccacc585c32e11c2d10d23e6a34c0e4e39a6ceb965f9f0cf16e6f56ce99": "Animal Shelter",
    "1efd3a1787fa8d4cab676fdf237d747558fc0f0565cfa41ef9d9086dd56dffe8": "La Little Theatre",
    "70a975af5337dab04d9dfe8ca110f4511cc5dde4384622582a2bc5051e8949b9": "Historical Museum",
    "2afd318be71ab9511d031b204b2956f0c6e2cf3fa51333d9ffbeea5846308821": "Fuller Lodge",
    "ef723dba2484bea0d3b98f77eda5c7cbf513f28c3988776de7a34f6e02593354": "Betty Ehart Senior Center",
    "9fb38144d2af5b2cb20f8b5af2a4bbba84ce3671239ece1aeadc988fd9e98c1d": "Fire Station #3",
    "1f4ae73bda7d55fe632a0b0f4745e7123d25aa6f018a652ea55da6e979b52cd3": "White Rock Activity Center",
    "ed042b763db58a8dafc3edf94ceffbc5a787f4a44136c94952bb51078427ed49": "Civil Defense Bldg.",
    "3d5feaccc36c2707f566c6fd3a59a8ec31c05d7585022cd9f3748cf22bb05e35": "Los Alamos Waste & Water Plant",
    "75b4d1ef5906c7657ac27bf40d138ab030a8b8e3780689fc992f0ba154810c04": "Pajarito Cliffs 1",
    "346a8d4d6dce05d8702a2ad795a8368373ebaa7e18b5a556e9436c60f9c1c8e7": "Pcs-2h (Pajarito Cliffs site)",
    "d596934b823065f73bf335f1856f4a90eb545e78a801a55e5a36ecf21033020a": "Pcs-3e (Pajarito Cliffs site)",
    "efe9f8967ef18326b907f98706e344fb152d10e7ff86be21423076b78c576f49": "Pcs-5d (Pajarito Cliffs site)",
    "ee36e25ace1aca693d7cea3571263e3ea3483f499a3e7d91ffc7853600798f60": "Pcs-4b (Pajarito Cliffs site)",
    "ebfa5c77be091e2dc9137a45e9376590c513c12666b3551b7a7f5175c34d1c65": "Los Alamos County Aquatic Center",
    "c0274585612990fd95d73160a332b0aba89d0e2ddc212acf689bb2957046871b": "Municipal Complex",
    "39da647d58dbd9e30d6fdf0cd6f4f09da06942dab3c33d2f172f56fc86f725bf": "White Rock Visitor Center",
}


def facility(site):
    s = (site or "").strip()
    low = s.lower()
    if re.match(r"^/?\s*\d", s):
        u = re.sub(r"^/\s*", "", s.upper())
        name = STREET_HASH_TO_FACILITY.get(hashlib.sha256(u.encode("utf-8")).hexdigest())
        if name:
            return name
        return "Facility name not legible"
    for pat, name in FACILITY_RULES:
        if re.search(pat, low):
            return name
    return "Facility name not legible"


def split_docs(fname, pages):
    docs = []
    if fname.endswith("ID00007.pdf"):
        return [dict(file=fname, start=1, end=len(pages), type="services agreement")]
    cur = None
    prevnum = None
    for n, t in enumerate(pages, 1):
        m = re.search(r"Page (\d+) of\s*(\d+)", t)
        nums = re.findall(r"(?:Invoice\s*#:?|INVOICE#|Invoice [Nn]umber:?)\s*(\d{4,8}C?)", t)
        num = nums[0] if nums else None
        new = cur is None or (m and m.group(1) == "1") or (not m and num and num != prevnum)
        if new:
            typ = "account statement" if re.search(r"Account Statement|Statement Date", t) else "invoice"
            if "TECHNICIAN SIGNATURE" in t:
                typ = "service-ticket invoice"
            cur = dict(file=fname, start=n, end=n, type=typ)
            docs.append(cur)
        else:
            cur["end"] = n
        if num:
            prevnum = num
    return docs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", help="folder with the release PDFs, or the release zip")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--ocr-cache", default=None, help="folder for page images and OCR text (default: temp)")
    a = ap.parse_args()

    src = a.src
    tmp = tempfile.mkdtemp(prefix="lanm-")
    if os.path.isfile(src) and src.lower().endswith(".zip"):
        zip_sha = sha256(src)
        with zipfile.ZipFile(src) as z:
            z.extractall(tmp)
        src = tmp
    else:
        zip_sha = ""
    pdfs = sorted(glob.glob(os.path.join(src, "**", "*.pdf"), recursive=True))
    if not pdfs:
        sys.exit("no PDFs found")
    cache = a.ocr_cache or os.path.join(tmp, "ocr")
    os.makedirs(a.out, exist_ok=True)

    manifest, docs, lines = [], [], []
    for pdf in pdfs:
        fname = os.path.basename(pdf)
        pages = ocr_pdf(pdf, cache)
        for d in split_docs(fname, pages):
            d["pages_text"] = pages
            docs.append(d)
        manifest.append(dict(file=fname, pages=len(pages), sha256=sha256(pdf)))

    out_docs = []
    for di, d in enumerate(docs):
        P = d["pages_text"]
        s, e, fname = d["start"], d["end"], d["file"]
        text = "\n".join(P[n - 1] for n in range(s, e + 1))
        nums = re.findall(r"(?:Invoice\s*#:?|INVOICE#|Invoice [Nn]umber:?)\s*(\d{4,8}C?)", text) + re.findall(r"\b(\d{6}C)\b", text)
        invnum = Counter(nums).most_common(1)[0][0] if nums else ""
        idate = None
        for m in re.finditer(r"(?:Invoice Date:?|Statement Date:)\s*([0-9/]+)", text):
            idate = pd(m.group(1))
            if idate:
                break
        if not idate:
            m = re.search(r"Invoice date:\s*\n\s*([0-9/]+)", text)
            if m:
                idate = pd(m.group(1))
        due = re.findall(r"(?:Total Amount Due:?|Total due:?\s*\n?[^\n$]*|TOTAL DUE:?)\s*\$?([\d,]+\.\d\d)", text)
        vendor = ""
        if d["type"] != "services agreement":
            vendor = "Terminix (a Rentokil company)" if "TERMINIX" in text.upper() else "New Mexico Pest Control (a Rentokil company)"
        rec = dict(doc=di, file=fname, start=s, end=e, type=d["type"], invoice=invnum,
                   invoice_date=idate.isoformat() if idate else "", total_due=(due[0].replace(",", "") if due else ""),
                   vendor=vendor)
        out_docs.append(rec)
        if d["type"] == "services agreement":
            continue
        if d["type"] == "service-ticket invoice":
            lines.append(dict(doc=di, file=fname, page=TICKET["page"], facility=TICKET["facility"], date=TICKET["date"],
                              desc=TICKET["desc"], amount=TICKET["amount"], ref="", layout="ticket"))
            rec["invoice_date"] = TICKET["date"]
            continue
        cur_site = None
        for n in range(s, e + 1):
            L = P[n - 1].splitlines()
            for i, line in enumerate(L):
                st = line.strip()
                m = re.match(r"(?i)Service Address:\s*(.*)", st)
                if m:
                    cur_site = m.group(1).strip()
                    continue
                m = re.match(r"^(.*)\b(\d{6,9})\s+(.+?)\s+\$?([\d,]+[.:]\d\d)", st) if not re.search(r"(?i)invoice|account|date:|page ", st) else None
                if m and SVC.search(m.group(3)) and not re.match(r"(?i)service address", st):
                    dd = pd(m.group(1))
                    ref = m.group(2)
                    date = dd.isoformat() if dd else EYE_DATES.get((fname, n, ref), "")
                    lines.append(dict(doc=di, file=fname, page=n, facility=facility(cur_site), date=date,
                                      desc=norm_desc(m.group(3)), amount=m.group(4).replace(":", ".").replace(",", ""),
                                      ref=ref, layout="A"))
                    continue
                sm = SVC.match(st)
                if sm and not st.lower().startswith("service address"):
                    dd = None; site = ""; ref = ""; onj = None; ontext = ""
                    for j in range(i + 1, min(i + 8, len(L))):
                        nx = L[j].strip()
                        if SVC.match(nx):
                            break
                        mm = re.search(r"\b[O0]N\s+(\d{1,2}/\d{1,2}/\d{2,4})", nx)
                        if mm:
                            x = pd(mm.group(1)); dd = x.isoformat() if x else ""
                            onj = j; ontext = nx
                            break
                        if not site and nx and not re.match(r"(?i)sales tax|thank you", nx):
                            site = nx
                    if onj is None:
                        continue
                    om = re.search(r"Order\s*#\s*(\d+)", " ".join(L[i:onj + 1]))
                    if om:
                        ref = om.group(1)
                    if len(ref) < 6:
                        ref = ""  # OCR cut the order number short
                    am = re.findall(r"\$?([\d,]+\.\d\d)", st)
                    lines.append(dict(doc=di, file=fname, page=n, facility=facility(site), date=dd or "",
                                      desc=norm_desc(sm.group(1)), amount=(am[0].replace(",", "") if am else ""),
                                      ref=ref, layout="B"))

    # The credit-memo adjustment line on invoice 666584C is billing, not a service: drop it.
    lines = [l for l in lines if not l["facility"].startswith("CM")]
    # Page 15 of ID00015 is page 2 of invoice 677367C, scanned before its page 1: attribute by page content.
    for l in lines:
        if l["file"] == "261222-ID00015.pdf" and l["page"] == 15:
            for r_ in out_docs:
                if r_["invoice"] == "677367C":
                    l["doc"] = r_["doc"]

    # statement lines that repeat a charge already on an invoice in the release
    inv_keys = set()
    for l in lines:
        if out_docs[l["doc"]]["type"] != "account statement":
            inv_keys.add((l["facility"], l["date"], l["amount"]))
            if l["ref"]:
                inv_keys.add(("ref", l["ref"]))
    for l in lines:
        t = out_docs[l["doc"]]["type"]
        if t == "account statement":
            dup = (l["ref"] and ("ref", l["ref"]) in inv_keys) or ((l["facility"], l["date"], l["amount"]) in inv_keys)
            l["kind"] = "account statement line (billing; repeats an invoiced charge)" if dup else "account statement line (billing, not an application record)"
        else:
            l["kind"] = "invoice line (billing, not an application record)"

    # ---------- write ----------
    for m in manifest:
        ds = [r_ for r_ in out_docs if r_["file"] == m["file"]]
        kinds = Counter(r_["type"] for r_ in ds)
        m["documents"] = "; ".join(f"{v} {k}" for k, v in sorted(kinds.items()))
        m["committed"] = "no (raw file held outside git)"
    with open(os.path.join(a.out, "los-alamos-county-nm-file-manifest.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "pages", "sha256", "documents", "committed"])
        w.writeheader(); w.writerows(manifest)

    by = defaultdict(list)
    for l in lines:
        by[l["doc"]].append(l)
    with open(os.path.join(a.out, "los-alamos-county-nm-documents.csv"), "w", newline="") as f:
        cols = ["file", "pages", "document_type", "vendor", "invoice_number", "invoice_or_statement_date",
                "total_due_usd", "billing_lines", "service_date_min", "service_date_max", "note"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r_ in out_docs:
            ls = by[r_["doc"]]
            ds = sorted(l["date"] for l in ls if l["date"])
            note = ""
            if r_["type"] == "services agreement":
                note = ("Services Agreement AGR22-20, Incorporated County of Los Alamos and Rentokil North America dba New Mexico Pest Control, "
                        "effective 2021-11-10 through 2028-11-09; monthly structural pest, termite and rodent control at County facilities; "
                        "Exhibit A compensation rate schedule. Section A.1.f requires service reports with pesticide code, percentage and amount; none in the release.")
            elif r_["type"] == "account statement":
                note = "Account statement listing open charges; billing, not applications."
            elif r_["type"] == "service-ticket invoice":
                note = ("One-page service ticket for the Airport: monthly pest service. Printed note says the exterior was inspected and treated "
                        "for general pests and bait added to an exterior bait station; no product, amount or method of pesticide given.")
            elif r_["invoice"] == "156129C":
                note = "Only pages 1, 5 and 6 of 6 are in the scan; pages 2-4 are missing."
            elif r_["file"] == "261222-ID00010.pdf" and r_["invoice"] == "120088C":
                note = "Includes one trailing page of late-payment and fuel-surcharge terms."
            w.writerow({"file": r_["file"], "pages": f"{r_['start']}-{r_['end']}" if r_["end"] > r_["start"] else str(r_["start"]),
                        "document_type": r_["type"], "vendor": r_["vendor"], "invoice_number": r_["invoice"],
                        "invoice_or_statement_date": r_["invoice_date"], "total_due_usd": r_["total_due"],
                        "billing_lines": len(ls), "service_date_min": ds[0] if ds else "", "service_date_max": ds[-1] if ds else "",
                        "note": note})

    lines_sorted = sorted(lines, key=lambda l: (l["file"], l["page"]))
    with open(os.path.join(a.out, "los-alamos-county-nm-pest-control-billing-lines.csv"), "w", newline="") as f:
        cols = ["source_file", "source_page", "document_type", "invoice_number", "service_ref", "service_date",
                "facility", "service_description", "charge_usd", "classification"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for l in lines_sorted:
            r_ = out_docs[l["doc"]]
            w.writerow({"source_file": l["file"], "source_page": l["page"], "document_type": r_["type"],
                        "invoice_number": r_["invoice"], "service_ref": l["ref"], "service_date": l["date"],
                        "facility": l["facility"], "service_description": l["desc"], "charge_usd": l["amount"],
                        "classification": l["kind"]})

    with open(os.path.join(a.out, "los-alamos-county-nm-applications.csv"), "w", newline="") as f:
        csv.writer(f).writerow(["date", "location", "product", "active_ingredient", "amount", "units", "area_acres", "method", "note"])

    inv_lines = [l for l in lines if out_docs[l["doc"]]["type"] != "account statement"]
    st_lines = [l for l in lines if out_docs[l["doc"]]["type"] == "account statement"]
    dates = sorted(l["date"] for l in inv_lines if l["date"])
    summ = dict(
        pdf_files=len(pdfs), pages=sum(m["pages"] for m in manifest), zip_sha256=zip_sha,
        documents=len(out_docs),
        invoices=sum(1 for r_ in out_docs if r_["type"] == "invoice"),
        service_ticket_invoices=sum(1 for r_ in out_docs if r_["type"] == "service-ticket invoice"),
        account_statements=sum(1 for r_ in out_docs if r_["type"] == "account statement"),
        services_agreements=sum(1 for r_ in out_docs if r_["type"] == "services agreement"),
        invoice_billing_lines=len(inv_lines), statement_billing_lines=len(st_lines),
        statement_lines_repeating_invoice=sum(1 for l in st_lines if "repeats" in l["kind"]),
        billing_lines_by_description=dict(Counter(l["desc"] for l in lines).most_common()),
        invoice_service_date_min=dates[0] if dates else "", invoice_service_date_max=dates[-1] if dates else "",
        billing_lines_without_readable_date=sum(1 for l in lines if not l["date"]),
        application_records=0, staged_rows=0,
    )
    with open(os.path.join(a.out, "normalize_summary.json"), "w") as f:
        json.dump(summ, f, indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
