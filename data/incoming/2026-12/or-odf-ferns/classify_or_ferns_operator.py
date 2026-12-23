import re
WITHHELD = "Private individual (withheld)"

# Explicit organization / agency names that carry no generic organization word.
ORG_EXACT = {
    "sierra pacific", "wilbur ellis", "stimson lumber", "seneca jones",
    "campbell global", "stewardship division", "swanson brothers",
    "deer island tree farm", "aibonito evergreens", "nwor tree farm",
    "tl reforestation", "littlejohn logging", "mt. saint helens reforestation",
    "freres timber", "portland",
}
# Organization / agency / tribal marker words.
ORG_WORDS = re.compile(
    r"\b(inc|llc|llp|lp|corp|corporation|co|company|ltd|companies|tree farms?|interests|"
    r"forest|forests|forestry|timber|timberland|timberlands|lumber|logging|reforestation|silviculture|"
    r"resources|resource|management|mgmt|products|industries|enterprises|holdings|holding|invest|investment|"
    r"properties|landco|farms|ranch|nursery|helicopter|helicopters|aviation|services|contracting|consulting|"
    r"department|dept|division|district|bureau|agency|odf|state|county|city|swcd|council|tribe|tribal|"
    r"nation|band|indian|blm|usfs|federal|authority|association|assoc|society|foundation|trust|"
    r"insurance|reit|llc\.|group|partners|ownership|notifier|account|office|weyerhaeuser|stimson)\b",
    re.I)
# Short internal codes used by timber companies / agencies for their own FERNS accounts.
CODE_RE = re.compile(r"^(RRC|WY|WTHI|WYTHI|WYNR|WY\b|HRC|GLTC|RCT3?|ULT|MSHC|MBG|FLCO|MTI|CLR|OTC|JC_Campbell)\b", re.I)
CODE_ANY = re.compile(r"\b(WTHI|WYTHI|RRC|HRCForestry|MIDCOASTFORESTRY|HRC|team wy)\b", re.I)
AGENCY_RE = re.compile(r"\b(ODF|SWCD|State Forests?|County|District|Stewardship Division|NOAP Columbia City|West Oregon District)\b", re.I)
# Personal trust / estate markers: treat as private individuals.
PRIVATE_MARK = re.compile(r"\b(family trust|living trust|revocable|estate of|trustee)\b", re.I)

def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip())

def classify(name):
    s = norm(name)
    if not s or s.lower() == "none":
        return "blank", None
    low = s.lower().rstrip(".")
    if PRIVATE_MARK.search(s):
        return "private", WITHHELD
    if low in ORG_EXACT or ORG_WORDS.search(s) or CODE_RE.search(s) or CODE_ANY.search(s) or AGENCY_RE.search(s):
        return "org", s
    if re.fullmatch(r"(?i)oo oo", s):
        return "placeholder", "Unknown operator (not named)"
    return "private", WITHHELD

# One business operator value had a personal contact name appended after the
# business name. Store only the business name. The match is by prefix so the
# contact name itself is not written in this file.
CONTACT_PREFIX = "mt. saint helens reforestation"
_classify = classify
def classify(name):
    k, v = _classify(name)
    key = norm(name).lower()
    if k == "org" and key.startswith(CONTACT_PREFIX) and key != CONTACT_PREFIX:
        return k, "Mt. Saint Helens Reforestation"
    return k, v
