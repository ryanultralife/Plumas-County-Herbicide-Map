#!/usr/bin/env python3
"""Solano County Agricultural Commissioner: permits, sites and commodities; permit conditions; NOIs.

Three CalAgPermits exports, 2020-2026: Permits, Sites, Commodities (PermitSiteCommSearchResults sheet),
  Permits, Conditions (PermitConditionsSearchResults sheet) and Notice of Intent.

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_solano.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='Permits, Sites, Commodities 2020-2026.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='solano-2020-2026-permit-site-commodity.csv'),
    dict(src='Permits, Conditions 2020-2026.xlsx', sheet='PermitConditionsSearchResults', kind='conditions', out='solano-2020-2026-permit-conditions.csv'),
    dict(src='Notice of Intent 2020-2026.xlsx', sheet='NoticeOfIntent', kind='noi', out='solano-notice-of-intent-2020-2026.csv'),
]

if __name__ == "__main__":
    cli('Solano', '48', JOBS, os.path.join(HERE, 'solano'), os.path.join(HERE, 'solano-2020-2026.csv'))
