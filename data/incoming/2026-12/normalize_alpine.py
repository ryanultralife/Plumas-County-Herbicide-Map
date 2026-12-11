#!/usr/bin/env python3
"""Alpine County monthly summaries, from El Dorado County request P010503.

El Dorado's Agricultural Commissioner also serves Alpine County. One CalAgPermits Monthly Summary
  export (2024-2026). The county says Alpine has no current agricultural PURs or NOIs.

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_alpine.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='MonthySummaryResults_Alpine.xlsx', sheet='MonthySummaryResults', kind='monthly', out='alpine-monthly-summary-2024-2026.csv'),
]

if __name__ == "__main__":
    cli('Alpine', '02', JOBS, os.path.join(HERE, 'alpine'), os.path.join(HERE, 'alpine-2024-2026.csv'))
