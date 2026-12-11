#!/usr/bin/env python3
"""Ventura County Agricultural Commissioner: operator-ID and restricted-material permits (request #26-5467).

One CalAgPermits Permit Search export ('Permit Search Results' sheet, current permits, permit
  years 2020-2026). Permit-level only: no sites, commodities or use.

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_ventura.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='Current 2020-2026 opid & restricted materials.xlsx', sheet='Permit Search Results', kind='permits', out='ventura-2020-2026-permits.csv'),
]

if __name__ == "__main__":
    cli('Ventura', '56', JOBS, os.path.join(HERE, 'ventura'), os.path.join(HERE, 'ventura-2020-2026.csv'))
