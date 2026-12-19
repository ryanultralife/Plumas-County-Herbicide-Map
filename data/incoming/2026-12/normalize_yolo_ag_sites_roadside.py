#!/usr/bin/env python3
"""Yolo County Department of Agriculture: restricted-material permit conditions (request item 2,
2020-2026) and the county roadside spray program records (2020-2022).

Deliveries (kept off-repo), both received 2026-12-18:
  item 2 (permit conditions search results, permit type RMP):
    Request_Item_2_2020_2021.xlsx, Request_Item_2_2022_2023.xlsx, Request_Item_2_2024_2026.xlsx
  roadside spray program:
    MSPUR_SprayProgram.xlsx                      monthly summary results for permit 570000A
    Right of Way Pesticide Use 2020-2022.xlsx    monthly right-of-way use with district splits
    2020/2021/2022 PUR Spray Program.pdf         scanned monthly summary PUR forms (DPR-PML-060)
    Yolo District Spray Map.pdf                  scanned district map (reference only)

Item 2 is a permit-conditions export: one row per permit version and condition. It has no site,
section or location columns. Agent names, mailing and physical addresses, phones, fax and email are
dropped. Operator names that are individuals (or family trusts) are written as
"Private individual (withheld)" / "Private landowner (withheld)". Where a permit carries both a
personal name and a business name in different years, the personal-name rows are withheld too.
The Search Criteria sheets (they name the county export user) are not read into any output.

The roadside files are monthly summaries for the county's own right-of-way permit. The scanned
PUR forms were rotated and read from the page images; the transcription is embedded below.
The district split in the right-of-way workbook is the only location: district numbers 1-6 as
drawn on the district map. No coordinates are added.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_yolo_ag_sites_roadside.py <item2 folder> <roadside folder>
"""
import csv, hashlib, io, json, os, re, subprocess, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import CONTACT, read_sheet, clean, STREET

COUNTY, COUNTY_CD = "Yolo", "57"
OUT = os.path.join(HERE, "yolo-ag")
ROSTER_OUT = os.path.join(HERE, "yolo-rmp-permit-conditions-roster-2020-2026.csv")

ITEM2 = ["Request_Item_2_2020_2021.xlsx", "Request_Item_2_2022_2023.xlsx", "Request_Item_2_2024_2026.xlsx"]
MSPUR = "MSPUR_SprayProgram.xlsx"
ROW = "Right of Way Pesticide Use 2020-2022.xlsx"
PDFS = {2020: "2020 PUR Spray Program.pdf", 2021: "2021 PUR Spray Program.pdf", 2022: "2022 PUR Spray Program.pdf"}
MAP = "Yolo District Spray Map.pdf"

INDIV = "Private individual (withheld)"
LAND = "Private landowner (withheld)"

# Permits whose operator is a person (or people). Reviewed by inspection of all 619 permits.
INDIVIDUAL_PERMITS = set("""
0401624 0402558 0600102 0600105 0600174 0600221 0600820 0601601 311675 3904548 3909116 4800055
4800305 4800541 4800544 4800578 4800713 4800961 5100335 5100405 5100782 5101295 5104035 5104580
5104587 570001A 570022A 570023A 570030A 570035A 570040A 570042A 570046A 570073A 570075A 570077A
570078A 570088A 570094A 570102A 570103A 570108A 570113A 570117A 570124A 570140A 570151A 570153A
570157A 570174A 570197A 570198A 570200A 570204A 570216A 570234A 570236A 570241A 570247A 570254A
570258A 570264A 570265A 570269A 570271A 570272A 570285A 570286A 570301A 570320A 570322A 570324A
570328A 570330A 570360A 570372A 570379A 570380A 570395A 570414A 570435A 570439A 570444A 570447A
570463A 570484A 570486A 570510A 570513A 570523A 570533A 570544A 570552A 570566A 570579A 570602A
570614A 570623A 570641A 570651A 570654A 570656A 570657A 570664A 570670A 570685A 570701A 570730A
570742A 570745A 570763A 570782A 570784A 570786A 570788A 570799A 570800A 570801A 570810A 570812A
570906A 570940A 570967A 570972A 571008A 571015A 571024A 571093A 571099A 571107A 571108A 571116A
571117A 571123A 571135A 571142A 571148A 571180A 571200A 571209A 571216A 571264A 571404A 571407A
571409A 571410A 571414A 571501 571510A 571522A 571539A 571586A 571587A 571588A 571591A 571594A
571607A 571608A 571624 571639A 571643A 571650A 571659A 571662A 571663A 571671A 571672A 571674A
571675A 571692A 571704A 571712A 571713A 571721A 571727A 571731A 571734A 571735A 571746A 571747A
571756A 571784A 571787A 571789A 571820A 571821A 571827A 571834A 571848A 571852A 571889A
""".split())
# Permits held by a family trust (treated as private landowners).
TRUST_PERMITS = {"570452A", "570716A"}
# Permits that carry a personal name in some years and a business name in others: the personal-name
# rows are withheld, the business name is kept (and used for the roster). Detected at run time: a kept
# permit with both kinds of name.
MIXED_PERMITS = set()
# Business names that are a street address are never written (detected with the shared street pattern).

BUSINESS_WORDS = re.compile(
    r"\b(RANCH\w*|FARMS?|FARMING|VINEYARDS?|INC|LLC|L\.?P|CORP\w*|CO|COMPANY|LTD|LIMITED|BROS|BROTHERS|"
    r"ENT\w*|PARTNERSHIP|GP|ORCHARDS?|DIST\w*|COUNTY|CITY|STATE|DEPT|DEPARTMENT|UCD\w*|SCHOOL|AG|SEEDS?|"
    r"NURS\w*|SERVICES?|MANAGEMENT|PROPERTIES|INVESTMENT|PRODUCTS?|PRODUCERS|MILLING|LANDSCAPING|PEST|"
    r"CONTROL|GOLF|CLUB|CEMETERY|RESORT|CASINO|FFA|LIVESTOCK|DAIRY|WHSE|WAREHOUSE|DRYERS|ELEVATOR|"
    r"AGGREGATES|RESEARCH|BIOSCIENCES|ORGANICS?|GARDENS|TRANSPLANTS|FUMIGATIONS|NATION|GROUP|OPERATIONS|"
    r"ESTATES?|CATTLE|ACRES|HOLLOW|RICE|NUTS?|ALMONDS|OLIVES|GRAIN|CO-OP|AGRONOMIC|INTEGRATED|IPM|TERMITE|VINE|"
    r"SOLUTIONS|AREA|RESERVE|FOREST|PASTURES|CONSULTING|WILDLANDS|SONS?|SON'S|JOINT|VENTURE|AGRIBUSINESS|"
    r"LAND|ENTERPRISES|PARTNERS|KIWI|FRIESIANS|POLLINATION|BIO|AMERICAS|INT|HARVEST|FEEDLOT|GLOBAL|"
    r"CAPITAL|ROYAL|PIRMI|WEST|INTERNATIONAL|SUN|GROWN|HAYKINGDOM|BULLERO|SOSTENA|RIVIANA|INHARVEST|"
    r"ECOLAB|AGROTECH|AGROGENE|SEEDTEC|TRUGREEN|USAGRISEEDS|OLICA|WYGOLD|TOURANGELLE|NOVA-AGRI|"
    r"TRANQUILITY|PAMUNKEY|DAVIS|HULLING|SHELLING|DUNNIGAN|HILLS|GIBSON|KFI|K F I|DEL)\b", re.I)

# Scanned monthly summary PUR forms (DPR-PML-060), read from the rotated page images.
# file year, page, month/year of use, product, EPA reg no as written, quantity, unit, code, site
PUR_FORM_ROWS = [
    (2020, 1, "2020-04", "Accord-XRT", "62719-517-ZC", "120", "QT", "40", "Right-of-Way"),
    (2020, 1, "2020-04", "MSO Concentrate", "34704-50067-AA", "20", "QT", "40", "Right-of-Way"),
    (2020, 1, "2020-04", "Reign", "34704-50045", "180", "QT", "40", "Right-of-Way"),
    (2020, 2, "2020-05", "Accord-XRT", "62719-517-ZC", "120", "QT", "40", "Right-of-Way"),
    (2020, 2, "2020-05", "MSO Concentrate", "34704-50067-AA", "20", "QT", "40", "Right-of-Way"),
    (2020, 3, "2020-06", "Accord-XRT", "62719-517-ZC", "340", "QT", "40", "Right-of-Way"),
    (2020, 3, "2020-06", "Reign", "34704-50045", "100", "QT", "40", "Right-of-Way"),
    (2020, 4, "2020-07", "Accord-XRT", "62719-517-ZC", "300", "QT", "40", "Right-of-Way"),
    (2020, 4, "2020-07", "Reign", "34704-50045-AA", "160", "QT", "40", "Right-of-Way"),
    (2020, 5, "2020-08", "Accord-XRT", "62719-517-ZC", "200", "QT", "40", "Right-of-Way"),
    (2020, 5, "2020-08", "Lifeline", "70506-310-AA", "120", "QT", "40", "Right-of-Way"),
    (2020, 5, "2020-08", "Reign", "34704-50045-AA", "120", "QT", "40", "Right-of-Way"),
    (2020, 6, "2020-09", "Lifeline", "70506-310-AA", "40", "QT", "40", "Right-of-Way"),
    (2020, 6, "2020-09", "Reign", "34704-50045-AA", "40", "QT", "40", "Right-of-Way"),
    (2020, 7, "2020-10", "Lifeline", "70506-310-AA", "120", "QT", "40", "Right-of-Way"),
    (2020, 7, "2020-10", "Reign", "34704-50045-AA", "80", "QT", "40", "Right-of-Way"),
    (2021, 1, "2021-01", "Choice", "34704-50027-AA", "80", "QT", "40", "Right-of-Way"),
    (2021, 1, "2021-01", "Reign", "34704-50045-AA", "140", "QT", "40", "Right-of-Way"),
    (2021, 1, "2021-01", "Garlon 4-Ultra", "62719-527-AA", "360", "QT", "40", "Right-of-Way"),
    (2021, 1, "2021-01", "Matrix SG Herbicide", "352-768-AA", "2400", "OZ", "40", "Right-of-Way"),
    (2021, 2, "2021-02", "Choice", "34704-50027-AA", "60", "QT", "40", "Right-of-Way"),
    (2021, 2, "2021-02", "Reign", "34704-50045-AA", "160", "QT", "40", "Right-of-Way"),
    (2021, 2, "2021-02", "Element 4", "62719-40", "240", "QT", "40", "Right-of-Way"),
    (2021, 2, "2021-02", "Matrix SG Herbicide", "352-768-AA", "1440", "OZ", "40", "Right-of-Way"),
    (2021, 2, "2021-02", "Transline", "62719-259", "20", "QT", "40", "Right-of-Way"),
    (2021, 3, "2021-03", "Lifeline Herbicide", "70506-310-AA", "200", "QT", "40", "Right-of-Way"),
    (2021, 3, "2021-03", "Reign", "34704-50045", "180", "QT", "40", "Right-of-Way"),
    (2021, 4, "2021-04", "Accord-XRT", "62719-517-ZC", "200", "QT", "40", "Right-of-Way"),
    (2021, 4, "2021-04", "Reign", "34704-50045", "60", "QT", "40", "Right-of-Way"),
    (2021, 5, "2021-09", "Lifeline Herbicide", "70506-310-AA", "120", "QT", "40", "Right-of-Way"),
    (2021, 5, "2021-09", "Reign", "34704-50045", "20", "QT", "40", "Right-of-Way"),
    (2022, 1, "2022-01", "Accord-XRT II", "62719-556", "320", "QT", "40", "Right-of-Way"),
    (2022, 1, "2022-01", "Reign", "34704-50045", "180", "QT", "40", "Right-of-Way"),
    (2022, 2, "2022-06", "Roundup Pro Concentrate", "524-529-ZA", "280", "QT", "40", "Right-of-Way"),
    (2022, 2, "2022-06", "Reign", "34704-50045", "100", "QT", "40", "Right-of-Way"),
]

FORMER_PERSON = re.compile(r"\s*\(\s*FORMER\s+[A-Z][A-Z .'-]*\)", re.I)

UNIT_WORD = {"QUARTS": "QT", "QUART": "QT", "OZ": "OZ", "OUNCE": "OZ", "GALLONS": "GA", "GALLON": "GA"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_pages(path):
    info = subprocess.run(["pdfinfo", path], capture_output=True, text=True, check=True).stdout
    n = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    t = 0
    for p in range(1, n + 1):
        txt = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), path, "-"],
                             capture_output=True, text=True, check=True).stdout
        if len(re.sub(r"\s", "", txt)) > 20:
            t += 1
    return n, t


def write_csv(path, cols, rows):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def dump_json(path, obj):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def reg2(s):
    return "-".join((s or "").strip().upper().split("-")[:2])


def num(v):
    try:
        f = float(v)
        return int(f) if f == int(f) else f
    except (TypeError, ValueError):
        return None


def parse_district(raw):
    """'4(120), 5(240), 6(120)' -> [(4, 120), (5, 240), (6, 120)]; '5' -> [(5, None)]."""
    raw = clean(raw)
    if not raw:
        return []
    out = []
    # one cell (2021-02 Matrix SG) separates two districts with a missing comma: "4(240)5(360)"
    raw = re.sub(r"\)\s*(?=\d)", "), ", raw)
    for part in [p.strip() for p in raw.split(",") if p.strip()]:
        m = re.fullmatch(r"(\d+)\s*(?:\((\d+(?:\.\d+)?)\))?", part)
        if not m:
            out.append((part, None))
        else:
            out.append((m.group(1), num(m.group(2)) if m.group(2) else None))
    return out


def scrub_cell(v, hits, col):
    from calagpermits_common import EMAIL, PHONE, STREET
    if not v:
        return v
    for name, rx in (("email", EMAIL), ("phone", PHONE), ("street", STREET)):
        if rx.search(v):
            hits[f"{col}:{name}"] += 1
            return ""
    return v


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    d_item2, d_road = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    for f in ITEM2:
        assert os.path.exists(os.path.join(d_item2, f)), f"missing {f}"
    for f in [MSPUR, ROW, MAP] + list(PDFS.values()):
        assert os.path.exists(os.path.join(d_road, f)), f"missing {f}"

    summary = {"county": COUNTY, "county_code": COUNTY_CD, "status": "prepared, not loaded", "loaded": False,
               "datasets": {}}

    # ---------------- item 2: permit conditions ----------------
    all_rows = []
    hdr0 = None
    per_file = {}
    for f in ITEM2:
        hdr, rows = read_sheet(os.path.join(d_item2, f), "PermitConditionsSearchResults")
        if hdr0 is None:
            hdr0 = hdr
        assert hdr == hdr0, f"{f}: header differs"
        per_file[f] = len(rows)
        for i, r in enumerate(rows, start=2):
            all_rows.append((f, i, r))
    ih = {h: i for i, h in enumerate(hdr0) if h}
    ops = collections.defaultdict(set)
    for f, i, r in all_rows:
        ops[r[ih["Permit Number"]].strip()].add(r[ih["Operator"]].strip())
    unknown = (INDIVIDUAL_PERMITS | TRUST_PERMITS) - set(ops)
    assert not unknown, f"listed permits not in delivery: {sorted(unknown)}"
    # guard: withheld permits should not carry a business word; kept permits should
    for pn, names in ops.items():
        if pn in INDIVIDUAL_PERMITS or pn in TRUST_PERMITS:
            biz = [n for n in names if BUSINESS_WORDS.search(n) and "TRUST" not in n.upper()]
            if biz:
                sys.exit(f"permit {pn} withheld but has business-looking name {biz}; review")
        else:
            biz = [n for n in names if BUSINESS_WORDS.search(n)]
            if not biz:
                sys.exit(f"permit {pn} kept but no business word in its names; review")
            if len(biz) < len(names):
                MIXED_PERMITS.add(pn)

    drop = set(CONTACT)
    keep = [h for h in hdr0 if h and h not in drop]
    out_cols = keep + ["source_file", "source_row"]
    hits = collections.Counter()
    withheld_rows = collections.Counter()
    out = []
    for f, i, r in all_rows:
        pn = r[ih["Permit Number"]].strip()
        vals = [r[hdr0.index(h)] for h in keep]
        oi = keep.index("Operator")
        name = vals[oi].strip()
        if pn in INDIVIDUAL_PERMITS:
            vals[oi] = INDIV; withheld_rows["individual"] += 1
        elif pn in TRUST_PERMITS:
            vals[oi] = LAND; withheld_rows["family_trust"] += 1
        elif pn in MIXED_PERMITS and not BUSINESS_WORDS.search(name):
            vals[oi] = INDIV; withheld_rows["individual_name_on_mixed_permit"] += 1
        elif STREET.search(name):
            vals[oi] = ""; withheld_rows["street_address_business_name"] += 1
        # a business name that carries a former operator's personal name in parentheses
        if FORMER_PERSON.search(vals[oi]):
            vals[oi] = FORMER_PERSON.sub("", vals[oi]).strip()
            withheld_rows["former_personal_name_in_business_name_removed"] += 1
        vals = [scrub_cell(v, hits, h) for v, h in zip(vals, keep)]
        out.append(vals + [f, i])
    item2_out = "yolo-rmp-permit-conditions-2020-2026.csv"
    write_csv(os.path.join(OUT, item2_out), out_cols, out)
    yrs = collections.Counter(str(r[ih["Permit Year"]]) for _, _, r in all_rows)
    summary["datasets"][item2_out] = {
        "source_files": per_file, "rows_in": len(all_rows), "rows_out": len(out),
        "columns_dropped": [h for h in hdr0 if h and h in drop],
        "unnamed_empty_columns_not_written": sum(1 for h in hdr0 if not h),
        "columns_kept": keep, "scrubbed_cells": dict(hits),
        "operator_names_withheld_rows": dict(withheld_rows),
        "permits": len(ops), "by_permit_year": dict(sorted(yrs.items())),
        "permit_types": dict(collections.Counter(r[ih["Permit Type"]] for _, _, r in all_rows)),
        "has_site_or_location_columns": False,
        "classification": "permit_conditions_roster (restricted-material permit conditions; no sites, no use records)",
        "loadable_to_applications": False, "loaded": False,
    }

    # roster of business operators: latest permit year, latest version date; business name preferred
    best = {}
    for f, i, r in all_rows:
        pn = r[ih["Permit Number"]].strip()
        name = r[ih["Operator"]].strip()
        if pn in INDIVIDUAL_PERMITS or pn in TRUST_PERMITS:
            continue
        if pn in MIXED_PERMITS and not BUSINESS_WORDS.search(name):
            continue
        if STREET.search(name) or not name:
            continue
        name = FORMER_PERSON.sub("", name).strip()
        key = (int(r[ih["Permit Year"]] or 0), r[ih["Version Date"]], int(r[ih["Version"]] or 0))
        if pn not in best or key > best[pn][0]:
            best[pn] = (key, name.upper())
    roster = [[pn, best[pn][1], "RMP permit conditions operator", COUNTY, ""] for pn in sorted(best, key=lambda x: (len(x), x))]
    write_csv(ROSTER_OUT, ["operator_id", "name", "entity_type", "county", "agent"], roster)
    six = [p for p in best if len(p) == 6]
    old = {}
    oldp = os.path.join(HERE, "yolo-2020-2026.csv")
    if os.path.exists(oldp):
        with open(oldp, newline="", encoding="utf-8") as fh:
            old = {r["operator_id"]: r["name"] for r in csv.DictReader(fh)}
    summary["roster"] = {
        "file": os.path.basename(ROSTER_OUT), "permits": len(roster), "loaded": False,
        "permits_in_item2": len(ops),
        "withheld_individual_permits": len(INDIVIDUAL_PERMITS), "withheld_family_trust_permits": len(TRUST_PERMITS),
        "six_character_permits": len(six),
        "overlap_with_existing_yolo_monthly_summary_roster": len(set(best) & set(old)) if old else None,
        "existing_yolo_roster_permits": len(old) if old else None,
        "by_issuing_county_prefix": dict(collections.Counter(re.sub(r"[^0-9A-Z]", "", p.upper())[:2] for p in best).most_common()),
    }

    # ---------------- roadside ----------------
    # monthly summary export
    hdr, rows = read_sheet(os.path.join(d_road, MSPUR), "MonthySummaryResults")
    mh = {h: i for i, h in enumerate(hdr) if h}
    mdrop = ["License #", "License Type", "Operator"]
    mkeep = [h for h in hdr if h and h not in mdrop]
    msp = []
    for r in rows:
        msp.append([r[hdr.index(h)] for h in mkeep])
    mspur_out = "yolo-roadside-monthly-summary-2020-2021.csv"
    write_csv(os.path.join(OUT, mspur_out), mkeep, msp)
    mspur_keys = collections.defaultdict(list)
    for r in rows:
        m = r[mh["Month/Year"]][:7]
        mspur_keys[(m, reg2(r[mh["EPA Reg No"]]))].append((num(r[mh["Quantity Used"]]), UNIT_WORD.get(r[mh["Quantity Units"]].upper(), r[mh["Quantity Units"]])))
    summary["datasets"][mspur_out] = {
        "source_file": MSPUR, "source_sheet": "MonthySummaryResults", "rows_in": len(rows), "rows_out": len(msp),
        "columns_dropped": mdrop, "columns_kept": mkeep,
        "months": sorted({r[mh["Month/Year"]][:7] for r in rows}),
        "permits": sorted({r[mh["Permit #"]] for r in rows}),
        "has_location": False,
        "classification": "monthly_summary_pur_overlap (county monthly summary PUR lines; no location)",
        "loadable_to_applications": False, "loaded": False,
    }

    # right-of-way workbook with district splits
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(d_road, ROW), data_only=True)
    row_lines = []
    dist_rows = []
    row_counts = {}
    for sheet in ["2020", "2021", "2022"]:
        ws = wb[sheet]
        vals = list(ws.iter_rows(values_only=True))
        h = [clean(c) for c in vals[0]]
        n = 0
        for j, r in enumerate(vals[1:], start=2):
            if not any(c not in (None, "") for c in r):
                continue
            n += 1
            rec = {h[k]: r[k] for k in range(len(h))}
            month = clean(rec["DATE"])[:7]
            used = clean(rec["PRODUCT USED"])
            m = re.fullmatch(r"([\d.,]+)\s*([A-Za-z]+)", used)
            qty = num(m.group(1).replace(",", "")) if m else None
            unit = UNIT_WORD.get(m.group(2).upper(), m.group(2).upper()) if m else ""
            dparts = parse_district(rec["DISTRICT"])
            split_sum = sum(q for _, q in dparts if q is not None) if any(q is not None for _, q in dparts) else None
            line = [sheet, j, clean(rec["PERMIT NUMBER"]), clean(rec["AGENCY"]), month, clean(rec["DISTRICT"]),
                    "; ".join(d for d, _ in dparts), clean(rec["PRODUCT"]), clean(rec["EPA REGISTRATION #"]),
                    used, qty if qty is not None else "", unit,
                    "" if split_sum is None else split_sum,
                    "" if split_sum is None or qty is None else ("yes" if split_sum == qty else "no")]
            row_lines.append(line)
            for d, q in dparts:
                dist_rows.append([sheet, j, month, d, "" if q is None else q, unit if q is not None else "",
                                  clean(rec["PRODUCT"]), clean(rec["EPA REGISTRATION #"])])
        row_counts[sheet] = n
    wb.close()
    row_out = "yolo-roadside-right-of-way-2020-2022.csv"
    write_csv(os.path.join(OUT, row_out),
              ["source_sheet", "source_row", "permit_number", "agency", "month", "district_as_written", "districts",
               "product", "epa_reg_number", "product_used_as_written", "quantity", "unit",
               "district_split_sum", "district_split_sums_to_quantity"], row_lines)
    dist_out = "yolo-roadside-right-of-way-district-splits-2020-2022.csv"
    write_csv(os.path.join(OUT, dist_out),
              ["source_sheet", "source_row", "month", "district", "district_quantity", "unit", "product", "epa_reg_number"],
              dist_rows)
    summary["datasets"][row_out] = {
        "source_file": ROW, "rows_by_sheet": row_counts, "rows_out": len(row_lines),
        "district_split_rows_where_split_does_not_sum_to_quantity": sum(1 for l in row_lines if l[13] == "no"),
        "classification": "monthly_summary_pur_overlap (monthly right-of-way use; location is county spray district 1-6 only)",
        "loadable_to_applications": False, "loaded": False,
    }
    summary["datasets"][dist_out] = {"rows_out": len(dist_rows),
                                     "note": "one row per district named on a right-of-way line; district_quantity only where the cell gives one in parentheses"}

    # scanned PUR forms
    form_rows = []
    pages_info = {}
    for y, f in PDFS.items():
        pages_info[f] = pdf_pages(os.path.join(d_road, f))
    for (y, pg, m, prod, epa, q, u, code, site) in PUR_FORM_ROWS:
        form_rows.append([PDFS[y], pg, "570000A", m, prod, epa, q, u, "", code, site, "",
                          "manual transcription from rotated page image (scan; no text layer)", "high"])
    forms_out = "yolo-roadside-pur-forms-2020-2022.csv"
    write_csv(os.path.join(OUT, forms_out),
              ["source_file", "source_page", "permit_number", "month", "product", "epa_reg_number_as_written",
               "quantity", "unit", "number_of_applications", "code", "commodity_site", "acres_units_treated",
               "extraction_method", "confidence"], form_rows)
    summary["datasets"][forms_out] = {
        "source_files": {f: {"pages": p, "pages_with_text_layer": t} for f, (p, t) in pages_info.items()},
        "rows_out": len(form_rows), "months": sorted({r[3] for r in form_rows}),
        "classification": "monthly_summary_pur_overlap (monthly summary PUR forms; no location)",
        "loadable_to_applications": False, "loaded": False,
    }

    # cross-check the three roadside sources on (month, EPA reg base, quantity, unit)
    def keyset(lines):
        return collections.Counter(lines)
    row_keys = collections.Counter((l[4], reg2(l[8]), l[10], l[11]) for l in row_lines)
    msp_keys = collections.Counter((m, reg, q, u) for (m, reg), lst in mspur_keys.items() for q, u in lst)
    form_keys = collections.Counter((r[3], reg2(r[5]), num(r[6]), r[7]) for r in form_rows)
    cross = []
    allk = sorted(set(row_keys) | set(msp_keys) | set(form_keys))
    for k in allk:
        cross.append([k[0], k[1], k[2], k[3], row_keys.get(k, 0), msp_keys.get(k, 0), form_keys.get(k, 0)])
    cross_out = "yolo-roadside-source-crosscheck.csv"
    write_csv(os.path.join(OUT, cross_out),
              ["month", "epa_reg_base", "quantity", "unit", "right_of_way_workbook", "monthly_summary_export", "pur_form_pdf"], cross)
    # month coverage and mismatches by month/reg irrespective of quantity
    def mr(keys):
        d = collections.defaultdict(list)
        for (m, reg, q, u), c in keys.items():
            d[(m, reg)].append((q, u))
        return d
    R, M, F = mr(row_keys), mr(msp_keys), mr(form_keys)
    diffs = []
    for k in sorted(set(R) | set(M) | set(F)):
        vals = {"right_of_way_workbook": sorted(R.get(k, [])), "monthly_summary_export": sorted(M.get(k, [])),
                "pur_form_pdf": sorted(F.get(k, []))}
        present = {s: v for s, v in vals.items() if v}
        if len({json.dumps(v) for v in present.values()}) > 1:
            diffs.append({"month": k[0], "epa_reg_base": k[1], **{s: v for s, v in vals.items()}})
    summary["roadside_crosscheck"] = {
        "file": cross_out,
        "months_in_right_of_way_workbook": sorted({l[4] for l in row_lines}),
        "months_in_monthly_summary_export": sorted({r[mh["Month/Year"]][:7] for r in rows}),
        "months_in_pur_form_pdfs": sorted({r[3] for r in form_rows}),
        "month_product_groups_with_quantity_differences": diffs,
    }

    mp, mt = pdf_pages(os.path.join(d_road, MAP))
    summary["district_map"] = {"file": MAP, "pages": mp, "pages_with_text_layer": mt,
                               "content": "scanned county map titled 'Yolo District Map' with district numbers drawn on it; reference only, not digitized, no geometry derived",
                               "normalized_to": "none (reference)"}

    # manifest
    manifest = []
    for d, files in ((d_item2, ITEM2), (d_road, [MSPUR, ROW] + list(PDFS.values()) + [MAP])):
        for f in files:
            p = os.path.join(d, f)
            ext = f.rsplit(".", 1)[1].lower()
            if ext == "xlsx":
                wbx = openpyxl.load_workbook(p, read_only=True)
                por = "; ".join(f"{ws}: {wbx[ws].max_row} rows" for ws in wbx.sheetnames)
                wbx.close(); tl = ""
            else:
                pp, tt = pdf_pages(p)
                por = f"{pp} pages"; tl = "no (scanned)" if tt == 0 else f"{tt} pages"
            manifest.append([f, os.path.getsize(p), ext, por, tl, sha256(p),
                             "item 2: RMP permit conditions" if d == d_item2 else "roadside spray program"])
    write_csv(os.path.join(OUT, "yolo-ag-2026-12-18-file-manifest.csv"),
              ["file", "bytes", "type", "pages_or_rows", "text_layer", "sha256", "release"], manifest)

    prev = os.path.join(OUT, "normalize_summary.json")
    summary["loadable_to_applications"] = False
    dump_json(os.path.join(OUT, "normalize_summary_sites_roadside.json"), summary)
    print(json.dumps({"item2": summary["datasets"][item2_out], "roster": summary["roster"],
                      "crosscheck": summary["roadside_crosscheck"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
