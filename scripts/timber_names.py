"""Public timberland operator labels.

Private individuals, couples, family trusts, family companies, and
"c/o <person>" names are grouped as Private landowners. Companies,
agencies, nonprofits, and universities keep a published name. A mixed
owner string is classified one co-owner at a time, so a company does not
keep a private co-owner's name on the page. Obvious spelling variants of
one company are merged. A missing published name stays Unknown.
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

# Nonprofit and community land trusts stay named. A land trust named for a
# person or family is grouped with private landowners.
KEEP_TRUST = re.compile(r"FOREST TRUST|LAND TRUST|CONSERVATION|COMMUNITY|REGIONAL", re.I)
FAMILY = re.compile(r"\bFAMILY\b|\bESTATE\b|\bIRREVOCABLE TRUST\b", re.I)
LEGAL_SUFFIX = re.compile(
    r"^(LLC|L\.L\.C\.?|INC\.?|INCORPORATED|LP|LLP|LTD\.?|CO\.?|CORP\.?|CORPORATION)$",
    re.I,
)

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


def split_owners(name):
    """Split a co-owner string without breaking 'Company, LLC'."""
    text = clean_name(name)
    text = re.sub(r"\s+ET\s+AL\.?$", "", text, flags=re.I).strip(" ,")
    text = re.sub(r"\s*&\s*PARTNER$", "", text, flags=re.I).strip(" ,")
    if not text:
        return []
    parts = []
    for chunk in re.split(r"\s*;\s*", text):
        buf = ""
        for bit in [b.strip() for b in chunk.split(",")]:
            if not bit:
                continue
            if buf and LEGAL_SUFFIX.match(bit):
                buf = buf + ", " + bit
            elif buf:
                parts.append(buf)
                buf = bit
            else:
                buf = bit
        if buf:
            parts.append(buf)
    return parts


def is_private(name):
    text = clean_name(name)
    if not text or text.upper() == "UNKNOWN":
        return False
    upper = text.upper()
    if FAMILY.search(upper) and not KEEP_TRUST.search(upper):
        return True
    if "LAND TRUST" in upper and not re.search(r"CONSERVATION|COMMUNITY|REGIONAL|FOREST", upper):
        prefix = re.sub(r"\bLAND TRUST\b", "", upper).strip(" ,")
        words = [w for w in prefix.split() if w]
        if len(words) == 1 and re.fullmatch(r"[A-Z.'-]+", words[0]):
            return True
    if KEEP_TRUST.search(upper) and "FAMILY" not in upper:
        return False
    if "C/O" in upper:
        before = upper.split("C/O", 1)[0]
        if not ORG.search(before):
            return True
    if "TRUST" in upper and not KEEP_TRUST.search(upper):
        return True
    # "Person for Ranch Partnership" names the person first.
    if re.search(r"\bFOR\b", upper):
        before = re.split(r"\bFOR\b", text, maxsplit=1, flags=re.I)[0]
        if before and is_private(before):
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


def label_one(name):
    text = clean_name(name)
    if not text:
        return "Unknown"
    if re.search(r"PRIVATE INDIVIDUAL|WITHHELD", text, re.I):
        return "Private landowners"
    text = re.sub(r"\s+C/O\s+.*$", "", text, flags=re.I).strip(" ,")
    if not text:
        return "Private landowners"
    for pattern, label in MERGES:
        if pattern.search(text):
            return label
    if is_private(text):
        return "Private landowners"
    return text


def operator_key(name):
    """Match key for obvious company spelling, suffix, and case variants."""
    text = public_label(name)
    if text in ("", "Unknown", "Private landowners"):
        return text or "Unknown"
    upper = text.upper().replace("&", " AND ")
    upper = upper.replace("GRREEN DIAMOND", "GREEN DIAMOND")
    upper = re.sub(r"[^A-Z0-9 ]+", " ", upper)
    upper = re.sub(r"\s+", " ", upper).strip()
    upper = re.sub(r"^(CA|CALIFORNIA)\s+", "", upper)
    upper = re.sub(r"\bCALIF\b", "CALIFORNIA", upper)
    upper = re.sub(r"\bCO\b", "COMPANY", upper)
    upper = re.sub(r"\bCORP\b", "CORPORATION", upper)
    upper = re.sub(r"\bINC\b", "INCORPORATED", upper)
    return upper


def display_operator(name):
    """Published operator label used on the plan popup."""
    text = public_label(name)
    if not text or text == "Unknown":
        return "Operator not identified"
    if text == "Private landowners":
        return "Private landowners"
    merged = {label for _, label in MERGES}
    if text in merged:
        return text
    return operator_key(text)


def public_label(name):
    parts = split_owners(name)
    if not parts:
        return "Unknown"
    labels = []
    saw_private = False
    for part in parts:
        label = label_one(part)
        if label == "Private landowners":
            saw_private = True
            continue
        if label == "Unknown":
            continue
        if label not in labels:
            labels.append(label)
    if labels and saw_private:
        labels.append("Private landowners")
    if labels:
        return "; ".join(labels)
    if saw_private:
        return "Private landowners"
    return "Unknown"
