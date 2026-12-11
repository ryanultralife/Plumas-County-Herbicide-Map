#!/usr/bin/env python3
"""San Bernardino County Agriculture/Weights & Measures: RMP and OIN permit sites, and its own monthly summaries.

Three CalAgPermits exports: 'RMP locations' and 'OIN locations' (PermitSiteCommSearchResults sheets,
  restricted-material and operator-ID permit sites) and the department's own monthly summary
  (permit 3600010, rights-of-way, 2020-2026).

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_san_bernardino.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='RMP locations.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='san-bernardino-rmp-permit-sites.csv'),
    dict(src='OIN locations.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='san-bernardino-oin-permit-sites.csv'),
    dict(src='San Bernardino County Dept. of Agriculture Weights & Measures PURS.xlsx', sheet='MonthySummaryResults', kind='monthly', out='san-bernardino-awm-monthly-summary-2020-2026.csv'),
]

if __name__ == "__main__":
    cli('San Bernardino', '36', JOBS, os.path.join(HERE, 'san-bernardino'), os.path.join(HERE, 'san-bernardino-2024-2028.csv'))
