#!/usr/bin/env python3
"""Placer County Department of Public Works: CalAgPermits monthly summary export, 2020-2026.

One 'MonthySummaryResults' sheet (61 lines). Same helper and privacy conventions as
normalize_amador.py: the 'Search Criteria' sheet (it names a county staff user) is never read,
license-holder, Submitted By and Entered By columns are dropped, stray emails, phones and street
addresses are blanked.

No roster is written: permit 312005A is already on the Placer roster (placer-2024-2026.csv).
Lines from 2020-2022 carry no permit number in the export, so they cannot be joined to an operator id.

After the helper runs, this script also counts how many lines repeat a line in the Placer agricultural
commissioner monthly summary already normalized in ../placer (same document number, product,
registration number, quantity and month). Nothing is removed; the counts go in normalize_summary.json.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_placer_pw.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='Placer County DPW Pesticide Use Reports 2020-26.xlsx', sheet='MonthySummaryResults',
         kind='monthly', out='placer-pw-monthly-summary-2020-2026.csv', roster=False),
]
OUT = os.path.join(HERE, 'placer-pw')
OUTCSV = os.path.join(OUT, 'placer-pw-monthly-summary-2020-2026.csv')
AG = os.path.join(HERE, 'placer', 'placer-monthly-summary-2024-2026.csv')


def key(r):
    return (r['Document #'], r['Product'], r['EPA Reg No'], (str(float(r['Quantity Used'])) if r['Quantity Used'] else ''), r['Month/Year'][:7])


def repeat_count():
    if not os.path.exists(AG):
        return None
    seen = collections.Counter(key(r) for r in csv.DictReader(open(AG, encoding='utf-8')))
    out = collections.Counter()
    for r in csv.DictReader(open(OUTCSV, encoding='utf-8')):
        k = key(r)
        if seen[k] > 0:
            seen[k] -= 1; out[r['Month/Year'][:4] + '|also_in_placer_ag_monthly_summary'] += 1
        else:
            out[r['Month/Year'][:4] + '|only_in_this_file'] += 1
    return dict(sorted(out.items()))


if __name__ == "__main__":
    cli('Placer', '31', JOBS, OUT, None)
    sp = os.path.join(OUT, 'normalize_summary.json')
    s = json.load(open(sp))
    s['overlap_with_placer_ag_monthly_summary'] = repeat_count()
    json.dump(s, open(sp, 'w'), indent=1)
    print(json.dumps(s['overlap_with_placer_ag_monthly_summary']))
