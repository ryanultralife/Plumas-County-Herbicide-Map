#!/usr/bin/env python3
"""Amador County Agricultural Commissioner: operator-ID and restricted-material permit sites,
NOIs, restricted-material permit list and monthly summary.

Four CalAgPermits exports:
  'Permits 2020-2026' (PermitSiteCommSearchResults sheet; operator-ID and restricted-material
    permit sites and commodities in one workbook, told apart by Permit Type),
  'NOI' (NoticeOfIntent sheet),
  'Restricted Materials' (Permit Search Results sheet; one row per restricted-material permit
    and year, with no permit number column) and
  'Monthly Summary' (MonthySummaryResults sheet; delivered earlier, 52 rows, one permit).
A fifth file, the county's permit-condition text (a 2-page PDF), is reference only and is not
read here.

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py: agent, applicator and reviewer fields,
addresses, phones, emails), no 'Search Criteria' sheet is read, and stray emails, phone numbers
and street addresses in kept columns are blanked. Location Narrative, Site Name and Site Location
are free-text site descriptions (street addresses, road descriptions, parcel numbers) and are
dropped entirely, as in the Calaveras, Tuolumne and Humboldt files. Operator (permittee) names
are kept, as in normalize_slo.py. The raw .xlsx files are git-ignored and stay off-repo; this
script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_amador.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calagpermits_common as C

OUT = os.path.join(HERE, 'amador')
ROSTER = os.path.join(HERE, 'amador-2022-2026.csv')

# Site and NOI exports carry a permit number; the roster is built from them (and from the monthly
# summary). The restricted-material permit list has no permit-number column, so it is cleaned
# separately below and does not feed the roster.
JOBS = [
    dict(src='1Permits 2020-2026.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='amador-permit-sites.csv'),
    dict(src='NOI Amador 2020-2026.xlsx', sheet='NoticeOfIntent', kind='noi', out='amador-notice-of-intent.csv'),
    dict(src='MonthySummaryResults.xlsx', sheet='MonthySummaryResults', kind='monthly', out='amador-monthly-summary-2022-2026.csv'),
]

RMP_LIST = dict(src='Restricted Materials 2020 - 2026.xlsx', sheet='Permit Search Results', out='amador-rmp-permit-list.csv')


def rmp_list(raw_dir):
    """Cleaned restricted-material permit list (permittee, permit year, dates, employee/field-worker
    flags). Contact columns dropped; no permit number in the export, so no roster rows come from it."""
    hdr, rows = C.read_sheet(os.path.join(raw_dir, RMP_LIST['src']), RMP_LIST['sheet'])
    keep, n, hits = C.write_clean(hdr, rows, C.CONTACT, os.path.join(OUT, RMP_LIST['out']))
    oi = hdr.index('Operator')
    return {"source_sheet": RMP_LIST['sheet'], "rows_in": len(rows), "rows_out": n,
            "columns_dropped": [h for h in hdr if h in C.CONTACT], "columns_kept": len(keep),
            "scrubbed_cells": hits, "names_withheld_rows": 0, "permits": "no permit number in this export",
            "distinct_operator_names": len({r[oi].upper() for r in rows if r[oi]}),
            "test_rows_kept_as_delivered": sum(1 for r in rows if 'TEST' in r[oi].upper().split()),
            "by_year": C.year_counts(hdr, rows, 'Permit Year')}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python normalize_amador.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]")
    raw = sys.argv[1]
    dpr = sys.argv[sys.argv.index("--dpr") + 1] if "--dpr" in sys.argv else None
    summary = C.run('Amador', '03', JOBS, raw, OUT, ROSTER, dpr)
    summary["files"][RMP_LIST['out']] = rmp_list(raw)
    print('Amador', RMP_LIST['out'], summary["files"][RMP_LIST['out']]["rows_out"], "rows", flush=True)
    json.dump(summary, open(os.path.join(OUT, "normalize_summary.json"), "w"), indent=1)
