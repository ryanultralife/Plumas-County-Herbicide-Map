#!/usr/bin/env python3
"""Normalize the Fresno Metropolitan Flood Control District first rolling production (received 2026-12-23).

The production is one scanned PDF of 237 pages plus a one-page cover letter from the District's
counsel. Every records page is a District form:
  * 233 District "Pesticide Use Report" forms (two layouts), filled in by hand by contractors:
    contractor, agreement number, facility, work order, treatment type, dates of application,
    acreage, application method, chemicals used, quantity of chemicals used.
  * 3 "Aquatic Pesticides Permit Applicator Log" forms.
  * 1 basin acreage table ("2025 Undeveloped Basin Vegetation Spraying") attached to page 39.

The handwriting does not OCR reliably, so each page was read from the page image and written to
fmfcd-herbicide-page-transcription.psv (one line per page, '|' separated). This script turns that
transcription into the output CSVs. The transcription leaves out contractor, staff and signatory
names, signatures and the free-text comments, BMP and weather lines. Where a facility line carried a
qualifier that could be a personal name, only the facility code is kept.

Nothing is loaded to the database by this script.

Writes under the output folder (default: this script's fmfcd-herbicide folder):
  fmfcd-herbicide-applications.csv     one row per use-report / applicator-log page
  fmfcd-herbicide-area-parts.csv       one row per acreage part written on a form (boom / hand, aquatic / terrestrial, mix)
  fmfcd-herbicide-products.csv         one row per product listed on a form, with amount or rate as written
  fmfcd-herbicide-basin-table.csv      the page 40 basin acreage table
  fmfcd-herbicide-file-manifest.csv    the two source PDFs (held outside git), pages and SHA-256
  normalize_summary.json

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_fmfcd.py [--src DIR] [--out DIR]
--src is optional; when given, the two source PDFs are hashed into the manifest.
"""
import argparse, csv, hashlib, json, os, re
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "fmfcd-herbicide")
TRANSCRIPTION = "fmfcd-herbicide-page-transcription.psv"

SOURCES = [
    ("fmfcd-First_Production_Records__SprayMap_Request_.pdf", 237,
     "47a1d2e8b8b97f0fbc324c7130bb9c5f5138217aff8053a53c85e02634e9bbbd",
     "first production records: 233 District Pesticide Use Report forms, 3 Aquatic Pesticides Permit Applicator Logs, 1 basin acreage table"),
    ("fmfcd-FMFCD_Production_Response_to_SprayMap_PRA_Request_4059956.1_.pdf", 1,
     "929b90a5d57d3abc14bcf6983d126d06ecf2bc387b23f1d01bef90dd07ba80e8",
     "cover letter dated 2026-12-23: first production; additional records, as needed, on a rolling basis"),
]

DOC_TYPE = {
    "PUR A": "District Pesticide Use Report",
    "PUR B": "District Pesticide Use Report (rural forms layout, with agreement and work order numbers)",
    "AQUATIC": "Aquatic Pesticides Permit Applicator Log",
    "TABLE": "Basin acreage table (attachment to page 39)",
}

# facility text as written -> (facility code, facility name)
FACILITIES = {
    "HCC": ("HCC", ""), "BPEB": ("BPEB", ""), "FCR": ("FCR", "Fancher Creek Reservoir"),
    "PCB": ("PCB", ""), "Fancher Creek Detention Basin": ("FCB", "Fancher Creek Detention Basin"),
    "ADB/BX": ("ADB/BX", ""), "ADB / BX": ("ADB/BX", ""), "BDR": ("BDR", "Big Dry Creek Reservoir"),
    "Redbank Creek Reservoir": ("RCR", "Redbank Creek Reservoir"),
    "Redbank Creek Detention Basin": ("RCB", "Redbank Creek Detention Basin"),
    "BY": ("BY", ""), "LDC": ("LDC", ""), "Alluvial Detention Basin": ("ADB", "Alluvial Detention Basin"),
    "Alluvial Drain Channel": ("ADC", "Alluvial Drain Channel"), "Big Dry Creek Channel": ("BDC", "Big Dry Creek Channel"),
    "Big Dry Creek Diversion Channel": ("BDD", "Big Dry Creek Diversion Channel"), "FCB": ("FCB", "Fancher Creek Detention Basin"),
    "Fancher Creek Reservoir": ("FCR", "Fancher Creek Reservoir"),
    "Holland Creek Diversion Channel": ("HCC", "Holland Creek Diversion Channel"),
    "Pup Creek Detention Basin": ("PEB", "Pup Creek Detention Basin"), "Pup Creek Channel": ("PCC", "Pup Creek Channel"),
    "PEB/Pup": ("PEB", "Pup Creek Detention Basin"), "RCR": ("RCR", "Redbank Creek Reservoir"),
    "Urban Basins (IG, TT-1, NN-113, FF-EN, EG, DJ, AS)": ("", "Urban Basins (IG, TT-1, NN-113, FF-EN, EG, DJ, AS)"),
    "ADB/BY": ("ADB/BY", ""), "BDC": ("BDC", "Big Dry Creek Channel"), "PEB": ("PEB", "Pup Creek Detention Basin"),
    "PCC": ("PCC", "Pup Creek Channel"), "RCB": ("RCB", "Redbank Creek Detention Basin"), "ADC": ("ADC", "Alluvial Drain Channel"),
    "Various Basins - see attached (page 40)": ("", "Various Basins (see page 40)"),
    "Various Basins": ("", "Various Basins"), "BDR Basin/Channel": ("BDR", "Big Dry Creek Reservoir"),
    "ADB/BX": ("ADB/BX", ""), "PCB Basin/Channel": ("PCB", ""), "BY Basin/Channel": ("BY", ""),
    "BDD": ("BDD", "Big Dry Creek Diversion Channel"), "Big Dry Creek Reservoir": ("BDR", "Big Dry Creek Reservoir"), "Big Dry Creek Res.": ("BDR", "Big Dry Creek Reservoir"),
    "Various urban basins & channels": ("", "Various urban basins & channels"),
    "Big Dry Reservoir - BDR": ("BDR", "Big Dry Creek Reservoir"), "FCR Basin/Channel": ("FCR", "Fancher Creek Reservoir"),
    "LM, AB, AD, AC1, AH2, L, LL, DD2, AE, E, TT1, AS, UB3, B2": ("", "Basin codes LM, AB, AD, AC1, AH2, L, LL, DD2, AE, E, TT1, AS, UB3, B2"),
    "BD, BJ, 7C, BM, 36, 4E, BT, 5B/5C, CS": ("", "Basin codes BD, BJ, 7C, BM, 36, 4E, BT, 5B/5C, CS"),
    "ADC 1-2": ("ADC 1-2", ""), "PCC 1-2": ("PCC 1-2", ""), "PCC 1-3": ("PCC 1-3", ""),
    "Big Dry Res...": ("BDR", "Big Dry Creek Reservoir"), "DI": ("DI", ""), "EK": ("EK", ""), "DG": ("DG", ""),
    "AK": ("AK", ""), "AH2": ("AH2", ""), "EG": ("EG", ""), "DN": ("DN", ""), "DH1": ("DH1", ""),
    "FCR-6060": ("FCR", "Fancher Creek Reservoir"), "BDR Basin/Channel ": ("BDR", ""),
    "BDD Basin/Channel": ("BDD", "Big Dry Creek Diversion Channel"), "LDC Basin/Channel": ("LDC", ""),
    "PCB Detention Basin": ("PCB", ""), "PEB Basin/Channel": ("PEB", "Pup Creek Detention Basin"),
    "PCC Basin/Channel": ("PCC", "Pup Creek Channel"), "RCR Basin/Channel": ("RCR", "Redbank Creek Reservoir"),
    "RCB Basin/Channel": ("RCB", "Redbank Creek Detention Basin"), "Fancher Creek Basin": ("FCB", "Fancher Creek Detention Basin"),
    "Basin Channel Holland Creek": ("HCC", "Holland Creek Diversion Channel"), "BDC Basin Channel": ("BDC", "Big Dry Creek Channel"),
    "Basin DS": ("DS", ""), "DS": ("DS", ""), "Little Creek Weir": ("", "Little Creek Weir (as written)"),
    "Basin BY": ("BY", ""), "RCB Channel/Basin": ("RCB", "Redbank Creek Detention Basin"),
    "Alluvial/Retention Basin": ("ADB", "Alluvial Detention Basin (written as Alluvial/Retention Basin)"),
    "Basin/channel HCC": ("HCC", "Holland Creek Diversion Channel"), "DS Basin": ("DS", ""),
    "B.D.R.": ("BDR", "Big Dry Creek Reservoir"), "P.E.B.": ("PEB", "Pup Creek Detention Basin"),
    "FCC": ("FCC", ""), "FCC - truck day": ("FCC", ""), "ADB": ("ADB", "Alluvial Detention Basin"),
}

# product text -> (normalized product, active ingredient, kind)
PRODUCTS = [
    (r"aqua\s*master|aquamaster|aquatic glyphosate|glyphosate aquatic|a-?gly", "AquaMaster (aquatic glyphosate)", "glyphosate", "herbicide"),
    (r"roundup", "Roundup (as written)", "glyphosate", "herbicide"),
    (r"\bgly", "Glyphosate (product as written)", "glyphosate", "herbicide"),
    (r"garlon|aquatic triclopyr|triclopyr aquatic|a-?tri", "Garlon 3A (aquatic triclopyr)", "triclopyr", "herbicide"),
    (r"\btri", "Triclopyr (product as written)", "triclopyr", "herbicide"),
    (r"milestone|\bm&e|\bmeg|\bmeg\b", "Milestone", "aminopyralid", "herbicide"),
    (r"esplanade", "Esplanade 200 SC", "indaziflam", "herbicide"),
    (r"\bmethod\b", "Method", "aminocyclopyrachlor", "herbicide"),
    (r"activator|active 90|\ba90", "Activator 90", "", "adjuvant"),
    (r"dyne", "Dyne-Amic", "", "adjuvant"),
    (r"mso|methylated", "Methylated seed oil (MSO)", "", "adjuvant"),
    (r"no foam|nofoam", "No Foam A", "", "adjuvant"),
    (r"nonylphenol|\bnon\b|surfactant", "Nonylphenol surfactant (as written)", "", "adjuvant"),
    (r"\bdye\b", "Dye", "", "adjuvant"),
]
# Active ingredient for trade names is the ingredient named on that product's label, not a value written on the form.

UNIT = r"(gallons|gallon|gal|qts|qt|quarts|quart|onz|ounces|ounce|oz|fl oz|g)\b"
NUM = r"(\d+(?:\.\d+)?|\.\d+)"


def norm_unit(u):
    u = u.lower()
    if u.startswith("gal"): return "gal"
    if u.startswith("q"): return "qt"
    if u in ("onz", "oz", "ounce", "ounces", "fl oz"): return "oz"
    if u == "g": return "g (as written)"
    return u



PROD_TOKENS = [
    (r"aqua\s*master|\bam\b", "AquaMaster (aquatic glyphosate)"),
    (r"roundup(?: custom| uppro)?", "Roundup (as written)"),
    (r"aquatic glyphosate|glyphosate aquatic|a-?glyphosate|a-gly|\bgly(?:phosate)?\b", "GLY"),
    (r"garlon(?: 3a)?|\bg3a\b", "Garlon 3A (aquatic triclopyr)"),
    (r"aquatic triclopyr|triclopyr aquatic|a-?triclopyr|a-tri|\btri(?:clopyr)?\b", "TRI"),
    (r"milestone", "Milestone"),
    (r"esplanade(?: 200 ?sc| sc ?200| sc200)?", "Esplanade 200 SC"),
    (r"\bmethod\b", "Method"),
    (r"activ(?:ator|e)(?: 90)?|\ba90\b", "Activator 90"),
    (r"dyne-?amic", "Dyne-Amic"),
    (r"\bmso(?: gold)?\b|methylated seed oil", "Methylated seed oil (MSO)"),
    (r"no ?foam(?: a)?", "No Foam A"),
    (r"nonylphenol(?: surfactant)?|\bnon\b|surfactant", "Nonylphenol surfactant (as written)"),
    (r"\bdye\b", "Dye"),
]
INFO = {
    "AquaMaster (aquatic glyphosate)": ("glyphosate", "herbicide"),
    "Roundup (as written)": ("glyphosate", "herbicide"),
    "Glyphosate (product as written)": ("glyphosate", "herbicide"),
    "Garlon 3A (aquatic triclopyr)": ("triclopyr", "herbicide"),
    "Triclopyr (product as written)": ("triclopyr", "herbicide"),
    "Milestone": ("aminopyralid", "herbicide"),
    "Esplanade 200 SC": ("indaziflam", "herbicide"),
    "Method": ("aminocyclopyrachlor", "herbicide"),
    "Activator 90": ("", "adjuvant"),
    "Dyne-Amic": ("", "adjuvant"),
    "Methylated seed oil (MSO)": ("", "adjuvant"),
    "No Foam A": ("", "adjuvant"),
    "Nonylphenol surfactant (as written)": ("", "adjuvant"),
    "Dye": ("", "adjuvant"),
}
AMT_RE = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?|\.\d+)(?![\w.]*[a-z])\s*(fl\.? ?oz|gallons|gallon|gal|qts|qt|quarts|quart|onz|ounces|ounce|oz|g)?\b", re.I)


def resolve(tok, chem_low):
    if tok == "GLY":
        if "aquatic glyphosate" in chem_low or "glyphosate aquatic" in chem_low or "a-glyphosate" in chem_low or "aquamaster" in chem_low.replace(" ", ""):
            if "glyphosate" in chem_low and not re.search(r"aquatic glyphosate|glyphosate aquatic", chem_low) and "aquamaster" not in chem_low.replace(" ", ""):
                return "Glyphosate (product as written)"
            return "AquaMaster (aquatic glyphosate)"
        return "Glyphosate (product as written)"
    if tok == "TRI":
        if re.search(r"aquatic triclopyr|triclopyr aquatic|a-triclopyr", chem_low) or "garlon" in chem_low:
            if "triclopyr" in chem_low and not re.search(r"aquatic triclopyr|triclopyr aquatic", chem_low) and "garlon" not in chem_low:
                return "Triclopyr (product as written)"
            return "Garlon 3A (aquatic triclopyr)"
        return "Triclopyr (product as written)"
    return tok


def find_tokens(text):
    t = text.lower()
    hits = []
    taken = []
    for pat, name in PROD_TOKENS:
        for m in re.finditer(pat, t):
            if any(m.start() < b and a < m.end() for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            hits.append((m.start(), m.end(), name))
    hits.sort()
    return hits


def basis_of(seg, end):
    tail = seg[end:end + 30].lower()
    if re.match(r"\s*(/|per)\s*(acre|ac\b)", tail): return "rate per acre"
    if re.match(r"\s*(/|per|for every|for|every)?\s*(every\s*)?100", tail): return "rate per 100 gal water"
    if re.match(r"\s*\(?\s*per acre", tail): return "rate per acre"
    return "as written (total or rate not stated)"


def parse_quantity(quantity, chemicals):
    """Return dict product -> (amount, unit, basis, text). Products come from chemicals + quantity."""
    chem_low = (chemicals + " " + quantity).lower()
    q = quantity
    result = OrderedDict()
    products = []
    for _, _, tok in find_tokens(chemicals + " ; " + quantity):
        n = resolve(tok, chem_low)
        if n not in products: products.append(n)
    for n in products:
        result[n] = ("", "", "", "")
    if "Roundup (as written)" in products and "Glyphosate (product as written)" in products and "uppro" in chem_low:
        products.remove("Roundup (as written)"); del result["Roundup (as written)"]
    if "Roundup (as written)" in products and "AquaMaster (aquatic glyphosate)" in products and "uppro" in chem_low:
        products.remove("Roundup (as written)"); del result["Roundup (as written)"]
    if not q or q.startswith("(blank") or q == "(n/a)" or "(no numbers)" in q:
        # rates may be written on the chemicals line (page 37)
        q = chemicals if re.search(r"\d+\s*(qt|oz|gal)", chemicals, re.I) else ""
        if not q: return result
    combined = "combined" in q.lower()
    segments = [x.strip() for x in re.split(r";", q) if x.strip()]
    for seg in segments:
        low = seg.lower()
        if "tank used" in low or "total mix" in low: continue
        if combined:
            continue
        # "all chemicals 2 qts/acre"
        if re.match(r"(aquatic mix |terrestrial mix )?all chemicals", low):
            m = AMT_RE.search(seg)
            if m:
                for n in products:
                    if not result[n][0]:
                        result[n] = (m.group(1), norm_unit(m.group(2) or ""), basis_of(seg, m.end()), seg)
            continue
        pieces = [x.strip() for x in re.split(r",| - ", seg) if x.strip()]
        carried = None
        parsed = []
        for pc in pieces:
            toks = [resolve(t[2], chem_low) for t in find_tokens(pc)]
            # amount: first number that is not a product strength (5.4, 54, 3A, 90, 200)
            body = pc
            body = re.sub(r"(triclopyr|tri)\s*3\b(?![.])", lambda m: m.group(1), body, flags=re.I)
            for pat, _ in PROD_TOKENS:
                body = re.sub(pat, lambda m: " " * len(m.group(0)), body, flags=re.I)
            body = re.sub(r"(triclopyr|tri)\s*3\b(?![.])", lambda m: m.group(1), body, flags=re.I)
            body = re.sub(r"\b(5\.4|54|200|3a)\b", " ", body, flags=re.I)
            m = AMT_RE.search(body)
            amt = None
            if m and not re.match(r"\s*%", body[m.end():]):
                amt = (m.group(1), norm_unit(m.group(2) or ""), basis_of(body, m.end()), pc)
            parsed.append((toks, amt, pc))
        # a piece with products but no amount takes the amount of the next piece ("glyphosate & triclopyr 64 oz/acre")
        for i, (toks, amt, pc) in enumerate(parsed):
            if toks and not amt:
                for j in range(i + 1, len(parsed)):
                    if parsed[j][1]:
                        amt = parsed[j][1]; break
            if toks and amt:
                for n in toks:
                    if n in result and not result[n][0]:
                        result[n] = amt
            elif not toks and amt and i > 0:
                pass
    return result



def parse_dates(s):
    s = s.strip()
    if not s or s == "(blank)": return "", "", ""
    parts = [p.strip() for p in re.split(r"[,/]", s) if p.strip()]
    if not all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", p) for p in parts): return "", "", s
    return min(parts), max(parts), "; ".join(parts)


def parse_area_parts(text):
    """Split an acreage field into parts. Returns list of dicts and a flag list."""
    t = text.strip()
    flags = []
    if not t or t in ("(blank)", "(n/a)"):
        return [], ["acreage blank"]
    chunks = [c.strip() for c in t.split(";") if c.strip()]
    parts = []
    for c in chunks:
        low = c.lower()
        nums = re.findall(NUM, c)
        p = {"part_as_written": c, "acres": "", "method": "", "setting": "", "mix_as_written": ""}
        if "worth" in low or "$" in low:
            flags.append("area written as 'worth', not counted as acres: " + c)
            parts.append(p); continue
        if not nums:
            flags.append("no acreage number: " + c); parts.append(p); continue
        val = nums[0]
        if "=" in low:
            val = nums[-1]
            flags.append("area text partly struck out: " + c)
        p["acres"] = val
        if "hand" in low and "boom" in low: p["method"] = "boom and hand"
        elif "hand" in low: p["method"] = "hand"
        elif "boom" in low: p["method"] = "boom"
        if re.search(r"non-?aquatic|none aquatic", low): p["setting"] = "non-aquatic"
        elif "aquatic" in low: p["setting"] = "aquatic"
        elif "terrestrial" in low: p["setting"] = "terrestrial"
        m = re.search(r"\bof\s+(.*)$|\(([^)]*mix[^)]*)\)|acres\s+([A-Za-z].*)$", c)
        if m:
            mix = next((g for g in m.groups() if g), "").strip()
            if mix and not re.fullmatch(r"(aquatic|non-aquatic|terrestrial)?\s*(boom|hand)?\s*(spray(ed)?)?", mix, re.I):
                p["mix_as_written"] = mix
        parts.append(p)
    return parts, flags


# Pages that look like a second report of a job already on another page. Kept as rows, not counted.
POSSIBLE_DUP = {
    41: "possible duplicate of page 39: same 21.89 acres, same products and dates, work order 6735",
    212: "possible duplicate of page 197: same facility DS, same work order 5550, same 0.64 acres",
    211: "possible duplicate of page 200: same facility LDC, same work order 5549, same 0.66 + 0.002 acres",
    213: "possible duplicate of page 198: same facility FCB, same work order 5538, same 9.24 + 0.43 + 2.41 acres",
    193: "possible duplicate of page 185: same facility DS, same work order 5868, same 3.53 acres and date",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def clean_flags(s):
    s = s.replace("site qualifier omitted (possible name)", "site qualifier omitted")
    s = s.replace("quantity line only repeats names", "quantity line only repeats product names")
    s = s.replace("one chemical name crossed out", "one product crossed out")
    return s.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=None)
    ap.add_argument("--out", default=DEFAULT_OUT)
    a = ap.parse_args()
    out = a.out
    os.makedirs(out, exist_ok=True)

    rows = []
    with open(os.path.join(out, TRANSCRIPTION), encoding="utf-8") as f:
        rd = csv.DictReader(f, delimiter="|")
        for r in rd:
            rows.append(r)
    assert len(rows) == 237, len(rows)

    apps, parts_out, prods_out = [], [], []
    dup_of = {}
    for r in rows:
        m = re.search(r"duplicate copy of page (\d+)", r["flags"])
        if m: dup_of[int(r["page"])] = int(m.group(1))

    basin_rows = []
    for r in rows:
        page = int(r["page"])
        if r["form"] == "TABLE":
            for unit, body in (("Unit B", "BC 0.30, BL 0.79, BT 2.13, DE 2.63, DP 0.45, PP 0.96, 2D 0.69, 3A 1.05, 4B 0.32, 4C 0.50, 4E 1.72, 5B/5C 0.79, 7H 0.44"),
                               ("Unit A", "AC 0.42, AH2 1.21, AK 0.60, AN 0.81, CI 0.04, CX 1.32, DH2 0.08, DK 2.66, DN 1.89, EF 0.63, EJ 0.03, II1 0.29, II3 0.44, OO 0.55")):
                for item in body.split(", "):
                    code, ac = item.rsplit(" ", 1)
                    basin_rows.append({"source_page": page, "unit": unit, "basin_code": code, "acres": ac,
                                       "method_as_written": "aquatic hand spray", "confidence": "medium"})
            continue

        fac_raw = r["facility"].strip()
        code, name = FACILITIES.get(fac_raw, ("", fac_raw))
        d0, d1, dall = parse_dates(r["dates"])
        parts, aflags = parse_area_parts(r["acres"])
        acres_vals = [float(p["acres"]) for p in parts if p["acres"]]
        acres_total = round(sum(acres_vals), 3) if acres_vals else ""
        if r["form"] == "AQUATIC":
            m = re.match(NUM, r["acres"])
            acres_total = m.group(1) if m else ""
            parts = []
        flags = [clean_flags(r["flags"])] if r["flags"].strip() else []
        flags += aflags
        if not d0: flags.append("date blank or unreadable")
        wo = re.search(r"(?:WO|file no) (\d+)", r["flags"])
        agree = re.search(r"agreement ([\d-]+)", r["flags"])
        method = r["method"].strip()
        if method in ("(blank)", "(n/a)"): method = ""; flags.append("method blank")
        if method == "method not circled": method = ""

        chem = r["chemicals"].strip()
        qres = parse_quantity(r["quantity"].strip(), chem)
        plist = [(n,) + INFO[n] for n in qres]
        is_dup = page in dup_of
        rec_id = "fmfcd-p%03d" % page
        status = "duplicate copy" if is_dup else "record"
        if r["form"] == "AQUATIC" and acres_total in ("0", "0.0"):
            status = "no application (water body dry, all values 0)"
        if page in POSSIBLE_DUP:
            status = "possible duplicate"
            flags.append(POSSIBLE_DUP[page])
        apps.append(OrderedDict(
            record_id=rec_id, source_page=page, document_type=DOC_TYPE[r["form"]], record_status=status,
            duplicate_of_page=dup_of.get(page, ""),
            facility_as_written=fac_raw, facility_code=code, facility_name=name,
            treatment_type="vegetation control" if r["treatment"].startswith(("veg", "aquatic veg")) else r["treatment"],
            aquatic_log="yes" if r["form"] == "AQUATIC" else "",
            date_start=d0, date_end=d1, dates_as_written=dall,
            acres_total=acres_total, acres_as_written=r["acres"].strip(),
            method_as_written=method,
            products_as_written=chem if chem != "(n/a)" else "",
            quantity_as_written=r["quantity"].strip() if r["quantity"].strip() != "(n/a)" else "",
            work_order_or_file_no=wo.group(1) if wo else "",
            agreement_no_as_written=agree.group(1) if agree else "",
            epa_reg_no="",
            flags="; ".join(f for f in flags if f),
            confidence="medium",
        ))
        for i, p in enumerate(parts, 1):
            parts_out.append(OrderedDict(record_id=rec_id, source_page=page, part_no=i, record_status=status, **p))
        for pname, ai, kind in plist:
            amt, unit, basis, txt = qres[pname]
            if "combined" in r["quantity"].lower() and kind == "herbicide":
                basis = "combined total for the herbicides, not split by product"
            prods_out.append(OrderedDict(
                record_id=rec_id, source_page=page, record_status=status, product=pname,
                active_ingredient=ai, active_ingredient_basis=("product label" if ai else ""), kind=kind,
                amount=amt, unit=unit, amount_basis=basis, amount_text_as_written=txt,
                epa_reg_no="", confidence="medium"))

    def wcsv(fn, rows_, cols=None):
        cols = cols or list(rows_[0].keys())
        with open(os.path.join(out, fn), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader(); w.writerows(rows_)

    wcsv("fmfcd-herbicide-applications.csv", apps)
    wcsv("fmfcd-herbicide-area-parts.csv", parts_out)
    wcsv("fmfcd-herbicide-products.csv", prods_out)
    wcsv("fmfcd-herbicide-basin-table.csv", basin_rows)

    man = []
    for fn, pages, digest, desc in SOURCES:
        if a.src:
            p = os.path.join(a.src, fn)
            if os.path.exists(p):
                assert sha256(p) == digest, fn
        man.append({"source_file": fn, "pages": pages, "sha256": digest, "content": desc, "held": "outside git"})
    wcsv("fmfcd-herbicide-file-manifest.csv", man)

    counted = [x for x in apps if x["record_status"] == "record"]
    status_by_page = {str(x["source_page"]): x["record_status"] for x in apps}
    for p_ in parts_out: p_["record_status"] = status_by_page[str(p_["source_page"])]
    for p_ in prods_out: p_["record_status"] = status_by_page[str(p_["source_page"])]
    dates = sorted(x["date_start"] for x in counted if x["date_start"])
    by_year = Counter((x["date_start"][:4] if x["date_start"] else "blank") for x in counted)
    acres = round(sum(float(x["acres_total"]) for x in counted if x["acres_total"] != ""), 3)
    pc = Counter(p["product"] for p in prods_out if p["record_status"] == "record")
    totals = {}
    for p in prods_out:
        if p["record_status"] == "record" and p["amount"] and p["amount_basis"].startswith("as written"):
            k = (p["product"], p["unit"])
            totals[k] = round(totals.get(k, 0) + float(p["amount"]), 3)
    summary = OrderedDict(
        source="Fresno Metropolitan Flood Control District first rolling production, received 2026-12-23",
        pages=237,
        page_types=dict(Counter(DOC_TYPE[r["form"]] for r in rows)),
        application_rows=len(apps),
        records_counted=len(counted),
        duplicate_copies=sum(1 for x in apps if x["record_status"] == "duplicate copy"),
        possible_duplicates=sum(1 for x in apps if x["record_status"] == "possible duplicate"),
        acres_sum_including_possible_duplicates=round(sum(float(x["acres_total"]) for x in apps if x["record_status"] in ("record", "possible duplicate") and x["acres_total"] != ""), 3),
        zero_value_aquatic_logs=sum(1 for x in apps if x["record_status"].startswith("no application")),
        date_min=dates[0] if dates else "", date_max=dates[-1] if dates else "",
        records_by_start_year=dict(sorted(by_year.items())),
        acres_sum_counted_records=acres,
        records_without_acres=sum(1 for x in counted if x["acres_total"] == ""),
        product_rows=len(prods_out),
        product_counts_counted_records=dict(pc.most_common()),
        product_amounts_as_written_summed_by_unit={f"{k[0]} ({k[1] or 'unit not written'})": v for k, v in sorted(totals.items())},
        basin_table_rows=len(basin_rows),
        loaded=False,
        confidence="medium (handwritten scanned forms read from page images)",
    )
    with open(os.path.join(out, "normalize_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2); f.write("\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
