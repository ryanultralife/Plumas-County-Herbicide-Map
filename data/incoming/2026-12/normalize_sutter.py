#!/usr/bin/env python3
"""Sutter County Agricultural Commissioner: permit sites and commodities, permit conditions, restricted-material
site conditions and NOIs, 2020-2026 (16 CalAgPermits workbooks).

Workbooks (one data sheet each plus a 'Search Criteria' sheet that is never read):
  2020to2026.PermitSite.Commod       PermitSiteCommSearchResults    one row per permit version, site and commodity
  <year>.PermitConditionsSearchResults  PermitConditionsSearchResults  one row per permit version and condition code (7 workbooks, 2020-2026)
  2020-2026 Site Conditions          SitesConditionsSearchResults   one row per site and condition code
  <year>.NoticeOfIntent              NoticeOfIntent                 one row per planned application (7 workbooks, 2020-2026)

Personal contact and individual-identifier columns are dropped before anything is written (see CONTACT in
calagpermits_common.py: agent, mailing and physical address, phone, fax, email, issuing officer, applicator, submitted /
entered / reviewed by, free-text site descriptions). Stray emails, phone numbers and street addresses in kept columns are blanked.

Duplicates. Rows are compared on the whole raw row (every column, including those dropped on output) so rows that only
differ in a dropped column are never merged. A raw row seen earlier in the same or an earlier workbook of the same kind is
removed; the counts, split into within-workbook and across-workbook, are in normalize_summary.json. Rows that look
alike only after the dropped columns are removed are kept and counted as residual duplicates.

Operator (permittee) names are kept as in the other county rosters. WITHHOLD lists permit numbers whose permittee name
matches (or collides by initial and surname with) a county export user; the name is blanked in every output and the
permit is left out of the roster.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_sutter.py <raw folder>
"""
import os, sys, io, csv, json, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calagpermits_common as C

OUT = os.path.join(HERE, 'sutter')
ROSTER = os.path.join(HERE, 'sutter-2020-2026.csv')
# Permit numbers whose permittee name matches a county export user (checked against the Search Criteria
# users and the issuing and reviewing users in the delivery): name blanked everywhere, permit left out of the roster.
# One is a full-name match, one a same-initial-and-surname collision kept out because the match could not be ruled out.
WITHHOLD = {'5104406', '5100060'}
EXCLUDE = set()   # no test or placeholder accounts found

# kind -> (workbook glob, sheet, helper KINDS key, output csv)
KINDS = [
    ('permit-sites', '*PermitSite*.xlsx', 'PermitSiteCommSearchResults', 'sites', 'sutter-permit-sites.csv'),
    ('permit-conditions', '*PermitConditionsSearchResults*.xlsx', 'PermitConditionsSearchResults', 'conditions', 'sutter-permit-conditions.csv'),
    ('site-conditions', '*Site Conditions*.xlsx', 'SitesConditionsSearchResults', 'site_conditions', 'sutter-rmp-site-conditions.csv'),
    ('notice-of-intent', '*NoticeOfIntent*.xlsx', 'NoticeOfIntent', 'noi', 'sutter-notice-of-intent.csv'),
]


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    summary = {'county': 'Sutter', 'files': {}}
    pool = {}          # permit -> best roster row across all kinds
    withheld_rows = 0
    for label, pattern, sheet, kind, outname in KINDS:
        pcol, ncol, ycol, tcol, plabel = C.KINDS[kind]
        files = sorted(glob.glob(os.path.join(raw, pattern)))
        if not files:
            sys.exit(f'no workbooks match {pattern}')
        hdr = None; rows = []; seen = set(); per_file = {}
        within = cross = 0
        for fp in files:
            h, rs = C.read_sheet(fp, sheet)
            if hdr is None:
                hdr = h
            elif h != hdr:
                sys.exit(f'{os.path.basename(fp)}: header differs from the first {label} workbook')
            kept = w = c = 0
            local = set()
            for r in rs:
                k = tuple(r)
                if k in local:
                    w += 1; continue
                if k in seen:
                    c += 1; continue
                local.add(k); kept += 1; rows.append(r)
            seen |= local
            within += w; cross += c
            per_file[os.path.basename(fp)] = {'rows_in': len(rs), 'exact_dupes_within_workbook': w,
                                              'exact_dupes_of_earlier_workbook': c, 'rows_kept': kept}
        pi, ni = hdr.index(pcol), hdr.index(ncol)
        nwith = 0
        for r in rows:
            if r[pi].strip().upper() in WITHHOLD:
                r[ni] = ''; nwith += 1
        withheld_rows += nwith
        keep, n, hits = C.write_clean(hdr, rows, C.CONTACT, os.path.join(OUT, outname))
        ki = [hdr.index(h) for h in keep]
        residual = n - len({tuple(r[i] for i in ki) for r in rows})
        info = {'workbooks': per_file, 'rows_in': sum(v['rows_in'] for v in per_file.values()),
                'exact_dupes_removed_within_workbook': within, 'exact_dupes_removed_across_workbooks': cross,
                'rows_out': n, 'residual_duplicates_in_kept_columns_not_removed': residual,
                'columns_dropped': [h for h in hdr if h in C.CONTACT], 'columns_kept': len(keep),
                'scrubbed_cells': hits, 'names_withheld_rows': nwith,
                'permits': len({r[pi] for r in rows if r[pi]})}
        info['by_year'] = C.year_counts(hdr, rows, ycol)
        best, dropped = C.roster(hdr, rows, pcol, ncol, ycol if ycol in hdr else None, tcol, plabel)
        for pn, b in best.items():
            pn = pn.upper()    # a few ids differ only in the case of a trailing letter; the loader joins on upper()
            if pn not in pool or b['py'] > pool[pn]['py']:
                pool[pn] = b
        info['roster_permits_in_kind'] = len(best); info['roster_dropped_test_ids'] = dropped
        summary['files'][outname] = info
        print('Sutter', outname, n, 'rows', flush=True)
    for pn in EXCLUDE:
        pool.pop(pn, None)
    summary['withheld_permits'] = len(WITHHOLD)
    summary['roster'] = {'file': os.path.basename(ROSTER), **C.write_roster(pool, 'Sutter', ROSTER)}
    summary['roster']['non_7_digit_permits'] = sorted(p for p in pool if not (len(p) == 7 and p.isdigit()))
    json.dump(summary, open(os.path.join(OUT, 'normalize_summary.json'), 'w'), indent=1)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('usage: python normalize_sutter.py <raw folder>')
    main(sys.argv[1])
