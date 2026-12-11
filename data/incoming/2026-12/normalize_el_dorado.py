#!/usr/bin/env python3
"""El Dorado County Agricultural Commissioner: permit use reports, NOIs and monthly summaries (request P010503).

CalAgPermits exports for El Dorado County: Permit Use Report (PermitUseReport sheet, 2024-2026),
  Notice of Intent (4 rows; the export has no header row, so the NOI layout is supplied below; it is the
  standard NOI layout without 'Environmental Changes') and Monthly Summary (2024-2026). The Alpine
  monthly summary from the same request is handled by normalize_alpine.py.

Personal contact and individual-identifier columns are dropped before anything is
written (see CONTACT in calagpermits_common.py), the 'Search Criteria' sheet is never
read, and stray emails, phone numbers and street addresses in kept columns are blanked.
Operator (permittee) names are kept, as in normalize_slo.py. The raw .xlsx files are
git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_el_dorado.py <raw folder> [--dpr <CDPR PUR 2025 extract csv>]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import cli

# NOI export without a header row: standard NOI layout minus 'Environmental Changes'
NOI_ELD = ['Permit #', 'Permitee', 'Site Number', 'Site District', 'Block ID', 'Site Location', 'Site Name', 'Meridian', 'Township', 'Range', 'Section', 'Application Date', 'Application Time', 'Commodity Code', 'Commodity', 'Planted Amount', 'Planted Units', 'EPA Reg No', 'Product Name', 'Restricted', 'Toxic To Bees', 'Registration Expired', 'Application Rate', 'Dilution', 'Quantity Used', 'Quantity Units', 'Treated Amount', 'Treated Units', 'Appl. Method', 'Fume Code', 'Target Pest', 'Applicator Name', 'Applicator License #', 'Applicator License Type', 'Applicator Address', 'Document #', 'Submitted By', 'Submitted Date', 'Entered By', 'TimeStamp Date', 'TimeStamp Time', 'Rpt Status', 'Sub Status', 'School Notify', 'Review Status', 'Reviewed By', 'Reviewed Date', 'Reviewed Time', 'Mitigated', 'Mitigation Notes', 'Source', 'Electronic NOI Submittal Waiver', '48/24 Hour Req. Met', 'Time Waiver Issued', 'Time Waiver Reason', 'Pre-Plant']

JOBS = [
    dict(src='PermitUseReport__13_.xlsx', sheet='PermitUseReport', kind='pur', out='el-dorado-permit-use-report-2024-2026.csv'),
    dict(src='NoticeOfIntent__2_.xlsx', sheet='NoticeOfIntent', kind='noi', out='el-dorado-notice-of-intent.csv', header=NOI_ELD),
    dict(src='MonthySummaryResults__13_.xlsx', sheet='MonthySummaryResults', kind='monthly', out='el-dorado-monthly-summary-2024-2026.csv'),
]

if __name__ == "__main__":
    cli('El Dorado', '09', JOBS, os.path.join(HERE, 'el-dorado'), os.path.join(HERE, 'el-dorado-2024-2026.csv'))
