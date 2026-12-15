#!/usr/bin/env python3
"""San Diego County Agricultural Commissioner: permit sites, restricted-material permit
site pesticides, restricted-material permit conditions and NOIs, 2021-2026.

Source: 24 CalAgPermits workbooks, one per year for each of four exports:
  '<year> PermitSiteCommodities'          (sheet PermitSiteCommSearchResults; operator-ID and restricted-material permits)
  '<year> RMP SiteCommoditiesPesticides'  (sheet PermitSearchResults; restricted-material permit sites with pesticides)
  '<year> RMP Permit Conditions'          (sheet PermitConditionsSearchResults; one row per permit and condition code)
  '<year> NoticeOfIntent'                 (sheet NoticeOfIntent)

Only the data sheet in each workbook is read. Personal contact, applicator, issuing-officer and
submitted/entered/reviewed-by staff columns, and the free-text site columns that hold street
addresses, are dropped (see CONTACT in calagpermits_common.py) before anything is written, and stray
emails, phone numbers and street addresses in kept columns are blanked. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Combining the six yearly workbooks of each export (all done here, nothing is guessed):
  1. The yearly workbooks of one export do not overlap: each holds one permit year (or, for NOIs,
     one application year). Rows are stacked.
  2. Rows identical across every delivered column (including the dropped free-text ones) are
     collapsed to one.
  3. The two RMP exports keep a row set for every saved version of a permit; the versions of one
     permit year are overlapping snapshots. Per permit and permit year only the current version is
     kept: the highest-numbered version whose status is Issued, else the highest-numbered
     version that is not a Violation record. Violation records (version -1) are copies of an
     existing version and are dropped when the permit year has any other version; a permit year
     that has only a violation record keeps it.
  4. The operator-ID/RMP site export and the RMP site-pesticide export list the same RMP permit
     sites; both are written (the second adds pesticide, method and pest) and the overlap is counted.

Operator (permittee) names are kept as in the other county rosters. Permittee names that match a
county staff name in the Issuing Officer or Reviewed By columns, and names that look like street
addresses, are withheld (counted in the summary, never written). Submitted By and Entered By are
dropped too; they hold the permittee's own web submission or its agent's business name, so a
match there is only counted, not withheld.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_san_diego.py <raw folder>
"""
import os, sys, re, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import (CONTACT, read_sheet, write_clean, roster, write_roster, parse_year,
                                 year_counts, pii_like)

COUNTY, YEARS = "San Diego", range(2021, 2027)
OUT_DIR = os.path.join(HERE, "san-diego")
ROSTER_OUT = os.path.join(HERE, "san-diego-2021-2026.csv")

# kind: (file stem, sheet, out csv, permit col, name col, year col, type col, roster label, rank)
EXPORTS = [
    ("sites",      "PermitSiteCommodities",         "PermitSiteCommSearchResults",   "san-diego-permit-sites.csv",
     "Permit Number", "Operator", "Permit Year", "Permit Type", None),
    ("pesticides", "RMP SiteCommoditiesPesticides", "PermitSearchResults",           "san-diego-rmp-site-pesticides.csv",
     "Permit Number", "Operator", "Permit Year", "Permit Type", None),
    ("conditions", "RMP Permit Conditions",         "PermitConditionsSearchResults", "san-diego-rmp-permit-conditions.csv",
     "Permit Number", "Operator", "Permit Year", "Permit Type", None),
    ("noi",        "NoticeOfIntent",                "NoticeOfIntent",                "san-diego-notice-of-intent.csv",
     "Permit #",      "Permitee", "Application Date", None,      "NOI permittee"),
]
STAFF_COLS = ("Issuing Officer", "Reviewed By")           # county staff: matches are withheld
SUBMITTER_COLS = ("Submitted By", "Entered By")           # permittees or their agents filing NOIs; dropped, matches only counted
TEST_ROSTER_NOTE = "test/placeholder permits left out of the roster by the shared helper"


# The shared helper drops any roster name with the word TEST as a test account. This real
# San Diego permittee has it in its name (26 + 15 rows across two permits, with sites, commodities
# and NOIs), so it is masked while the helper runs and restored afterwards.
REAL_TEST_NAMES = {"THE ROSE TEST GARDENS"}


def mask(name):
    return name.replace("TEST", "TE·ST") if name.strip().upper() in REAL_TEST_NAMES else name


def namekey(s):
    """Order-insensitive name key so 'LAST, FIRST M' and 'First M Last' compare equal."""
    toks = re.sub(r"[^A-Z0-9 ]", " ", (s or "").upper()).split()
    return " ".join(sorted(toks))


def stack(raw, stem, sheet):
    """Stack the yearly workbooks of one export on the union of their headers."""
    hdr, parts = [], []
    for y in YEARS:
        h, rows = read_sheet(os.path.join(raw, f"{y} {stem}.xlsx"), sheet)
        for c in h:
            if c and c not in hdr:
                hdr.append(c)
        parts.append((y, h, rows))
    out = []
    for y, h, rows in parts:
        pos = {c: i for i, c in enumerate(h) if c}
        for r in rows:
            out.append([r[pos[c]] if c in pos else "" for c in hdr])
    return hdr, out, {y: len(rows) for y, h, rows in parts}


def dedupe_exact(rows):
    seen, out = set(), []
    for r in rows:
        k = tuple(r)
        if k in seen:
            continue
        seen.add(k); out.append(r)
    return out, len(rows) - len(out)


def keep_current_version(hdr, rows):
    """Keep one version per permit and permit year (see module docstring, rule 3)."""
    ih = {c: i for i, c in enumerate(hdr)}
    P, Y, V, S = ih["Permit Number"], ih["Permit Year"], ih["Version"], ih["Permit Status"]
    vers = collections.defaultdict(dict)       # key -> {version int: status}
    for r in rows:
        try:
            v = int(r[V])
        except ValueError:
            v = -1
        vers[(r[P], r[Y])][v] = r[S]
    chosen, why = {}, collections.Counter()
    for k, d in vers.items():
        real = {v: s for v, s in d.items() if s != "Violation"}
        if not real:
            chosen[k] = max(d); why["only a violation record, kept"] += 1; continue
        issued = [v for v, s in real.items() if s == "Issued"]
        chosen[k] = max(issued) if issued else max(real)
        if len(d) > 1:
            why["permit years with more than one version"] += 1
        if not issued:
            why["no Issued version; latest non-violation version kept (status as delivered)"] += 1
    out, dropped = [], collections.Counter()
    for r in rows:
        try:
            v = int(r[V])
        except ValueError:
            v = -1
        if chosen[(r[P], r[Y])] == v:
            out.append(r)
        elif r[S] == "Violation":
            dropped["violation record (copy of another version)"] += 1
        elif v < chosen[(r[P], r[Y])]:
            dropped["superseded version"] += 1
        else:
            dropped["newer version not Issued (draft in progress or in revision)"] += 1
    return out, dict(dropped), dict(why)


def has_section(hdr, rows, cols):
    ix = [hdr.index(c) for c in cols]
    return sum(1 for r in rows if all(r[i].strip() for i in ix))


def main(raw):
    os.makedirs(OUT_DIR, exist_ok=True)
    summary = {"county": COUNTY, "files": {}}
    merged, staff = {}, set()
    stacked = {}
    for kind, stem, sheet, out, pcol, ncol, ycol, tcol, plabel in EXPORTS:
        hdr, rows, per_year = stack(raw, stem, sheet)
        for c in STAFF_COLS:
            if c in hdr:
                staff.update(namekey(r[hdr.index(c)]) for r in rows if r[hdr.index(c)].strip())
        stacked[kind] = (hdr, rows, per_year)
    staff.discard("")
    submitters = set()
    for hdr, rows, _ in stacked.values():
        for c in SUBMITTER_COLS:
            if c in hdr:
                submitters.update(namekey(r[hdr.index(c)]) for r in rows if r[hdr.index(c)].strip())

    site_keys = {}
    for kind, stem, sheet, out, pcol, ncol, ycol, tcol, plabel in EXPORTS:
        hdr, rows, per_year = stacked[kind]
        info = {"source_sheet": sheet, "workbooks": 6, "rows_in_by_workbook": per_year, "rows_in": len(rows)}
        rows, nd = dedupe_exact(rows)
        info["exact_duplicate_rows_removed"] = nd
        if kind in ("pesticides", "conditions"):
            rows, dropped, why = keep_current_version(hdr, rows)
            info["version_rows_removed"] = dropped
            info["version_notes"] = why
        # withhold permittee names that match a staff name from the dropped staff columns
        pi, ni = hdr.index(pcol), hdr.index(ncol)
        withheld_permits, nwith = set(), 0
        for r in rows:
            if r[ni].strip() and namekey(r[ni]) in staff:
                withheld_permits.add(r[pi]); r[ni] = ""; nwith += 1
        drop = CONTACT
        keep, n, hits = write_clean(hdr, rows, drop, os.path.join(OUT_DIR, out))
        info.update({"rows_out": n, "columns_dropped": [h for h in hdr if h in drop],
                     "columns_kept": len(keep), "scrubbed_cells": hits,
                     "staff_name_matches_withheld_rows": nwith,
                     "staff_name_matches_withheld_permits": len(withheld_permits),
                     "permits": len({r[pi] for r in rows if r[pi]}),
                     "by_year": year_counts(hdr, rows, ycol)})
        if kind == "sites":
            ih = {c: i for i, c in enumerate(hdr)}
            info["by_permit_type"] = dict(collections.Counter(r[ih["Permit Type"]] for r in rows))
            info["rows_with_plss_section"] = has_section(hdr, rows, ["M", "T", "R", "S"])
            site_keys["sites"] = {(r[ih["Permit Number"]], r[ih["Permit Year"]], r[ih["Site-ID"]], r[ih["M"]], r[ih["T"]], r[ih["R"]], r[ih["S"]])
                                  for r in rows if r[ih["Permit Type"]] == "RMP"}
        if kind == "pesticides":
            ih = {c: i for i, c in enumerate(hdr)}
            info["rows_with_plss_section"] = has_section(hdr, rows, ["M", "T", "R", "S"])
            info["rows_with_pesticide"] = sum(1 for r in rows if r[ih["Pesticide"]].strip())
            site_keys["pesticides"] = {(r[ih["Permit Number"]], r[ih["Permit Year"]], r[ih["Site-ID"]], r[ih["M"]], r[ih["T"]], r[ih["R"]], r[ih["S"]])
                                       for r in rows}
        if kind == "noi":
            ih = {c: i for i, c in enumerate(hdr)}
            info["rows_with_plss_section"] = has_section(hdr, rows, ["Meridian", "Township", "Range", "Section"])
            info["review_status"] = dict(collections.Counter(r[ih["Review Status"]] or "blank" for r in rows))
            ds = sorted(r[ih["Application Date"]][:10] for r in rows if r[ih["Application Date"]])
            info["application_date_range"] = [ds[0], ds[-1]]
        # roster candidates (names already blanked where withheld)
        # permit ids are upper-cased for the roster only (NOI exports write some as 37p0074); the files keep them as delivered
        masked = [[mask(v) if i == ni else (v.upper() if i == pi else v) for i, v in enumerate(r)] for r in rows]
        best, dropped = roster(hdr, masked, pcol, ncol, ycol, tcol, plabel)
        for b in best.values():
            b["name"] = b["name"].replace("TE·ST", "TEST")
        for pn, b in best.items():
            merged.setdefault(pn, b)
        info["roster_permits"] = len(best)
        info["roster_dropped_or_withheld"] = len(dropped)
        info["roster_dropped_detail"] = dropped
        summary["files"][out] = info
        print(COUNTY, out, n, "rows", flush=True)

    ov = site_keys["sites"] & site_keys["pesticides"]
    summary["rmp_site_overlap_between_site_and_pesticide_exports"] = {
        "rmp_site_keys_in_site_export": len(site_keys["sites"]),
        "site_keys_in_pesticide_export": len(site_keys["pesticides"]),
        "in_both": len(ov), "only_in_site_export": len(site_keys["sites"] - ov),
        "only_in_pesticide_export": len(site_keys["pesticides"] - ov)}
    summary["staff_names_checked_against"] = len(staff)
    summary["permittee_names_equal_to_a_submitted_or_entered_by_value"] = len(
        {namekey(b["name"]) for b in merged.values()} & submitters)
    # blank-name permits cannot be rostered
    r = write_roster(merged, COUNTY, ROSTER_OUT)
    summary["roster"] = {"file": os.path.basename(ROSTER_OUT), **r,
                         "by_entity_type": dict(collections.Counter(b["ptype"] for b in merged.values()))}
    json.dump(summary, open(os.path.join(OUT_DIR, "normalize_summary.json"), "w"), indent=1)
    return summary


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python normalize_san_diego.py <raw folder>")
    main(sys.argv[1])
