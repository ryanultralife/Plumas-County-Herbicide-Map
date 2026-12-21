#!/usr/bin/env python3
"""Yolo County Department of Agriculture: permits, sites and commodities (request item 1) and
notices of intent (request item 3), 2020-2026.

Deliveries (kept off-repo), resent by email 2026-12-21 (first sent 2026-12-14):
  Request_Item_1.xlsx   PermitSiteCommSearchResults (+ Search Criteria)
  Request_Item_3.xlsx   NoticeOfIntent (+ Search Criteria)

Item 1 is the CalAgPermits "Permits, Sites, and Commodities" export: one row per permit version,
site and commodity, with the site's PLSS meridian, township, range and section. It lists permitted
sites, not applications.
Item 3 is the CalAgPermits notice-of-intent export: one row per product line on a notice of intent,
with site, PLSS location, proposed application date, product and planned quantity. Notices of intent
are planned applications, not use records. The office noted that item 3 "includes the full NOI",
so column T (Restricted: None / Cal / Fed / Both) is kept so restricted-material lines can be filtered.

Privacy:
  * Contact columns (agent name, mailing and physical addresses, phones, fax, email), free-text site
    descriptions (Location Narrative, Site Name, Site Location) and, for notices of intent,
    Environmental Changes (free text), applicator name/license/address, Submitted By and Entered By
    are dropped.
  * Operator names that are individuals are written as "Private individual (withheld)"; the two
    family-trust permits as "Private landowner (withheld)". Where a permit carries both a personal
    name and a business or agency name, only the personal-name rows are withheld.
  * The Search Criteria sheets (they name the county export user) are not read into any output.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_yolo_ag_items_1_3.py <raw folder>
"""
SUBMITTER_NAMES = set()
import csv, hashlib, io, json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import CONTACT, read_sheet, clean, STREET, EMAIL, PHONE

COUNTY, COUNTY_CD = "Yolo", "57"
OUT = os.path.join(HERE, "yolo-ag")
ROSTER_OUT = os.path.join(HERE, "yolo-permit-sites-noi-roster-2020-2026.csv")
ITEM1, SHEET1 = "Request_Item_1.xlsx", "PermitSiteCommSearchResults"
ITEM3, SHEET3 = "Request_Item_3.xlsx", "NoticeOfIntent"
ITEM1_OUT = "yolo-permit-site-commodity-2020-2026.csv"
ITEM3_OUT = "yolo-notices-of-intent-2020-2026.csv"

INDIV = "Private individual (withheld)"
LAND = "Private landowner (withheld)"

# Permits whose operator is a person (or people), as reviewed for request item 2
# (normalize_yolo_ag_sites_roadside.py).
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
TRUST_PERMITS = {"570452A", "570716A"}
# Further permits in items 1 and 3 whose operator is a person: every name on the permit is a personal
# name ("LAST, FIRST", or first and last name without a comma).
EXTRA_INDIVIDUAL_PERMITS = set("""
070000B 170118 4801380 5101849 5103012 570184A 570291A 570333A 570364A 570371A 570386A 570411A 570511A 570522A 570580A 570629A 570658A 570698A 570712A 570741A 570757A 570764A 570770A 570796A 570798A 570904A 570908A 570949A 570951A 570952A 570982A 570983A 570995A 571029A 571078A 571084A 571091A 571137A 571159A 571174A 571191A 571205A 571207A 571217A 571219A 571227A 571242A 571419A 571428A 571459A 571472A 571479A 571512A 571528A 571544A 571585A 571610A 571617A 571647A 571658A 571664 571665A 571667 571669A 571670A 571676A 571682A 571688A 571698A 571706 571708 571709A 571710A 571711A 571717A 571720A 571722A 571723A 571724A 571725A 571733A 571737A 571748A 571749A 571752A 571754A 571757A 571778A 571779A 571780A 571782A 571783A 571788A 571794A 571796A 571799A 571800A 571805A 571806A 571807A 571811A 571815A 571819A 571822A 571830A 571842A 571843A 571844A 571851A 571862A 571867A 571868A 571872A 571873A 571876A 571881A 571886A 571888A 571895A 571901A 571904A 571906A 571908A 571912A 571917A 571920A 571921A 571924A
""".split()) | {"571166A", "571861A"}   # DEL MAS / DEL TORO: personal names that contain the word DEL
# Permit 571809A carries a personal name on some rows and a federal agency name on others.
MIXED_EXTRA = {"571809A", "571414A"}   # 571414A: personal name 2020-2021, business name from 2022
# Business, agency and organisation permits whose names carry none of the business words above
# (reviewed by inspection).
ORG_PERMITS = set("""570037A 570164A 570268A 570341A 570353A 570696A 570777A 570811A 570827A 571247A
571405A 571434A 571440A 571441A 571466A 571469A 571491A 571546A 571569A 571570A 571603A 571625A
571635A 571640A 571680A 571701A 571768A 571774A 571775A 571785A 571808A 571809A 571817A 571825A
571887A 571903A 571914A 571928A 581010A""".split())
ORG_NAME = re.compile(r"^(USDA|UC[ -]|UCD|CALIFORNIA|CA |WOODLAND|CACHE CREEK|SIERRA NORTHERN|BAYER|CORTEVA|GINKGO|BIOLUMIC|WESTERVELT)", re.I)

BUSINESS_WORDS = re.compile(
    r"\b(RANCH\w*|FARMS?|FARMING|VINEYARDS?|INC|LLC|L\.?P|CORP\w*|CO|COMPANY|LTD|LIMITED|BROS|BROTHERS|"
    r"ENT\w*|AGRICULT\w*|SCIENCE|PARTNERSHIP|GP|ORCHARDS?|DIST\w*|COUNTY|CITY|STATE|DEPT|DEPARTMENT|UCD\w*|SCHOOL|AG|SEEDS?|"
    r"NURS\w*|SERVICES?|MANAGEMENT|PROPERTIES|INVESTMENT|PRODUCTS?|PRODUCERS|MILLING|LANDSCAPING|PEST|"
    r"CONTROL|GOLF|CLUB|CEMETERY|RESORT|CASINO|FFA|LIVESTOCK|DAIRY|WHSE|WAREHOUSE|DRYERS|ELEVATOR|"
    r"AGGREGATES|RESEARCH|BIOSCIENCES|ORGANICS?|GARDENS|TRANSPLANTS|FUMIGATIONS|NATION|GROUP|OPERATIONS|"
    r"ESTATES?|CATTLE|ACRES|HOLLOW|RICE|NUTS?|ALMONDS|OLIVES|GRAIN|CO-OP|AGRONOMIC|INTEGRATED|IPM|TERMITE|VINE|"
    r"SOLUTIONS|AREA|RESERVE|FOREST|PASTURES|CONSULTING|WILDLANDS|SONS?|SON'S|JOINT|VENTURE|AGRIBUSINESS|"
    r"LAND|ENTERPRISES|PARTNERS|KIWI|FRIESIANS|POLLINATION|BIO|AMERICAS|INT|HARVEST|FEEDLOT|GLOBAL|"
    r"CAPITAL|ROYAL|PIRMI|WEST|INTERNATIONAL|SUN|GROWN|HAYKINGDOM|BULLERO|SOSTENA|RIVIANA|INHARVEST|"
    r"ECOLAB|AGROTECH|AGROGENE|SEEDTEC|TRUGREEN|USAGRISEEDS|OLICA|WYGOLD|TOURANGELLE|NOVA-AGRI|"
    r"TRANQUILITY|PAMUNKEY|DAVIS|HULLING|SHELLING|DUNNIGAN|HILLS|GIBSON|KFI|K F I|DEL)\b", re.I)
# A permittee written as a personal name followed by the farm name: keep only the farm name.
PERSON_SLASH_FARM = re.compile(r"^[A-Z]+\s*,\s*[A-Z .'-]+\s*/\s*(?P<farm>.*\bFARM\w*.*)$", re.I)
FORMER_PERSON = re.compile(r"\s*\(\s*FORMER\s+[A-Z][A-Z .'-]*\)", re.I)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_csv(path, cols, rows):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def scrub_cell(v, hits, col):
    if not v:
        return v
    for name, rx in (("email", EMAIL), ("phone", PHONE), ("street", STREET)):
        if rx.search(v):
            hits[f"{col}:{name}"] += 1
            return ""
    return v


# Organisation names on otherwise business permits that carry none of the business words.
ORG_NAMES = {"N.T.R. GROWERS", "ALPINE ROADS", "TEN X TRUST", "INNER PLANT", "DPR TRAINING"}


def is_personal(name, pn=None):
    if name.strip().upper() in ORG_NAMES:
        return False
    if pn in ORG_PERMITS and ORG_NAME.search(name.strip()):
        return False
    if pn in ORG_PERMITS and "," not in name and not re.search(r"\b(FINE|JULIA)\b", name):
        return False
    return not BUSINESS_WORDS.search(name)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    p1, p3 = os.path.join(raw, ITEM1), os.path.join(raw, ITEM3)
    for p in (p1, p3):
        assert os.path.exists(p), f"missing {os.path.basename(p)}"

    hdr1, rows1 = read_sheet(p1, SHEET1)
    hdr3, rows3 = read_sheet(p3, SHEET3)
    ih1 = {h: i for i, h in enumerate(hdr1) if h}
    ih3 = {h: i for i, h in enumerate(hdr3) if h}

    # ---- classify permits across both files
    names = collections.defaultdict(set)
    for r in rows1:
        names[r[ih1["Permit Number"]].strip().upper()].add(r[ih1["Operator"]].strip())
    for r in rows3:
        names[r[ih3["Permit #"]].strip().upper()].add(r[ih3["Permitee"]].strip())
    indiv = (INDIVIDUAL_PERMITS | EXTRA_INDIVIDUAL_PERMITS) - MIXED_EXTRA
    unknown = ((EXTRA_INDIVIDUAL_PERMITS | MIXED_EXTRA) - set(names)) | (TRUST_PERMITS - set(names))
    assert not unknown, f"listed permits not in delivery: {sorted(unknown)}"
    mixed = set(MIXED_EXTRA)
    review = []
    for pn, ns_ in names.items():
        if pn in indiv or pn in TRUST_PERMITS:
            continue
        biz = [n for n in ns_ if not is_personal(n, pn)]
        if not biz:
            review.append((pn, sorted(ns_)))
        if len(biz) < len(ns_):
            mixed.add(pn)
    if review:
        sys.exit("kept permits with no business word; review: " + repr(sorted(review)))
    for pn in indiv:
        biz = [n for n in names[pn] if not is_personal(n, pn) and "TRUST" not in n.upper()]
        if biz and pn not in ("570949A", "571166A", "571861A"):
            sys.exit(f"permit {pn} withheld but has business-looking name {biz}; review")

    summary = {"county": COUNTY, "county_code": COUNTY_CD, "sources": {
        ITEM1: {"bytes": os.path.getsize(p1), "sha256": sha256(p1), "sheet": SHEET1, "rows": len(rows1)},
        ITEM3: {"bytes": os.path.getsize(p3), "sha256": sha256(p3), "sheet": SHEET3, "rows": len(rows3)},
    }, "datasets": {}}

    roster_rows = []   # (permit, name, year, order)
    global SUBMITTER_NAMES
    SUBMITTER_NAMES = {r[ih3["Submitted By"]].strip().lower() for r in rows3 if r[ih3["Submitted By"]].strip() and "@" not in r[ih3["Submitted By"]]}
    SUBMITTER_NAMES -= {"grower applied"}

    def process(hdr, rows, pcol, ncol, drop_extra, fname, srcname, yearcol, ordercol):
        drop = set(CONTACT) | set(drop_extra)
        keep = [h for h in hdr if h and h not in drop]
        ih = {h: i for i, h in enumerate(hdr) if h}
        oi = keep.index(ncol)
        hits = collections.Counter()
        withheld = collections.Counter()
        out = []
        for i, r in enumerate(rows, start=2):
            pn = r[ih[pcol]].strip().upper()
            vals = [r[hdr.index(h)] for h in keep]
            name = vals[oi].strip()
            if pn in indiv:
                vals[oi] = INDIV; withheld["individual"] += 1
            elif pn in TRUST_PERMITS:
                vals[oi] = LAND; withheld["family_trust"] += 1
            elif pn in mixed and is_personal(name, pn):
                vals[oi] = INDIV; withheld["individual_name_on_mixed_permit"] += 1
            elif STREET.search(name):
                withheld["street_address_business_name"] += 1
                vals[oi] = ""
            m = PERSON_SLASH_FARM.match(vals[oi])
            if m:
                vals[oi] = m.group("farm").strip()
                withheld["personal_name_before_farm_name_removed"] += 1
            if FORMER_PERSON.search(vals[oi]):
                vals[oi] = FORMER_PERSON.sub("", vals[oi]).strip()
                withheld["former_personal_name_in_business_name_removed"] += 1
            if "Target Pest" in keep and vals[keep.index("Target Pest")].strip().lower() in SUBMITTER_NAMES and " " in vals[keep.index("Target Pest")].strip():
                # one Target Pest cell holds a filer's personal name instead of a pest
                vals[keep.index("Target Pest")] = ""
                hits["Target Pest:personal_name"] += 1
            vals = [scrub_cell(v, hits, h) for v, h in zip(vals, keep)]
            out.append(vals + [srcname, i])
            kept_name = vals[oi]
            if kept_name and kept_name not in (INDIV, LAND):
                y = r[ih[yearcol]][:4] if yearcol else ""
                roster_rows.append((pn, kept_name.upper(), int(y) if y.isdigit() else 0, r[ih[ordercol]] if ordercol else ""))
        write_csv(os.path.join(OUT, fname), keep + ["source_file", "source_row"], out)
        return {"rows_in": len(rows), "rows_out": len(out),
                "columns_dropped": [h for h in hdr if h and h in drop],
                "unnamed_empty_columns_not_written": sum(1 for h in hdr if not h),
                "columns_kept": keep, "scrubbed_cells": dict(hits),
                "operator_names_withheld_rows": dict(withheld)}

    d1 = process(hdr1, rows1, "Permit Number", "Operator", [], ITEM1_OUT, ITEM1, "Permit Year", "Version Date")
    d1.update({
        "permits": len({r[ih1["Permit Number"]].strip().upper() for r in rows1}),
        "permit_site_pairs": len({(r[ih1["Permit Number"]].strip().upper(), r[ih1["Site-ID"]].strip().upper()) for r in rows1}),
        "by_permit_year": dict(sorted(collections.Counter(r[ih1["Permit Year"]] for r in rows1).items())),
        "permit_types": dict(collections.Counter(r[ih1["Permit Type"]] for r in rows1)),
        "rows_with_plss_section": sum(1 for r in rows1 if r[ih1["S"]].isdigit()),
        "classification": "permit_site_roster (permits, sites and commodities with PLSS section; not use records)",
        "loadable_to_applications": False, "loaded": False,
    })
    summary["datasets"][ITEM1_OUT] = d1

    d3 = process(hdr3, rows3, "Permit #", "Permitee",
                 ["Block ID"], ITEM3_OUT, ITEM3, "Application Date", "TimeStamp Date")
    # Block ID is dropped only if it is free text; kept otherwise (decided below)
    d3.update({
        "permits": len({r[ih3["Permit #"]].strip().upper() for r in rows3}),
        "notices_document_numbers": len({r[ih3["Document #"]] for r in rows3}),
        "by_application_year": dict(sorted(collections.Counter(r[ih3["Application Date"]][:4] for r in rows3).items())),
        "restricted": dict(collections.Counter(r[ih3["Restricted"]] for r in rows3)),
        "application_method": dict(collections.Counter(r[ih3["Appl. Method"]] for r in rows3)),
        "rows_with_plss_section": sum(1 for r in rows3 if r[ih3["Section"]].isdigit()),
        "permit_numbers_lowercased_in_source": sum(1 for r in rows3 if r[ih3["Permit #"]] != r[ih3["Permit #"]].upper()),
        "classification": "planned_noi (notices of intent: planned restricted-material and other applications; not use records)",
        "loadable_to_applications": False, "loaded": False,
    })
    summary["datasets"][ITEM3_OUT] = d3

    # NOI sites cross-checked against item 1 sites
    m1 = collections.defaultdict(set)
    for r in rows1:
        s = r[ih1["S"]]
        m1[(r[ih1["Permit Number"]].strip().upper(), r[ih1["Site-ID"]].strip().upper())].add(
            (r[ih1["T"]], r[ih1["R"]], str(int(s)) if s.isdigit() else s))
    agree = differ = missing = 0
    for r in rows3:
        k = (r[ih3["Permit #"]].strip().upper(), r[ih3["Site Number"]].strip().upper())
        s = r[ih3["Section"]]
        t = (r[ih3["Township"]], r[ih3["Range"]], str(int(s)) if s.isdigit() else s)
        if k not in m1:
            missing += 1
        elif t in m1[k]:
            agree += 1
        else:
            differ += 1
    summary["noi_site_crosscheck_with_item1"] = {"same_permit_site_same_plss": agree,
                                               "same_permit_site_different_plss": differ,
                                               "permit_site_not_in_item1": missing}

    # ---- roster: one row per permit, latest year then latest date; business/agency names only
    best = {}
    for pn, nm, y, o in roster_rows:
        key = (y, o)
        if pn not in best or key >= best[pn][0]:
            best[pn] = (key, nm)
    best.pop("000000A", None)   # placeholder account (as in the item 4 roster)
    roster = [[pn, best[pn][1], "Permit site / NOI permittee", COUNTY, ""] for pn in sorted(best, key=lambda x: (len(x), x))]
    write_csv(ROSTER_OUT, ["operator_id", "name", "entity_type", "county", "agent"], roster)
    prev = set()
    for f in ("yolo-2020-2026.csv", "yolo-rmp-permit-conditions-roster-2020-2026.csv"):
        fp = os.path.join(HERE, f)
        if os.path.exists(fp):
            with open(fp, newline="", encoding="utf-8") as fh:
                prev |= {r["operator_id"].strip().upper() for r in csv.DictReader(fh)}
    summary["roster"] = {
        "file": os.path.basename(ROSTER_OUT), "permits": len(roster),
        "six_character_permits": sum(1 for p in best if len(p) == 6),
        "permits_in_items_1_and_3": len(names),
        "withheld_individual_permits": len(indiv & set(names)),
        "withheld_family_trust_permits": len(TRUST_PERMITS & set(names)),
        "mixed_permits": sorted(mixed),
        "already_in_earlier_yolo_rosters": len(set(best) & prev),
        "not_in_earlier_yolo_rosters": len(set(best) - prev),
    }
    summary["privacy"] = {
        "individual_permits_withheld": len(indiv & set(names)),
        "family_trust_permits_withheld": len(TRUST_PERMITS & set(names)),
    }
    with io.open(os.path.join(OUT, "normalize_summary_items_1_3.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "sources"}, indent=1)[:200])


if __name__ == "__main__":
    main()
