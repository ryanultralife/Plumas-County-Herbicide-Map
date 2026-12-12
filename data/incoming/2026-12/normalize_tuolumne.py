#!/usr/bin/env python3
"""Tuolumne County Agricultural Commissioner: operator-ID and restricted-material permit sites, and NOIs.

Three CalAgPermits exports: 'Operator IDs_Sites_Commodities' and 'RMP_Sites_Commodities'
  (PermitSiteCommSearchResults sheets, operator-ID and restricted-material permit sites) and
  NOI (NoticeOfIntent sheet).

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_tuolumne.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='Operator IDs_Sites_Commodities.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='tuolumne-oin-permit-sites.csv'),
    dict(src='RMP_Sites_Commodities.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='tuolumne-rmp-permit-sites.csv'),
    dict(src='NOI.xlsx', sheet='NoticeOfIntent', kind='noi', out='tuolumne-notice-of-intent.csv'),
]

if __name__ == "__main__":
    cli('Tuolumne', '55', JOBS, os.path.join(HERE, 'tuolumne'), os.path.join(HERE, 'tuolumne-2019-2026.csv'))
