#!/usr/bin/env python3
"""Calaveras County Agricultural Commissioner: operator-ID and restricted-material permit sites,
restricted-material site conditions, and NOIs.

Three CalAgPermits exports: 'Operator IDs_RMPs_Sites_Commodities' (PermitSiteCommSearchResults sheet;
  operator-ID and restricted-material permit sites in one workbook, told apart by Permit Type),
  'RMP_Sites_Conditions' (SitesConditionsSearchResults sheet; one row per site and condition code) and
  NOI (NoticeOfIntent sheet). A fourth file, the county's permit-condition text (a PDF), is
  reference only and is not read here.

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), no 'Search Criteria' sheet is read, and
stray emails, phone numbers and street addresses in kept columns are blanked. Location Narrative,
Site Name and Site Location are free-text site descriptions (street addresses, road descriptions,
parcel and licence numbers) and are dropped entirely, as in the Tuolumne and Humboldt files.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_calaveras.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

# Left out of the roster only (its site rows stay as delivered): a test account the county
# lists as a placeholder.
EXCLUDE = {'0500000'}

JOBS = [
    dict(src='Operator IDs_RMPs_Sites_Commodities.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='calaveras-permit-sites.csv'),
    dict(src='RMP_Sites_Conditions.xlsx', sheet='SitesConditionsSearchResults', kind='site_conditions', out='calaveras-rmp-site-conditions.csv'),
    dict(src='NOI.xlsx', sheet='NoticeOfIntent', kind='noi', out='calaveras-notice-of-intent.csv'),
]

if __name__ == "__main__":
    cli('Calaveras', '05', JOBS, os.path.join(HERE, 'calaveras'), os.path.join(HERE, 'calaveras-2017-2027.csv'), (), EXCLUDE)
