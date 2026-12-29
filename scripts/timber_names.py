"""Public timberland operator labels.

Private individuals, couples, family trusts, and "c/o <person>" names are
grouped as Private landowners. Companies, agencies, nonprofits, and
universities keep a published name. Obvious spelling variants of one
company are merged. A missing published name stays Unknown.
"""
from __future__ import annotations

import re

ORG = re.compile(
    r"\b(LLC|L\.L\.C|INC|INCORPORATED|COMPANY|COMPANIES|CORP|CORPORATION|"
    r"INDUSTRIES|IND\.?|TIMBER|FOREST|FORESTRY|FORESTS|USFS|USDA|CAL FIRE|"
    r"UNIVERSITY|COLLEGE|DISTRICT|COUNTY|SERVICE|ASSOCIATES|ASSOCIATION|"
    r"LEAGUE|CLUB|CONFERENCE|RANCH|FARMS?|FARM|MANAGEMENT|ENGINEERING|"
    r"REFORESTATION|SAWMILLS?|MINES|PRODUCTS|DEVELOPMENT|VINEYARDS|"
    r"EDISON|FUND|PARTNERS|NURSERY|DEMONSTRATION|CO\.|LTD|LP|LLP|"
    r"GROUP|RESOURCES?|LAND|TREE|WATERSHED|GROVE|GLOBAL|LOGGING|AGENCY|"
    r"TREELAND|WATER)\b",
    re.I,
)

# Nonprofit land trusts and similar organizations stay named.
KEEP_TRUST = re.compile(r"FOREST TRUST|LAND TRUST|CONSERVATION", re.I)

MERGES = (
    (re.compile(r"SIERRA PACIFIC", re.I), "Sierra Pacific Industries"),
    (re.compile(r"MENDOCINO REDWOOD", re.I), "Mendocino Redwood Company"),
    (re.compile(r"SOPER[-\s]?WHEELER", re.I), "Soper-Wheeler"),
    (re.compile(r"SILLER", re.I), "Siller Brothers"),
    (re.compile(r"CONSERVATION FUND", re.I), "The Conservation Fund"),
    (re.compile(r"COLLINS PINE", re.I), "Collins Pine Company"),
    (re.compile(r"BEATY", re.I), "W.M. Beaty & Associates"),
    (re.compile(r"CRANE MILLS", re.I), "Crane Mills"),
    (re.compile(r"REDWOOD EMPIRE SAWMILL", re.I), "Redwood Empire Sawmills"),
    (re.compile(r"\bCHY\b", re.I), "The CHY Company"),
    (re.compile(r"INGERSOLL TIMBER", re.I), "Ingersoll Timber Enterprises"),
    (re.compile(r"HUMBOLDT REDWOOD", re.I), "Humboldt Redwood Company"),
    (re.compile(r"GREEN DIAMOND", re.I), "Green Diamond Resource Company"),
    (re.compile(r"CAMPBELL GLOBAL", re.I), "Campbell Global"),
    (re.compile(r"\b(USFS|USDA|U\.S\. FOREST SERVICE|US FOREST SERVICE|NATIONAL FOREST)\b", re.I), "USDA Forest Service"),
)


def clean_name(name):
    text = str(name or "").replace("|", " ")
    text = re.sub(r"\s+", " ", text).strip(" ,")
    return text


def is_private(name):
    text = clean_name(name)
    if not text or text.upper() == "UNKNOWN":
        return False
    upper = text.upper()
    if KEEP_TRUST.search(upper) and "FAMILY" not in upper:
        return False
    if "C/O" in upper:
        # "c/o <person>" on a private or family holding. A company with a
        # care-of contact is still grouped here only when the published
        # name itself is a person or family; otherwise keep the company.
        before = upper.split("C/O", 1)[0]
        if not ORG.search(before):
            return True
    if "TRUST" in upper and not KEEP_TRUST.search(upper):
        return True
    if ORG.search(upper):
        return False
    if "&" in text or re.search(r"\bAND\b", upper):
        return True
    if "," in text and not ORG.search(text):
        return True
    parts = [p for p in re.split(r"\s+", text) if p]
    if 1 <= len(parts) <= 4 and all(re.fullmatch(r"[A-Za-z.'-]+", p) for p in parts):
        return True
    return False


def public_label(name):
    text = clean_name(name)
    if not text:
        return "Unknown"
    if re.search(r"PRIVATE INDIVIDUAL|WITHHELD", text, re.I):
        return "Private landowners"
    # Drop a care-of personal contact so the person is not newly named.
    text = re.sub(r"\s+C/O\s+.*$", "", text, flags=re.I).strip(" ,")
    if not text:
        return "Private landowners"
    for pattern, label in MERGES:
        if pattern.search(text):
            return label
    if is_private(text):
        return "Private landowners"
    return text
