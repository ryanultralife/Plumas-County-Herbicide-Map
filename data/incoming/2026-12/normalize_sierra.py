#!/usr/bin/env python3
"""Sierra County (Plumas-Sierra Counties Department of Agriculture): operator-ID and
restricted-material permit sites and commodities.

One CalAgPermits export, 'PermitSearchResults-Redacted' (PermitSiteCommSearchResults sheet;
operator-ID and restricted-material permit sites in one workbook, told apart by Permit Type),
plus a 'Search Criteria' sheet that names the county export user and is never read. The
response letter and a one-page notice of intent (PDFs) are reference only and are not read here.

Despite the file name, only the Email column was blanked by the county: Agent Name, mailing
and physical addresses, phones and fax are still filled in. Personal contact and
individual-identifier columns are dropped before anything is written (see CONTACT in
calagpermits_common.py), and stray emails, phone numbers and street addresses in kept columns
are blanked. Location Narrative and Site Name are free-text site descriptions (street
addresses, road descriptions) and are dropped entirely, as in the Calaveras, Tuolumne and
Humboldt files. Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx
stays off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_sierra.py <raw folder> [--dpr <CDPR PUR extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='PermitSearchResults-Redacted.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='sierra-permit-sites.csv'),
]

if __name__ == "__main__":
    cli('Sierra', '46', JOBS, os.path.join(HERE, 'sierra'), os.path.join(HERE, 'sierra-2023-2026.csv'))
