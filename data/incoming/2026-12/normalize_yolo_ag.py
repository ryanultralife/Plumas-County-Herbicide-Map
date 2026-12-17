#!/usr/bin/env python3
"""Yolo County Department of Agriculture: non-ag / non-production monthly summaries (request item 4).

One CalAgPermits Monthly Summary export (report type MONTHLY_NON_PROD_AG, sheet
MonthySummaryResults, 2020 to 2026) released 2026-12-16 as item 4 of tracker row yolo-ag-sites.

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT and MONTHLY_EXTRA in calagpermits_common.py: license holder,
operator, structural pest control stamp, submitted-by and entered-by users), the
'Search Criteria' sheet is never read, and stray emails, phone numbers and street
addresses in kept columns are blanked. Permittee names are kept. The raw .xlsx is
git-ignored and stays off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_yolo_ag.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

# Placeholder/test permit (permittee 'RUBBLE, BARNEY'): left out of the roster; its rows stay as delivered.
EXCLUDE = {'0000000'}

JOBS = [
    dict(src='Request_Item_4.xlsx', sheet='MonthySummaryResults', kind='monthly',
         out='yolo-monthly-summary-nonprod-2020-2026.csv'),
]

if __name__ == "__main__":
    cli('Yolo', '57', JOBS, os.path.join(HERE, 'yolo-ag'), os.path.join(HERE, 'yolo-2020-2026.csv'), exclude=EXCLUDE)
