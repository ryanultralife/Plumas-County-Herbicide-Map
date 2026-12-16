#!/usr/bin/env python3
"""Mendocino County Agricultural Commissioner: permit sites and commodities, restricted-material
permit conditions and NOIs, 2020-2026 (3 CalAgPermits workbooks).

Workbooks (one data sheet each plus a 'Search Criteria' sheet that is never read):
  Permit Site Commodities Export ...   PermitSiteCommSearchResults    one row per permit version, site and commodity
  RM Permits Site Conditions Export ...  PermitConditionsSearchResults  one row per restricted-material permit and
                                                                        condition code (despite the file name, the sheet is
                                                                        the permit-conditions layout, not site conditions)
  Notices Of Intent ...                NoticeOfIntent                 one row per product on a planned application

Personal contact and individual-identifier columns are dropped before anything is written (see CONTACT in
calagpermits_common.py: agent, mailing and physical address, phone, fax, email, issuing officer, applicator,
submitted / entered / reviewed by, free-text site descriptions). This delivery names the physical address column
'Physical Address' rather than 'Physical Add. 1', so that name is added to the drop set here; the shared helper is
not changed. Stray emails, phone numbers and street addresses in kept columns are blanked.

Operator (permittee) names are kept as in the other county rosters. WITHHOLD lists permit numbers whose permittee
name is a street-address business name, or whose permittee or agent shares a surname with a county export or
issuing user; the name is blanked in every output and the permit is left out of the roster.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_mendocino.py <raw folder>
"""
import os, sys, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calagpermits_common as C

OUT = os.path.join(HERE, 'mendocino')
ROSTER = os.path.join(HERE, 'mendocino-2020-2026.csv')
DROP = C.CONTACT | {'Physical Address'}

# Permit numbers whose permittee name is withheld: one business name is the street address of its site;
# one ranch name shares the surname of a county issuing user (the agent on that permit carries the same
# surname), so a staff match could not be ruled out. Names blanked everywhere, permits left out of the roster.
WITHHOLD = {'2300482', '2300758'}
EXCLUDE = set()   # no test or placeholder accounts found ('TESTA ...' names are a surname)

# label, workbook, sheet, helper KINDS key, output csv
KINDS = [
    ('permit-sites', 'Permit Site Commodities Export 1-1-2020 to 12-15-2026.xlsx', 'PermitSiteCommSearchResults', 'sites', 'mendocino-permit-sites.csv'),
    ('permit-conditions', 'RM Permits Site Conditions Export 1-1-2020 to 12-15-2026.xlsx', 'PermitConditionsSearchResults', 'conditions', 'mendocino-permit-conditions.csv'),
    ('notice-of-intent', 'Notices Of Intent 1-1-2020 to 12-15-2026.xlsx', 'NoticeOfIntent', 'noi', 'mendocino-notice-of-intent.csv'),
]


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    summary = {'county': 'Mendocino', 'files': {}}
    pool = {}          # permit -> best roster row across all kinds (latest year wins)
    for label, src, sheet, kind, outname in KINDS:
        pcol, ncol, ycol, tcol, plabel = C.KINDS[kind]
        fp = os.path.join(raw, src)
        if not os.path.exists(fp):
            sys.exit(f'missing workbook for {label}')
        hdr, rows = C.read_sheet(fp, sheet)
        n_in = len(rows)
        seen = set(); dedup = []
        for r in rows:
            k = tuple(r)
            if k in seen:
                continue
            seen.add(k); dedup.append(r)
        rows = dedup
        pi, ni = hdr.index(pcol), hdr.index(ncol)
        nwith = 0
        for r in rows:
            if r[pi].strip().upper() in WITHHOLD:
                r[ni] = ''; nwith += 1
        keep, n, hits = C.write_clean(hdr, rows, DROP, os.path.join(OUT, outname))
        ki = [hdr.index(h) for h in keep]
        residual = n - len({tuple(r[i] for i in ki) for r in rows})
        info = {'source_sheet': sheet, 'rows_in': n_in, 'exact_dupes_removed': n_in - len(rows),
                'rows_out': n, 'residual_duplicates_in_kept_columns_not_removed': residual,
                'columns_dropped': [h for h in hdr if h in DROP], 'columns_kept': len(keep),
                'scrubbed_cells': hits, 'names_withheld_rows': nwith,
                'permits': len({r[pi] for r in rows if r[pi]})}
        info['by_year'] = C.year_counts(hdr, rows, ycol) if ycol in hdr else 'no date column in this export'
        best, dropped = C.roster(hdr, rows, pcol, ncol, ycol if ycol in hdr else None, tcol, plabel)
        for pn, b in best.items():
            pn = pn.upper()
            if pn not in pool or b['py'] > pool[pn]['py']:
                pool[pn] = b
        info['roster_permits_in_kind'] = len(best); info['roster_dropped_test_ids'] = dropped
        summary['files'][outname] = info
        print('Mendocino', outname, n, 'rows', flush=True)
    for pn in EXCLUDE:
        pool.pop(pn, None)
    summary['withheld_permits'] = len(WITHHOLD)
    summary['roster'] = {'file': os.path.basename(ROSTER), **C.write_roster(pool, 'Mendocino', ROSTER)}
    summary['roster']['non_7_digit_permits'] = sorted(p for p in pool if not (len(p) == 7 and p.isdigit()))
    json.dump(summary, open(os.path.join(OUT, 'normalize_summary.json'), 'w'), indent=1)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('usage: python normalize_mendocino.py <raw folder>')
    main(sys.argv[1])
