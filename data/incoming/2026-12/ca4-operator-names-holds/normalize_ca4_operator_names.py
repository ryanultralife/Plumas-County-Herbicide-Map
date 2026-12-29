#!/usr/bin/env python3
"""CA-4 operator names: carry roster names to the operator IDs in CDPR PUR 2025 and add the
San Benito County permit roster.

A PUR owner ID (GROWER_ID) is the reporting county code (2), the permit year (2) and the
permit number as issued (usually 7 characters, sometimes 6 or 5). Names are matched on the
reporting county and the full permit number, because the same permit number is sometimes
listed under different names by different counties.

Order for each unnamed operator ID in PUR 2025:
  1. San Benito roster, for San Benito IDs and San Benito-issued permits;
  2. the reporting county's own committed roster (newest file first);
  3. the name already on file for the same reporting county and permit, when those agree.
A roster name for a permit issued by another county is skipped when the issuing county's
roster and the name on file both disagree with it.
Only operator IDs without a name are filled. Private individuals are withheld
(operator_privacy.py) and are not written. The agent column is left blank.

Usage:
  python3 data/incoming/2026-12/ca4-operator-names-holds/normalize_ca4_operator_names.py \
      --existing names.json --pur2025 <CDPR PUR 2025 extract> --san-benito <raw folder> \
      --san-benito-owners owners.json [--out DIR]

names.json: list of {"operator_id", "name", "source"} from public.operator_names.
owners.json: list of {"owner", "county", "n", "m"} rows for the San Benito permits.
"""
import argparse, collections, csv, difflib, glob, json, os, re, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
INC = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import operator_privacy as op

csv.field_size_limit(10 ** 9)
COUNTIES = ["Alameda", "Alpine", "Amador", "Butte", "Calaveras", "Colusa", "Contra Costa", "Del Norte", "El Dorado",
            "Fresno", "Glenn", "Humboldt", "Imperial", "Inyo", "Kern", "Kings", "Lake", "Lassen", "Los Angeles", "Madera",
            "Marin", "Mariposa", "Mendocino", "Merced", "Modoc", "Mono", "Monterey", "Napa", "Nevada", "Orange", "Placer",
            "Plumas", "Riverside", "Sacramento", "San Benito", "San Bernardino", "San Diego", "San Francisco",
            "San Joaquin", "San Luis Obispo", "San Mateo", "Santa Barbara", "Santa Clara", "Santa Cruz", "Shasta",
            "Sierra", "Siskiyou", "Solano", "Sonoma", "Stanislaus", "Sutter", "Tehama", "Trinity", "Tulare", "Tuolumne",
            "Ventura", "Yolo", "Yuba"]
NAME = {"%02d" % (i + 1): c for i, c in enumerate(COUNTIES)}
CODE = {c: k for k, c in NAME.items()}
# PUR 2025 was not loaded for these counties (county exports are used instead).
SKIP25 = {"Alameda", "Plumas", "Stanislaus"}
SB_SOURCE = "cac-san-benito-2020-2026"
SOURCE_ALIAS = {"san-luis-obispo-2021-2026": "cac-slo-2021-2026"}
GENERIC = {"INC", "LLC", "COMPANY", "FARMS", "FARM", "RANCH", "RANCHES", "THE", "AND", "CORP", "FARMING", "DBA", "ORGANIC"}
# Permits withheld or excluded by earlier county normalizers (staff matches, address-named
# permits, test accounts). Never named here.
BLOCKED = {"0600002", "1200449", "2300482", "2300758", "312573A", "430870", "4300521", "5104406", "5100060",
           "0500000", "0000000", "9999999", "1234567", "56C1277"}
PRIVATE_PERMITS = set()
GROWER = re.compile(r"([0-5]\d)(1\d|2\d)([0-9A-Za-z]{5,7})")
STRIPPED = re.compile(r"([1-9])(1\d|2\d)((?:0[1-9]|[1-5]\d)[0-9A-Za-z]{5})")


def split_id(owner):
    """(county code, year, permit) for a GROWER_ID, restoring a dropped leading zero."""
    o = (owner or "").strip()
    m = GROWER.fullmatch(o)
    if not m and STRIPPED.fullmatch(o):
        m = GROWER.fullmatch("0" + o)
    if not m or m.group(1) not in NAME:
        return None
    return m.group(1), 2000 + int(m.group(2)), m.group(3).upper()


def key(s):
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())


def similar(a, b):
    ka, kb = key(a), key(b)
    ta, tb = (set(re.findall(r"[A-Z]{3,}", op.clean(x))) - GENERIC for x in (a, b))
    if ka[:6] == kb[:6] or ka in kb or kb in ka or ta & tb:
        return True
    initials = {"".join(w[0] for w in words if w[0].isalpha()) for words in (op.clean(a).split(), op.clean(b).split())}
    if ka in initials or kb in initials:
        return True
    return difflib.SequenceMatcher(None, ka, kb).ratio() > 0.7


def earlier_private():
    """Individual permits listed by earlier privacy-scrubbed county normalizers."""
    import ast
    for f in glob.glob(os.path.join(INC, "2026-12", "normalize_*.py")):
        src = open(f, encoding="utf-8").read()
        for name in ("INDIVIDUAL_PERMITS", "EXTRA_INDIVIDUAL_PERMITS", "TRUST_PERMITS", "PRIVATE_PERMITS", "WITHHOLD"):
            for node in ast.parse(src).body:
                if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == name for t in node.targets):
                    txt = ast.get_source_segment(src, node.value) or ""
                    PRIVATE_PERMITS.update(p.upper() for p in re.findall(r"\b\d{2}[0-9A-Za-z]{3,5}\b", txt))


def rosters():
    out = {}
    for f in sorted(glob.glob(os.path.join(INC, "*", "*.csv")), reverse=True):
        with open(f, encoding="utf-8-sig", newline="") as fh:
            rd = csv.DictReader(fh)
            if not {"operator_id", "name", "county"} <= set(rd.fieldnames or []):
                continue
            stem = os.path.basename(f)[:-4]
            for r in rd:
                p = re.sub(r"[^0-9A-Za-z]", "", r["operator_id"]).upper()
                c = CODE.get((r["county"] or "").strip())
                nm = op.clean(r["name"])
                if c and nm and 5 <= len(p) <= 7 and p[:2] in NAME:
                    out.setdefault((c, p), (nm, SOURCE_ALIAS.get(stem, "cac-" + stem)))
    return out


def pur2025(path):
    owners = {}
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as fh:
        rd = csv.reader(fh)
        H = {h: i for i, h in enumerate(next(rd))}
        iu, ig, ic, im, io_, iy = (H[k] for k in ("USE_NO", "GROWER_ID", "COUNTY_CD", "COMTRS", "OPERATOR_ID", "YEAR"))
        seen = set()
        for r in rd:
            u = r[iu].strip()
            if r[iy] != "2025" or not u or u in seen:
                continue
            seen.add(u)
            g, c = r[ig].strip(), r[ic].strip().zfill(2)
            if not g or c not in NAME or NAME[c] in SKIP25:
                continue
            e = owners.get(g)
            if e is None:
                e = owners[g] = [c, r[io_].strip().upper(), 0, 0]
            e[2] += 1
            if len(r[im].strip()) >= 11:
                e[3] += 1
    return owners


def san_benito(folder):
    import calagpermits_common as cc
    hdr, rows = cc.read_sheet(os.path.join(folder, "PermitResultsSprayMap.xlsx"), "Permit Search Results")
    ih = {h: i for i, h in enumerate(hdr)}
    by = collections.defaultdict(dict)
    for r in rows:
        p, y, n = r[ih["Permit Number"]].strip().upper(), cc.parse_year(r[ih["Permit Year"]]), op.clean(r[ih["Operator"]])
        if p and y and n and (r[ih["Permit Type"]] or ""):
            by[p][y] = n
    return by, rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--existing", required=True)
    ap.add_argument("--pur2025", required=True)
    ap.add_argument("--san-benito", required=True)
    ap.add_argument("--san-benito-owners", required=True)
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--review", help="optional off-repo file listing withheld names for review")
    a = ap.parse_args()
    earlier_private()

    existing = json.load(open(a.existing, encoding="utf-8"))
    have = {e["operator_id"] for e in existing}
    known = collections.defaultdict(list)
    for e in existing:
        s = split_id(e["operator_id"])
        if s and e["name"]:
            if "WITHHELD" in e["name"].upper():
                PRIVATE_PERMITS.add(s[2])
            known[(s[0], s[2])].append((s[1], e["name"], e["source"]))
    ros = rosters()
    o25 = pur2025(a.pur2025)
    sb, sb_rows = san_benito(a.san_benito)

    targets = {}
    for g, (c, perm, n, m) in o25.items():
        s = split_id(g)
        if g in have:
            continue
        if not s or s[0] != c or s[2] != perm:
            targets[g] = (c, None, None, n, m, "pur2025")
            continue
        targets[g] = (c, s[1], s[2], n, m, "pur2025")
    sbw = {}
    for r in json.load(open(a.san_benito_owners, encoding="utf-8")):
        g = r["owner"]
        s = split_id(g)
        if not s or g in have or s[2] not in sb or CODE.get(r["county"]) != s[0]:
            continue
        if s[0] == "35" or s[2].startswith("35"):
            e = sbw.setdefault(g, [s[0], s[1], s[2], 0, 0, "san-benito"])
            e[3] += int(r["n"]); e[4] += int(r["m"])
    for g, e in sbw.items():
        if g not in targets or g[:2] == "35" or e[2].startswith("35"):
            targets[g] = tuple(e) if g not in o25 else targets[g]
            if g in o25:
                targets[g] = targets[g][:5] + ("san-benito",)

    out, stats, per = [], collections.Counter(), collections.defaultdict(collections.Counter)
    review = []
    for g in sorted(targets):
        c, y, p, n, m, kind = targets[g]
        cty = NAME[c]
        st = per[cty]
        st["unnamed_ids"] += 1
        if p is None:
            st["unparsed_id"] += 1; continue
        if p in BLOCKED:
            st["blocked"] += 1; continue
        name = src = basis = None
        if p in sb and (c == "35" or p.startswith("35")):
            yrs = sb[p]
            yy = y if y in yrs else max([k for k in yrs if k <= y] or [min(yrs)])
            name, src, basis = yrs[yy], SB_SOURCE, "san-benito"
        elif (c, p) in ros:
            name, src = ros[(c, p)]
            basis = "roster"
            if p[:2] != c and len(p) == 7:
                # A permit issued by another county: skip it when the issuing county or the
                # name already on file for these reports is a different operator.
                others = [x[1] for x in known.get((c, p), []) if "WITHHELD" not in x[1].upper()]
                if (p[:2], p) in ros:
                    others.append(ros[(p[:2], p)][0])
                if others and not any(similar(name, o) for o in others):
                    st["conflicting_names"] += 1; st["conflicting_mapped"] += m; continue
        elif (c, p) in known:
            k = known[(c, p)]
            ks = {key(x[1]) for x in k}
            if len(ks) > 1:
                pubs = {key(op.public_name(x[1]) or "") for x in k}
                if len(pubs) > 1:
                    st["conflicting_names"] += 1; st["conflicting_mapped"] += m; continue
            best = max(k, key=lambda x: (x[0] <= 2025, x[0]))
            name, src, basis = best[1], best[2], "carried"
        else:
            st["no_name_on_file"] += 1; st["no_name_mapped"] += m; continue
        if basis != "san-benito" and (p in PRIVATE_PERMITS or any("WITHHELD" in x[1].upper() for x in known.get((c, p), []))):
            pub = None
        else:
            pub = op.public_name(name)
        if not pub:
            st["withheld_ids"] += 1; st["withheld_mapped"] += m
            review.append((g, name, basis))
            continue
        out.append((g, pub, cty, src, basis))
        st["named_ids"] += 1; st["named_mapped"] += m; st["basis_" + basis] += 1
        stats[basis] += 1

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "ca4-operator-names.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["operator_id", "name", "county", "source", "basis"])
        w.writerows(out)
    # Privacy-scrubbed San Benito roster, one row per permit with its latest public name.
    ros_sb = []
    sbst = collections.Counter()
    for p in sorted(sb):
        yrs = sb[p]
        latest = yrs[max(yrs)]
        pub = op.public_name(latest)
        sbst["permits"] += 1
        if len({key(v) for v in yrs.values()}) > 1:
            sbst["permits_renamed"] += 1
        if pub:
            ros_sb.append((p, pub, min(yrs), max(yrs)))
        else:
            sbst["withheld_permits"] += 1
    with open(os.path.join(a.out, "san-benito-roster-2020-2026.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["permit", "name", "first_year", "last_year"])
        w.writerows(ros_sb)
    tot = collections.Counter()
    for v in per.values():
        tot.update(v)
    summary = {"operator_ids_named": len(out), "by_basis": dict(stats), "totals": dict(tot),
               "san_benito": {"permit_year_rows": len(sb_rows), **sbst, "roster_rows": len(ros_sb)},
               "counties": {k: dict(v) for k, v in sorted(per.items())}}
    with open(os.path.join(a.out, "normalize_summary.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, indent=1); fh.write("\n")
    if a.review:
        json.dump(review, open(a.review, "w"))
    print(json.dumps({k: summary[k] for k in ("operator_ids_named", "by_basis", "totals", "san_benito")}))


if __name__ == "__main__":
    main()
