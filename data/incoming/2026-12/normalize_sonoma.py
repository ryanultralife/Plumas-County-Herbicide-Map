#!/usr/bin/env python3
"""Sonoma County Agricultural Commissioner: permit sites and NOIs.

Two CalAgPermits exports: PermitSearchResults (PermitSiteCommSearchResults sheet, permit years
  2017-2028, mostly 2020-2026) and NoticeOfIntent (2020-2026).

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_sonoma.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='PermitSearchResults (6).xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='sonoma-permit-site-commodity.csv'),
    dict(src='NoticeOfIntent.xlsx', sheet='NoticeOfIntent', kind='noi', out='sonoma-notice-of-intent-2020-2026.csv'),
]

if __name__ == "__main__":
    cli('Sonoma', '49', JOBS, os.path.join(HERE, 'sonoma'), os.path.join(HERE, 'sonoma-2017-2028.csv'))
