#!/usr/bin/env python3
"""Colusa County Agricultural Commissioner: permit sites, NOIs and monthly summaries.

Three CalAgPermits exports: Permit Search (PermitSiteCommSearchResults sheet, permit years 2020-2026),
  Notice of Intent (2021-2026) and Monthly Summary (2021-2026).

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_colusa.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

# Permittee name withheld: the permittee is a person whose name matches a county user on the
# export's Search Criteria sheet, so it is treated as staff-identifying and not committed.
WITHHOLD = {'0600002'}

JOBS = [
    dict(src='PermitSearchResults (55).xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='colusa-2020-2026-permit-site-commodity.csv'),
    dict(src='NoticeOfIntent (51).xlsx', sheet='NoticeOfIntent', kind='noi', out='colusa-notice-of-intent-2021-2026.csv'),
    dict(src='MonthySummaryResults (7).xlsx', sheet='MonthySummaryResults', kind='monthly', out='colusa-monthly-summary-2021-2026.csv'),
]

if __name__ == "__main__":
    cli('Colusa', '06', JOBS, os.path.join(HERE, 'colusa'), os.path.join(HERE, 'colusa-2020-2026.csv'), WITHHOLD)
