#!/usr/bin/env python3
"""Humboldt County Agricultural Commissioner: permit sites and NOIs (request #26-1935).

Two CalAgPermits exports: Permits, Sites, and Commodities Extract (PermitSiteCommSearchResults sheet)
  and Notices of Intent Extract (NoticeOfIntent sheet).

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_humboldt.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

# Permittee name withheld: the permittee is an LLC named after a street address. The shared
# street-address pattern misses it because of an ordinal in the street name, so it is withheld here.
WITHHOLD = {'1200449'}

JOBS = [
    dict(src='Permits, Sites, and Commodities Extract.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='humboldt-permit-site-commodity.csv'),
    dict(src='Notices of Intent Extract.xlsx', sheet='NoticeOfIntent', kind='noi', out='humboldt-notice-of-intent.csv'),
]

if __name__ == "__main__":
    cli('Humboldt', '12', JOBS, os.path.join(HERE, 'humboldt'), os.path.join(HERE, 'humboldt-2019-2027.csv'), WITHHOLD)
