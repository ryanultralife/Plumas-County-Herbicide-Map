#!/usr/bin/env python3
"""San Diego County Agriculture, Weights and Measures (roadside vegetation program):
CalAgPermits monthly summary export, permit 37N0343, rights-of-way use, 2021-2026.

One 'MonthySummaryResults' sheet. Same conventions as normalize_amador.py: the shared helper
reads only the data sheet, drops license-holder and staff columns, scrubs stray emails, phones and
street addresses, and writes a one-row-per-permit roster. Nothing is geocoded.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_san_diego_pw.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

JOBS = [
    dict(src='MSPURs for 37N0343 COSD AWM Code 40 1-1-2021 to 10-31-2026 as of 12-4-2026.xlsx',
         sheet='MonthySummaryResults', kind='monthly', out='san-diego-pw-monthly-summary-2021-2026.csv'),
]

if __name__ == "__main__":
    cli('San Diego', '37', JOBS, os.path.join(HERE, 'san-diego-pw'), os.path.join(HERE, 'san-diego-pw-2021-2026.csv'))
