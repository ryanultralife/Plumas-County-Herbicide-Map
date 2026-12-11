#!/usr/bin/env python3
"""Placer County Agricultural Commissioner: permit use reports, NOIs and monthly summaries (Dec 2026 release).

Three CalAgPermits exports released 2026-12-09 as the county's final response:
  AgPURs (PermitUseReport sheet; no application dates in this export), NOIs (NoticeOfIntent sheet,
  2024-2026) and MSPURs (MonthySummaryResults sheet, monthly non-production summaries, 2024-2026).

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_placer.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

# Permittee name withheld: the permittee is a person whose name matches a county user on the
# export's Search Criteria sheet, so it is treated as staff-identifying and not committed.
WITHHOLD = {'312573A'}

JOBS = [
    dict(src='Response to PRA - SprayMap AgPURs.xlsx', sheet='PermitUseReport', kind='pur', out='placer-ag-permit-use-report.csv'),
    dict(src='Response to PRA - SprayMap NOIs.xlsx', sheet='NoticeOfIntent', kind='noi', out='placer-ag-notice-of-intent-2024-2026.csv'),
    dict(src='Response to PRA - SprayMap PRA MSPURs.xlsx', sheet='MonthySummaryResults', kind='monthly', out='placer-monthly-summary-2024-2026.csv'),
]

if __name__ == "__main__":
    cli('Placer', '31', JOBS, os.path.join(HERE, 'placer'), os.path.join(HERE, 'placer-2024-2026.csv'), WITHHOLD)
