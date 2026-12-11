#!/usr/bin/env python3
"""Amador County Agricultural Commissioner: monthly summary export.

One CalAgPermits Monthly Summary export (52 rows, one permit, 2022-2026).

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_amador.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='MonthySummaryResults.xlsx', sheet='MonthySummaryResults', kind='monthly', out='amador-monthly-summary-2022-2026.csv'),
]

if __name__ == "__main__":
    cli('Amador', '03', JOBS, os.path.join(HERE, 'amador'), os.path.join(HERE, 'amador-2022-2026.csv'))
