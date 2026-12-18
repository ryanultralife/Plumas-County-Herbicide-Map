#!/usr/bin/env python3
"""Normalize San Diego County Ag #26-7881 supplemental direct-submitted NOI release.

Reads the 274 direct-submitted Notice of Intent (NOI) files (272 PDFs, 1 DOCX, 1 DOC)
from the CPRA #26-7881 supplemental release, extracts structured NOI fields via
embedded PDF text, AcroForm widgets, DOCX/DOC parsing, and Tesseract OCR, applies
strict public-repo privacy scrubbing, checks overlap against the existing San Diego
CalAgPermits NOI export, and writes deterministic, reproducible outputs under
data/incoming/2026-12/san-diego/.

Classification: planned notices of intent (reference_or_monitoring_only).
NOT confirmed pesticide applications and NOT loadable into public.applications.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Privacy & Entity Classification Rules
# ---------------------------------------------------------------------------

# Business / public agency / ranch / farm entity markers (allowed in public repo)
ENTITY_KEYWORDS = re.compile(
    r"\b("
    r"inc\.?|llc|l\.l\.c\.?|corp\.?|corporation|co\.?|company|ltd\.?|lp|llp|"
    r"ranch|ranches|farm|farms|vineyard|vineyards|grove|groves|orchard|orchards|"
    r"nursery|nurseries|growers|brothers|bros\.?|sons|agricultural|agriculture|ag\b|"
    r"pest|control|services|service|termite|management|solutions|environments|"
    r"lawncare|tree|landscape|landscaping|vertebrate|gopher|patrol|purcor|aardvark|knockout|"
    r"golf|club|country\s+club|resort|cemetery|memorial|park|parks|recreation|"
    r"school|schools|elementary|elem\.?|middle|high\s+school|unified|district|usd|"
    r"city\s+of|county\s+of|san\s+diego|dept\.?|department|sheriff|wildlife|fish|"
    r"state\s+of|california|caltrans|awm|ipc|authority|agency|water|irrigation|"
    r"league|soccer|youth|association|hoa|foundation|university|college|church|"
    r"open\s+space|municipal|regional|botanic|garden|gardens|zoo|safari"
    r")\b",
    re.I,
)

# Generic "Last, First" personal-name detector (used when no business/agency/ranch keyword is present)
LAST_FIRST_RE = re.compile(r"^[A-Z][a-zA-Z'\-]+,\s+[A-Z][a-zA-Z'\-]+(?:\s+[A-Z]\.?)?(?:\s|$)")

# Permit-to-canonical-entity lookup for San Diego County permits appearing in this release
# (Derived solely from business/public-agency/ranch names verified in the NOI forms & public permit roster;
# private individual permits are explicitly mapped to Private landowner (withheld).)
PRIVATE_PERMITS = {
    "37P6271",  # Private individual
    "37P3860",  # Private individual
    "37P8104",  # Private individual
}

KNOWN_PERMIT_ENTITIES = {
    "37N0438": "County of San Diego Dept of Parks & Recreation",
    "37N0343": "County of San Diego Dept of Agriculture, Weights & Measures",
    "37N1223": "Home of Peace Cemetery",
    "37R0891": "Aardvark Ant & Pest Control Inc.",
    "37R0009": "Agricultural Pest Control Services",
    "37R7202": "Knockout Pest Control & Termite Inc.",
    "37R6302": "Purcor Pest Solutions",
    "37R0801": "Perma-Green Lawncare",
    "37N0702": "Lomas Santa Fe Country Club",
    "37N0620": "Del Mar Country Club",
    "37N1001": "Pauma Valley Country Club",
    "37N5737": "Maderas Golf Club",
    "37N6117": "California Dept of Fish & Wildlife",
    "37N9313": "City of Chula Vista Open Space",
    "37P4412": "Rocky H Ranch",
    "37P8241": "Moody Creek Vineyards",
    "37P8536": "Demler Brothers",
    "37P9396": "A & G Tree Co., Inc.",
}

# Known OCR typo corrections for permit numbers in this release
PERMIT_OCR_FIXES = {
    "37R0691": "37R0891",
    "37R0881": "37R0891",
    "B7P8536": "37P8536",
    "37NO438": "37N0438",
    "37NO343": "37N0343",
    "37N043B": "37N0438",
}

STREET_ADDR_RE = re.compile(
    r"\b\d{2,6}\s+[A-Za-z0-9.#\-]+(?:\s+[A-Za-z0-9.#\-]+){0,4}\s+"
    r"(?:Ave|Avenue|Rd|Road|St|Street|Dr|Drive|Ln|Lane|Blvd|Boulevard|Way|Ct|Court|"
    r"Pkwy|Parkway|Hwy|Highway|Cir|Circle|Pl|Place|Ter|Terrace)\b[^,;\n]*(?:,\s*[A-Za-z\s]+,?\s*(?:CA\s*)?\d{5}(?:-\d{4})?)?",
    re.I,
)
PHONE_RE = re.compile(r"(?:\(\d{3}\)|\b\d{3})[-.\s]?\d{3}[-.\s]?\d{4}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
LICENSE_RE = re.compile(r"\b(?:QAL|QAC|PCA|PAC|PCM)\s*[:#]?\s*[A-Z0-9\-]+\b", re.I)

# Known product/EPA patterns for reliable extraction from both text and OCR
KNOWN_EPA_PRODUCTS = [
    ("53883-23", "Control Solutions Martins Gopher Bait 50 (Strychnine)"),
    ("5042-34", "RCO Avalon Gopher Grain Bait (Strychnine)"),
    ("5042-32", "RCO Omega Gopher Grain Bait (Strychnine)"),
    ("12455-102-3240", "Motomco/Bell Labs ZP Zinc Phosphide Bait"),
    ("12455-102", "ZP Zinc Phosphide Bait"),
    ("72939-1", "Pestcon Fumitoxin (Aluminum Phosphide)"),
    ("72959-1", "Fumitoxin (Aluminum Phosphide)"),
    ("70506-13", "Weevil-Cide Tablets (Aluminum Phosphide)"),
    ("36029-10", "Wilco Zinc Ag Bait (Zinc Phosphide)"),
    ("36029-20", "Wilco Ground Squirrel Bait"),
    ("7173-218", "Hombre Mini-Blocks (Difethialone)"),
    ("5785-41", "Meth-O-Gas Q (Methyl Bromide)"),
    ("1015-78", "Phostoxin (Aluminum Phosphide)"),
]

KEYWORDS_RE = re.compile(
    r"\b(notice|intent|permit|california|county|application|pesticide|date|site|"
    r"product|acres|park|school|san|diego|restricted|material|applicator|fumig|"
    r"gopher|district|cemetery|golf|club|ranch|farm|pounds|tablets|ounces|approved|denied|commercial)\b",
    re.I,
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def scrub_text(s: str) -> str:
    """Remove street addresses, phones, emails, personal license numbers, and personal names."""
    if not s:
        return ""
    out = s
    out = EMAIL_RE.sub("", out)
    out = PHONE_RE.sub("", out)
    out = LICENSE_RE.sub("", out)
    out = STREET_ADDR_RE.sub("", out)
    # Strip any standalone "Last, First" personal prefix before DBA
    out = re.sub(r"^[A-Z][a-zA-Z'\-]+,\s+[A-Z][a-zA-Z'\-]+\s+DBA\s+", "", out, flags=re.I)
    out = re.sub(r"\s+", " ", out).strip(" ,;:-/|")
    return out


def clean_agency_name(s: str) -> str:
    """Strip OCR checkmark/bullet noise and normalize common OCR typos on public agency/entity names."""
    if not s:
        return ""
    out = re.sub(r"^[\W_\d]+", "", s).strip()
    out = re.sub(
        r"^(?:[A-Za-z]{1,2}|UV|JV|VA|rw\s+cy|t\s+an\)|SitoH|VGity|yjeww)\s+(?=(?:City|County|San\s+Diego|Padre|Lakeside|Ramona|Sweetwater|Cesar|Crown|Christian|Valencia|Rios|Bios|Chula|The\s+Native|Native|Grove|Otay|of\s+San\s+Diego))",
        "",
        out,
        flags=re.I,
    ).strip()
    if out.lower().startswith("of san diego"):
        out = "City " + out
    if out.lower().startswith("vgity of"):
        out = "City of" + out[8:]
    if out.lower().startswith("bios canyon"):
        out = "Rios Canyon" + out[11:]
    replacements = [
        ("Municiple", "Municipal"),
        ("E} Cajon", "El Cajon"),
        ("Flementary", "Elementary"),
        ("Chayez", "Chavez"),
        ("Schoo]", "School"),
        ("The Native Oaks Golf Club (Woods Valley Golf Club", "Native Oaks Golf Club (Woods Valley)"),
    ]
    for old, new in replacements:
        out = out.replace(old, new)
    if re.search(r"NOI\s+Denied\s+for\s+Old\s+Poway\s+Park", out, re.I):
        out = "City of Poway"
    return out.strip(" ,;:-/|")


def sanitize_filename_label(fn: str) -> tuple[str, bool]:
    """Create a privacy-scrubbed manifest label from a raw filename.

    Strips private individual surnames and county staff initials while keeping
    public entity/company names, date cues, and approval/denial markers.
    Returns (sanitized_label, privacy_redacted_bool).
    """
    stem = Path(fn).stem
    redacted = False

    # Replace leading "Last, First DBA <Entity>" with "<Entity>" (keeping ranch/business name)
    m_dba = re.match(r"^[A-Z][a-zA-Z'\-]+,\s+[A-Z][a-zA-Z'\-]+\s+DBA\s+(.+)$", stem, re.I)
    if m_dba:
        stem = m_dba.group(1).strip()
        redacted = True
    # Replace leading "Last, First ..." private landowner filename with generic label
    elif LAST_FIRST_RE.match(stem) and not ENTITY_KEYWORDS.search(stem.split(" ")[0]):
        stem = re.sub(r"^[A-Z][a-zA-Z'\-]+,\s+[A-Z][a-zA-Z'\-]+", "private-landowner", stem)
        redacted = True

    # Strip trailing inspector initials (e.g., _TRH, _SF, _FA, _JZ, _MB, _BJ, _DD, _HH, _KC, _JB, _cg, _rl, .NW, etc.)
    # while preserving "Denied" if present
    denied = bool(re.search(r"\bdenied\b", stem, re.I))
    stem = re.sub(r"\bdenied\b", "", stem, flags=re.I).strip(" _-.")
    new_stem = re.sub(r"(?:[_\s.\-])(?:TRH|SPF|SF|FA|JZ|MB|BJ|DD|HH|KC|JB|CG|RL|NW|SL|NT|PN|DG|AA|EG|AM|GH|AJ|NJT)$", "", stem, flags=re.I).strip(" _-.")
    if new_stem != stem:
        redacted = True
        stem = new_stem
    # Also strip a second trailing initial token if e.g. "_hh" appeared before "Denied"
    new_stem2 = re.sub(r"(?:[_\s.\-])(?:TRH|SPF|SF|FA|JZ|MB|BJ|DD|HH|KC|JB|CG|RL|NW|SL|NT|PN|DG|AA|EG|AM|GH|AJ|NJT)$", "", stem, flags=re.I).strip(" _-.")
    if new_stem2 != stem:
        redacted = True
        stem = new_stem2

    if denied:
        stem = f"{stem} [Denied]"

    # Normalize whitespace and punctuation to clean slug-like label
    stem = re.sub(r"\s+", " ", stem).strip(" _-.,")
    return stem, redacted


def normalize_permit(raw: str) -> str:
    p = raw.upper().strip()
    if p in PERMIT_OCR_FIXES:
        return PERMIT_OCR_FIXES[p]
    # Fix O->0 in last 4 digits
    if len(p) == 7 and p[:2] == "37" and p[2].isalpha():
        p = p[:3] + p[3:].replace("O", "0")
    return PERMIT_OCR_FIXES.get(p, p)


def extract_permits(text: str) -> list[str]:
    found = []
    # Match 37X#### or B7P8536 OCR variant
    for m in re.finditer(r"\b(?:37|B7)[A-Z][0-9O]{4}\b", text, re.I):
        p = normalize_permit(m.group(0))
        if re.match(r"^37[A-Z]\d{4}$", p) and p not in found:
            found.append(p)
    return found


def classify_operator(name: str, permit: str, site_permits: dict[str, str]) -> tuple[str, bool]:
    """Return (clean_operator_name, is_private_withheld)."""
    if permit in PRIVATE_PERMITS:
        return "Private landowner (withheld)", True
    if permit in KNOWN_PERMIT_ENTITIES:
        return KNOWN_PERMIT_ENTITIES[permit], False

    # Check for DBA ranch entity vs private individual
    if name:
        if re.search(r"\bDBA\b", name, re.I):
            dba_part = re.sub(r"^.*?\bDBA\b\s*", "", name, flags=re.I).strip()
            if dba_part and ENTITY_KEYWORDS.search(dba_part):
                return dba_part, False
        if LAST_FIRST_RE.match(name) and not ENTITY_KEYWORDS.search(name):
            return "Private landowner (withheld)", True

    # Fall back to public permit-sites roster operator if it is a business/agency/ranch
    roster_op = site_permits.get(permit, "")
    candidate = scrub_text(name) if name else ""
    if not candidate and roster_op:
        candidate = roster_op

    if not candidate:
        return "", False

    # Check if candidate looks like a business/agency/ranch
    if ENTITY_KEYWORDS.search(candidate):
        # Strip any leading personal DBA prefix before DBA
        candidate = re.sub(r"^.*?\bDBA\b\s*", "", candidate, flags=re.I).strip()
        return candidate, False

    # If it looks like "LAST, FIRST" or a 2-3 word personal name without entity keywords -> withhold
    return "Private landowner (withheld)", True


def extract_products_and_epas(text: str) -> tuple[list[str], list[str]]:
    epas = []
    products = []
    # Scrub phone numbers and street/suite numbers before EPA matching
    cleaned = PHONE_RE.sub(" ", text)
    cleaned = STREET_ADDR_RE.sub(" ", cleaned)
    cleaned = re.sub(r"#\s*\d{2,4}-\d{1,4}", " ", cleaned)
    # Match EPA reg numbers (4-6 digit registrant prefix, e.g. 5042-32, 12455-102-3240, 53883-23, 72959-1, 36029-10, 7173-218, 1015-78)
    for m in re.finditer(r"\b(\d{4,6}-\d{1,5}(?:-(?:\d{2,6}|[A-Z]{2}))?)\b", cleaned):
        code = m.group(1).upper()
        parts = code.split("-")
        if len(parts[0]) == 4 and parts[0].startswith(("19", "20")):
            continue
        if len(parts[0]) == 5 and parts[0].startswith("92"):
            continue
        if code.startswith("2959-1"):
            code = "72959-1"
        if code == "53833-23":
            code = "53883-23"
        if code not in epas:
            epas.append(code)

    # Map known EPA prefixes to clean canonical product names
    tl = text.lower()
    for prefix, label in KNOWN_EPA_PRODUCTS:
        if any(e.startswith(prefix) for e in epas) or prefix in text:
            if label not in products:
                products.append(label)

    # Keyword fallbacks when EPA number was occluded/illegible in OCR
    kw_products = [
        ("strychnine", "Strychnine bait"),
        ("aluminum phosphide", "Aluminum Phosphide"),
        ("zinc phosphide", "Zinc Phosphide"),
        ("fumitoxin", "Fumitoxin (Aluminum Phosphide)"),
        ("phostoxin", "Phostoxin (Aluminum Phosphide)"),
        ("weevil-cide", "Weevil-Cide Tablets (Aluminum Phosphide)"),
        ("methyl bromide", "Methyl Bromide"),
        ("chloropicrin", "Chloropicrin"),
        ("2,4-d", "2,4-D"),
        ("glyphosate", "Glyphosate"),
        ("roundup", "Roundup (Glyphosate)"),
        ("triclopyr", "Triclopyr"),
        ("difethialone", "Difethialone"),
        ("diphacinone", "Diphacinone"),
        ("brodifacoum", "Brodifacoum"),
    ]
    if not products:
        for kw, label in kw_products:
            if kw in tl and label not in products:
                products.append(label)

    return products, epas


def extract_target_pest(text: str) -> str:
    tl = text.lower()
    pests = []
    for kw, label in [
        (r"\bgophers?\b|\bgopers?\b", "Gophers"),
        (r"\bsquirrels?\b", "Ground Squirrels"),
        (r"\brodents?\b", "Rodents"),
        (r"\brats?\b", "Rats"),
        (r"\bmice\b|\bmouse\b", "Mice"),
        (r"\bmoles?\b", "Moles"),
        (r"\bweeds?\b", "Weeds"),
        (r"\bcommodity\s+pests?\b", "Commodity Pests"),
    ]:
        if re.search(kw, tl) and label not in pests:
            pests.append(label)
    return "; ".join(pests)


def extract_app_method(text: str) -> str:
    # Check explicit CalAgPermits / form labels first
    m = re.search(r"App(?:lication)?\s*Method(?:/Fume\s*Code)?\s*[:\n]\s*(Ground|Fumigation|Air|Other)", text, re.I)
    if m:
        return m.group(1).title()
    tl = text.lower()
    if "fumigation" in tl or "methyl bromide" in tl or "weevil-cide" in tl:
        if "ground" not in tl:
            return "Fumigation"
    if re.search(r"(?:\[x\]|\[!\]|fx\]|\bchecked\b).*ground|\bground\s+vw\]|\bground\b", tl):
        return "Ground"
    return ""


def extract_plss(text: str) -> tuple[str, str, str, str]:
    """Extract (meridian, township, range, section) only when clearly labeled."""
    # Pattern 1: CalAgPermits web NOI layout
    m_sec = re.search(r"\bSection\s+([0-3]?\d)\b", text, re.I)
    m_twp = re.search(r"\bTownship\s+(\d{1,2}[NS])\b", text, re.I)
    m_rng = re.search(r"\bRange\s+(\d{1,2}[EW])\b", text, re.I)
    m_mer = re.search(r"\bMeridian\s+([SMH])\b", text, re.I)
    if m_twp and m_rng:
        sec = m_sec.group(1).zfill(2) if m_sec and 1 <= int(m_sec.group(1)) <= 36 else ""
        twp = m_twp.group(1).upper()
        rng = m_rng.group(1).upper()
        mer = m_mer.group(1).upper() if m_mer else "S"
        return mer, twp, rng, sec

    # Pattern 2: Compact San Diego PLSS string like "10S 02W" or "12S 04W"
    m_tr = re.search(r"\b(0?[89]|1[0-8])([NS])\s+(0?[1-8])([EW])\b", text)
    if m_tr:
        twp = f"{int(m_tr.group(1)):02d}{m_tr.group(2)}"
        rng = f"{int(m_tr.group(3)):02d}{m_tr.group(4)}"
        return "S", twp, rng, ""

    return "", "", "", ""


def extract_amount_units(text: str) -> tuple[str, str]:
    """Extract planned treated/planted amount and units as delivered (never convert)."""
    # Prefer Proposed Treated Area - Units
    m = re.search(
        r"Proposed\s+Treated\s+Area\s*-\s*Units\s*[:\n]\s*([\d,]+(?:\.\d+)?)\s*(ACRES?|SQUARE\s+FEET|SQ\.?\s*FT\.?|CUBIC\s+FEET|CU\.?\s*FT\.?|UNITS?)",
        text, re.I
    )
    if m:
        return m.group(1).replace(",", ""), m.group(2).upper()
    m = re.search(
        r"Planted\s+Area\s*-\s*Units\s*[:\n]\s*([\d,]+(?:\.\d+)?)\s*(ACRES?|SQUARE\s+FEET|SQ\.?\s*FT\.?|CUBIC\s+FEET|CU\.?\s*FT\.?|UNITS?)",
        text, re.I
    )
    if m:
        return m.group(1).replace(",", ""), m.group(2).upper()
    m = re.search(r"\b([\d,]+(?:\.\d+)?)\s*(acres?|sq\.?\s*ft\.?|square\s+feet|cubic\s+feet)\b", text, re.I)
    if m:
        val = m.group(1).replace(",", "")
        try:
            if 0 < float(val) <= 50000:
                return val, m.group(2).lower()
        except ValueError:
            pass
    return "", ""


def extract_dates(text: str, filename: str) -> str:
    """Extract proposed application date(s) or period as delivered."""
    # CalAgPermits explicit line
    m = re.search(r"Date/Time\s+of\s+Proposed\s+Application\s*[:\n]\s*(\d{1,2}/\d{1,2}/\d{2,4})", text, re.I)
    if m:
        return m.group(1)
    # Application Period
    m = re.search(r"Application\s+Period\s*[:\s]+([0-9/\-\s]+\d{2,4})", text, re.I)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    # AWM IPC scheduled date
    m = re.search(r"Date\s+of\s+scheduled\s+application\(s\)\s*:\s*([A-Za-z]+\s+\d{1,2}(?:st|nd|rd|th)?,?\s*\d{4})", text, re.I)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    # Month + Year header (Ag Pest Control Services)
    m = re.search(r"\b(January|February|March|April|May|June|July|August|September|October|November|December),?\s+(202[0-6])\b", text, re.I)
    if m:
        return f"{m.group(1).title()} {m.group(2)}"
    # Fallback: date(s) from filename (e.g. 2022-03-08, 10.1-10.31.24, 1.15-1.31.25)
    m = re.search(r"(202\d-\d{2}-\d{2})", filename)
    if m:
        return m.group(1)
    m = re.search(r"(\d{1,2}[./-]\d{1,2}(?:[./-]\d{2,4})?(?:\s*(?:-|to|,)\s*\d{1,2}[./-]\d{1,2}(?:[./-]\d{2,4})?)*)", filename)
    if m:
        return m.group(1).strip()
    return ""


def extract_review_status(text: str, filename: str) -> str:
    if re.search(r"\bdenied\b", filename, re.I):
        return "Denied"
    if re.search(r"Approved/Denied\s*[:\n]\s*Denied|\bReason\s+for\s+Denying\s+NOI\b|\bNOI\s+Denied\b", text, re.I):
        return "Denied"
    if re.search(r"Approved/Denied\s*[:\n]\s*Approved|\bAPPROVED\b", text, re.I):
        return "Approved"
    return ""


def extract_commercial_applicator(text: str, filename: str) -> str:
    fl = (filename + " " + text).lower()
    if "aardvark" in fl or "aadvark" in fl:
        return "Aardvark Ant & Pest Control Inc."
    if "agricultural pest control services" in fl or "ag pest control services" in fl or "agricutural pest" in fl:
        return "Agricultural Pest Control Services"
    if "knockout" in fl:
        return "Knockout Pest Control & Termite Inc."
    if "controlled environments" in fl:
        return "Controlled Environments LLC"
    if "ar vertebrate" in fl:
        return "AR Vertebrate Pest Control"
    if "animal pest management" in fl:
        return "Animal Pest Management Services, Inc."
    if "integrated pest control" in fl or "awm ipc" in fl:
        return "County of San Diego AWM Integrated Pest Control Program"
    if "purcor" in fl or "gopher patrol" in fl:
        return "Purcor Pest Solutions (formerly Gopher Patrol)"
    if "harbor pest control" in fl:
        return "Harbor Pest Control"
    if "cartwright termite" in fl:
        return "Cartwright Termite and Pest Control"
    return ""


def classify_document_type(rec: dict[str, Any]) -> str:
    full = "\n".join(pt["text"] for pt in rec["page_texts"])
    fl = full.lower()
    fnl = rec["filename"].lower()
    if "document number" in fl and ("operator id/permit number" in fl or "permittee/permit operator" in fl):
        return "calagpermits_web_noi"
    if "notification of pesticide application" in fl and ("integrated pest control" in fl or "awm ipc" in fnl):
        return "awm_ipc_memo"
    if "animal pest management" in fl or "animal pest management" in fnl:
        return "animal_pest_mgmt_noi"
    if (
        "agricultural pest control services" in fnl
        or "ag pest control services" in fnl
        or "agricutural pest" in fnl
        or ("registered for strychnine" in fl and ("elem" in fl or "district" in fl or "park" in fl))
    ):
        return "ag_pest_schedule_noi"
    if "all highlighted areas must be completed" in fl or "awm 217" in fl:
        return "sd_county_phone_noi_form"
    if "notice of intent" in fl or "pr-enf-126" in fl or "restricted materials" in fl:
        return "dpr_enf_noi_form"
    return "other_noi"


def parse_ag_pest_schedule(rec: dict[str, Any], site_permits: dict[str, str], existing_noi_permits: set[str], existing_noi_docs: set[str]) -> list[dict[str, Any]]:
    """Parse multi-site Agricultural Pest Control Services schedule NOIs into 1 row per permit/agency block."""
    full = "\n".join(pt["text"] for pt in rec["page_texts"])
    products, epas = extract_products_and_epas(full)
    dates = extract_dates(full, rec["filename"])
    review_status = extract_review_status(full, rec["filename"])
    target_pest = extract_target_pest(full) or "Gophers"
    methods = sorted(set(pt["method"] for pt in rec["page_texts"]))
    ext_method = "+".join(methods) if len(methods) <= 2 else "text+ocr"

    # Find all agency/district header lines that include a Permit #
    blocks = []
    seen_keys = set()
    for pt in rec["page_texts"]:
        pg = pt["page"]
        for line in pt["text"].splitlines():
            m = re.search(r"^(.*?)Permit\s*#?\s*(?:37-\d{2}-)?(37[A-Z][0-9O]{4})", line, re.I)
            if m:
                agency_raw = clean_agency_name(scrub_text(m.group(1)))
                pnum = normalize_permit(m.group(2))
                key = (pnum, agency_raw.lower()[:40])
                if key not in seen_keys:
                    seen_keys.add(key)
                    blocks.append((pg, pnum, agency_raw))

    rows = []
    sha_prefix = rec["sha256"][:12]
    if blocks:
        for pg, pnum, agency in blocks:
            op_name = agency if (agency and ENTITY_KEYWORDS.search(agency)) else KNOWN_PERMIT_ENTITIES.get(pnum, "Agricultural Pest Control Services")
            overlap = "permit_overlap" if pnum in existing_noi_permits else "net_new_permit"
            flags = ["schedule_multi_site"]
            if review_status == "Denied":
                flags.append("denied_noi")
            rows.append({
                "source_sha256_prefix": sha_prefix,
                "source_page": str(pg),
                "document_type": "ag_pest_schedule_noi",
                "extraction_method": ext_method,
                "permit_number": pnum,
                "applicator_permit_number": "37R0009" if pnum != "37R0009" else "",
                "operator_name": op_name,
                "commercial_applicator": "Agricultural Pest Control Services",
                "site_id": "",
                "site_label": agency if agency != op_name else "",
                "meridian": "",
                "township": "",
                "range": "",
                "section": "",
                "commodity": "Recreation / School / Park Grounds",
                "planned_application_dates": dates,
                "application_method": "Ground",
                "products": "; ".join(products),
                "epa_reg_numbers": "; ".join(epas),
                "target_pest": target_pest,
                "planned_amount": "",
                "planned_units": "",
                "review_status": review_status,
                "calagpermits_doc_number": "",
                "in_calagpermits_noi_csv": overlap,
                "record_classification": "planned_noi_reference_only",
                "confidence": "medium",
                "flags": "; ".join(flags),
            })
    else:
        # Fallback: single file-level row if no per-agency Permit # header parsed
        permits = extract_permits(full)
        pnum = permits[0] if permits else "37R0009"
        overlap = "permit_overlap" if pnum in existing_noi_permits else "net_new_permit"
        rows.append({
            "source_sha256_prefix": sha_prefix,
            "source_page": "1",
            "document_type": "ag_pest_schedule_noi",
            "extraction_method": ext_method,
            "permit_number": pnum,
            "applicator_permit_number": "",
            "operator_name": "Agricultural Pest Control Services",
            "commercial_applicator": "Agricultural Pest Control Services",
            "site_id": "",
            "site_label": "",
            "meridian": "",
            "township": "",
            "range": "",
            "section": "",
            "commodity": "Recreation / School / Park Grounds",
            "planned_application_dates": dates,
            "application_method": "Ground",
            "products": "; ".join(products),
            "epa_reg_numbers": "; ".join(epas),
            "target_pest": target_pest,
            "planned_amount": "",
            "planned_units": "",
            "review_status": review_status,
            "calagpermits_doc_number": "",
            "in_calagpermits_noi_csv": overlap,
            "record_classification": "planned_noi_reference_only",
            "confidence": "low",
            "flags": "schedule_multi_site; needs_transcription",
        })
    return rows


def parse_single_page_noi(
    rec: dict[str, Any],
    pt: dict[str, Any],
    doc_type: str,
    site_permits: dict[str, str],
    existing_noi_permits: set[str],
    existing_noi_docs: set[str],
) -> dict[str, Any] | None:
    text = pt["text"]
    widgets = pt.get("widgets") or {}
    combined = text + "\n" + "\n".join(widgets.values())

    # Skip essentially blank trailing pages on multi-page scans
    if rec["pages"] > 1 and len(KEYWORDS_RE.findall(combined)) < 2 and len(combined.strip()) < 80:
        return None

    ext_method = "widgets" if widgets else pt["method"]
    permits = extract_permits(combined)
    # Separate commercial applicator permit (37R0891, 37R7202, 37R0009, 37R6302) from property/site permit
    app_permits = [p for p in permits if p in ("37R0891", "37R7202", "37R0009", "37R6302")]
    prop_permits = [p for p in permits if p not in app_permits]
    permit_num = prop_permits[0] if prop_permits else (app_permits[0] if app_permits else "")
    app_permit_num = app_permits[0] if (prop_permits and app_permits) else ""

    # Web document number
    m_doc = re.search(r"\b(WEB\d{8,12})\b", combined, re.I)
    web_doc = m_doc.group(1).upper() if m_doc else ""

    # Extract raw operator candidate
    raw_op = ""
    if widgets:
        for k, v in widgets.items():
            if "PERMITTEE" in k.upper() or k.endswith("TextField1[5]"):
                raw_op = v.splitlines()[0].strip()
                break
    if not raw_op:
        m = re.search(r"Permittee(?:/Permit\s*Operator)?\s*[:\n]\s*([^\n]+)", combined, re.I)
        if m:
            cand = m.group(1).strip()
            if not re.match(r"^(?:Operator\s+ID|Applicator|Site|Location|37[A-Z])", cand, re.I):
                raw_op = cand
    if not raw_op:
        # Check filename for public entity cue (e.g. Balboa Park, Encinitas Ranch, Stehly Grove, C. M. A. Growers, etc.)
        san_fn, _ = sanitize_filename_label(rec["filename"])
        if not san_fn.lower().startswith("private-landowner"):
            raw_op = re.split(r"[_-]", san_fn)[0].strip()

    operator_name, is_private = classify_operator(raw_op, permit_num, site_permits)
    comm_app = extract_commercial_applicator(combined, rec["filename"])

    # Site ID
    site_id = ""
    if widgets:
        for k, v in widgets.items():
            if "SITE IDENTIFICATION" in k.upper():
                site_id = v.strip()
                break
    if not site_id:
        m = re.search(r"Site\s+Identification\s+Number\s*[:\n]\s*([A-Z0-9\-]{1,10})\b", combined, re.I)
        if m and m.group(1).upper() not in ("TOTAL", "PLANTED", "ACRES", "BLOCK", "LOCATION"):
            site_id = m.group(1).upper()
    if not site_id:
        m = re.search(r"\bSITE\s+([0-9A-Z]{1,6})\b", combined)
        if m:
            site_id = m.group(1).upper()

    # Public site label (known public parks, cemeteries, golf courses, schools — NEVER street addresses)
    site_label = ""
    KNOWN_SITES = [
        (r"cactus\s+(?:county\s+)?park", "Cactus County Park"),
        (r"cottonwood\s+(?:county\s+)?park", "Cottonwood County Park"),
        (r"flinn\s+springs\s+(?:county\s+)?park", "Flinn Springs County Park"),
        (r"hilton\s+head\s+(?:county\s+)?park", "Hilton Head County Park"),
        (r"lonny\s+g\.?\s+brewer\s+(?:county\s+)?park|brewer\s+county\s+park", "Lonny G. Brewer County Park"),
        (r"woodhaven\s+(?:county\s+)?park", "Woodhaven County Park"),
        (r"nancy\s+jane\s+(?:county\s+)?park", "Nancy Jane County Park"),
        (r"guajome\s+regional\s+park", "Guajome Regional Park"),
        (r"horse\s+creek(?:\s+ridge)?\s+park", "Horse Creek Ridge Park"),
        (r"live\s+oak\s+(?:county\s+)?park", "Live Oak County Park"),
        (r"willow\s+grove\s+(?:county\s+)?park", "Willow Grove County Park"),
        (r"lindo\s+lake\s+(?:county\s+)?park", "Lindo Lake County Park"),
        (r"home\s+of\s+peace\s+cemet(?:e|a)ry", "Home of Peace Cemetery"),
        (r"maderas\s+golf\s+club", "Maderas Golf Club"),
        (r"pauma\s+valley\s+country\s+club", "Pauma Valley Country Club"),
        (r"lomas\s+santa\s+fe\s+country\s+club", "Lomas Santa Fe Country Club"),
        (r"del\s+mar\s+country\s+club", "Del Mar Country Club"),
        (r"balboa\s+park\s+municipal\s+golf\s+course|balboa\s+park\s+municipal\s+gc", "Balboa Park Municipal Golf Course"),
        (r"encinitas\s+ranch\s+golf\s+course", "Encinitas Ranch Golf Course"),
        (r"chula\s+vista\s+municipal\s+golf\s+course", "Chula Vista Municipal Golf Course"),
        (r"borrego\s+springs\s+resort", "Borrego Springs Resort"),
        (r"las\s+colinas", "Las Colinas Detention Facility"),
        (r"sheriff.?s\s+firearms\s+training", "SD Sheriff Firearms Training Center"),
    ]
    haystack = combined + " " + rec["filename"]
    for pat, label in KNOWN_SITES:
        if re.search(pat, haystack, re.I):
            site_label = label
            break

    meridian, township, rng, section = extract_plss(combined)
    amount, units = extract_amount_units(combined)
    dates = extract_dates(combined, rec["filename"])
    app_method = extract_app_method(combined)
    products, epas = extract_products_and_epas(combined)
    target_pest = extract_target_pest(combined)
    review_status = extract_review_status(combined, rec["filename"])

    # Commodity (canonicalized to avoid form headers and OCR table-header noise)
    commodity = ""
    cl = combined.lower()
    for kw, lbl in [
        ("67002 recreation area", "RECREATION AREA"),
        ("recreation area", "RECREATION AREA"),
        ("recreational areal", "RECREATION AREA"),
        ("29143 grape, wine", "GRAPE, WINE"),
        ("grape, wine", "GRAPE, WINE"),
        ("61000 farm/ag building", "FARM/AG BUILDING"),
        ("farm/ag building", "FARM/AG BUILDING"),
        ("avocado", "AVOCADO"),
        ("citrus", "CITRUS"),
        ("kumquat", "CITRUS / KUMQUAT"),
        ("nursery", "NURSERY"),
        ("turf", "TURF"),
        ("landscape", "LANDSCAPE"),
        ("recreation", "RECREATION"),
    ]:
        if kw in cl:
            if kw == "nursery" and ("cemetery" in cl or "county park" in cl or "regional park" in cl or "golf" in cl or "turf" in cl):
                continue
            commodity = lbl
            break

    # Overlap with existing CalAgPermits NOI CSV
    if web_doc and web_doc in existing_noi_docs:
        overlap = "exact_doc_match"
    elif permit_num and permit_num in existing_noi_permits:
        overlap = "permit_overlap"
    elif permit_num:
        overlap = "net_new_permit"
    else:
        overlap = "no_permit_extracted"

    # Confidence & flags
    flags = []
    if is_private:
        flags.append("private_operator_withheld")
    if review_status == "Denied":
        flags.append("denied_noi")
    if re.search(r"no\s+rmp|expired\s+rmp|not\s+renewed", combined + " " + rec["filename"], re.I):
        flags.append("no_rmp_denied")
    if rec["ext"] == ".doc":
        flags.append("doc_textboxes_unextracted_see_paired_pdf")

    kw_count = len(KEYWORDS_RE.findall(combined))
    if kw_count < 3 or (not permit_num and not products and not operator_name):
        confidence = "low"
        flags.append("needs_transcription")
    elif doc_type in ("calagpermits_web_noi", "awm_ipc_memo", "animal_pest_mgmt_noi") or ext_method in ("text", "widgets"):
        confidence = "high" if (permit_num and (products or epas)) else "medium"
    else:
        confidence = "medium" if (permit_num and (products or epas)) else "low"
        if confidence == "low" and "needs_transcription" not in flags:
            flags.append("partial_ocr")

    return {
        "source_sha256_prefix": rec["sha256"][:12],
        "source_page": str(pt["page"]),
        "document_type": doc_type,
        "extraction_method": ext_method,
        "permit_number": permit_num,
        "applicator_permit_number": app_permit_num,
        "operator_name": operator_name,
        "commercial_applicator": comm_app,
        "site_id": site_id,
        "site_label": site_label,
        "meridian": meridian,
        "township": township,
        "range": rng,
        "section": section,
        "commodity": commodity,
        "planned_application_dates": dates,
        "application_method": app_method,
        "products": "; ".join(products),
        "epa_reg_numbers": "; ".join(epas),
        "target_pest": target_pest,
        "planned_amount": amount,
        "planned_units": units,
        "review_status": review_status,
        "calagpermits_doc_number": web_doc,
        "in_calagpermits_noi_csv": overlap,
        "record_classification": "planned_noi_reference_only",
        "confidence": confidence,
        "flags": "; ".join(flags),
    }


def extract_from_source_dir(src_dir: Path) -> list[dict[str, Any]]:
    """Standalone extraction + OCR directly from the raw delivery directory."""
    import docx
    import pymupdf
    from PIL import Image

    os.environ["OMP_THREAD_LIMIT"] = "1"

    def ocr_png(png_bytes: bytes) -> str:
        env = dict(os.environ, OMP_THREAD_LIMIT="1")
        p = subprocess.run(
            ["tesseract", "stdin", "stdout", "--oem", "1", "--psm", "6", "-l", "eng"],
            input=png_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=60,
            env=env,
        )
        return p.stdout.decode("utf-8", errors="replace").strip()

    def ocr_best_rotation(png_bytes: bytes) -> str:
        best_t = ocr_png(png_bytes)
        best_sc = len(KEYWORDS_RE.findall(best_t))
        if best_sc >= 3:
            return best_t
        img = Image.open(io.BytesIO(png_bytes))
        for angle in (90, 270, 180):
            buf = io.BytesIO()
            img.rotate(angle, expand=True).save(buf, format="PNG")
            t = ocr_png(buf.getvalue())
            sc = len(KEYWORDS_RE.findall(t))
            if sc > best_sc:
                best_sc = sc
                best_t = t
                if best_sc >= 5:
                    break
        return best_t

    results = []
    for path in sorted(src_dir.iterdir()):
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        rec: dict[str, Any] = {
            "filename": path.name,
            "sha256": sha256_file(path),
            "bytes": path.stat().st_size,
            "ext": ext,
            "pages": 0,
            "text_pages": 0,
            "ocr_pages": 0,
            "page_texts": [],
            "error": None,
        }
        if ext == ".pdf":
            doc = pymupdf.open(str(path))
            rec["pages"] = len(doc)
            for i, page in enumerate(doc):
                t = (page.get_text("text") or "").strip()
                ws = {}
                for w in (page.widgets() or []):
                    val = str(w.field_value or "").strip()
                    if val and val.lower() not in ("off", "false"):
                        ws[w.field_name or f"f{len(ws)}"] = val
                ctrl = sum(1 for c in t if ord(c) < 32 and c not in "\n\r\t")
                needs_ocr = (len(t) < 150) or (ctrl > 10) or (len(t) < 300 and len(page.get_images()) > 0)
                if needs_ocr and not ws:
                    pix = page.get_pixmap(dpi=150, colorspace=pymupdf.csGRAY)
                    ocr_t = ocr_best_rotation(pix.tobytes("png"))
                    if len(t) >= 30 and ctrl <= 10:
                        rec["page_texts"].append({"page": i + 1, "method": "text+ocr", "text": f"{t}\n---OCR---\n{ocr_t}"})
                    else:
                        rec["page_texts"].append({"page": i + 1, "method": "ocr", "text": ocr_t})
                    rec["ocr_pages"] += 1
                else:
                    entry: dict[str, Any] = {"page": i + 1, "method": "text", "text": t}
                    if ws:
                        entry["widgets"] = ws
                    rec["page_texts"].append(entry)
                    rec["text_pages"] += 1
            doc.close()
        elif ext == ".docx":
            d = docx.Document(str(path))
            parts = [p.text for p in d.paragraphs if p.text.strip()]
            for tbl in d.tables:
                for row in tbl.rows:
                    cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                    if any(cells):
                        parts.append(" | ".join(cells))
            rec["pages"] = 1
            rec["text_pages"] = 1
            rec["page_texts"].append({"page": 1, "method": "docx", "text": "\n".join(parts)})
        elif ext == ".doc":
            with tempfile.TemporaryDirectory() as td:
                subprocess.run(
                    ["libreoffice", "--headless", "--convert-to", "txt:Text", "--outdir", td, str(path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=True,
                    timeout=60,
                )
                txts = [Path(td) / f for f in os.listdir(td) if f.endswith(".txt")]
                txt = txts[0].read_text(encoding="utf-8", errors="replace").strip() if txts else ""
            rec["pages"] = 1
            rec["text_pages"] = 1
            rec["page_texts"].append({"page": 1, "method": "doc", "text": txt})
        results.append(rec)
    return results


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source-dir", type=Path, help="Directory with raw #26-7881 NOI delivery files")
    ap.add_argument("--extracted-cache", type=Path, help="Optional pre-extracted JSONL cache for fast deterministic reruns")
    ap.add_argument("--out-dir", type=Path, default=Path("data/incoming/2026-12/san-diego"))
    ap.add_argument("--existing-noi", type=Path, default=Path("data/incoming/2026-12/san-diego/san-diego-notice-of-intent.csv"))
    ap.add_argument("--existing-sites", type=Path, default=Path("data/incoming/2026-12/san-diego/san-diego-permit-sites.csv"))
    args = ap.parse_args()

    if args.extracted_cache and args.extracted_cache.exists():
        recs = [json.loads(line) for line in args.extracted_cache.read_text(encoding="utf-8").splitlines() if line.strip()]
    elif args.source_dir and args.source_dir.exists():
        recs = extract_from_source_dir(args.source_dir)
    else:
        raise SystemExit("Provide either --source-dir or --extracted-cache.")

    # Load existing San Diego CalAgPermits NOI & Permit Sites CSVs for overlap check
    existing_noi_permits: set[str] = set()
    existing_noi_docs: set[str] = set()
    if args.existing_noi.exists():
        with args.existing_noi.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                m = re.search(r"37[A-Z]\d{4}", (row.get("Permit #") or "").upper())
                if m:
                    existing_noi_permits.add(m.group(0))
                dn = (row.get("Document #") or "").strip().upper()
                if dn:
                    existing_noi_docs.add(dn)

    site_permits: dict[str, str] = {}
    if args.existing_sites.exists():
        with args.existing_sites.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                m = re.search(r"37[A-Z]\d{4}", (row.get("Permit Number") or "").upper())
                if m:
                    site_permits[m.group(0)] = (row.get("Operator") or "").strip()

    # Deterministic sort by sha256 so outputs never depend on filesystem order
    recs.sort(key=lambda r: (r["sha256"], r["filename"]))

    noi_rows: list[dict[str, Any]] = []
    manifest_rows: list[dict[str, Any]] = []
    doc_type_counts: Counter[str] = Counter()
    ext_counts: Counter[str] = Counter()
    conf_counts: Counter[str] = Counter()
    overlap_counts: Counter[str] = Counter()
    private_rows_withheld = 0
    manifest_labels_redacted = 0

    for rec in recs:
        ext_counts[rec["ext"]] += 1
        doc_type = classify_document_type(rec)
        doc_type_counts[doc_type] += 1

        if doc_type == "ag_pest_schedule_noi":
            file_rows = parse_ag_pest_schedule(rec, site_permits, existing_noi_permits, existing_noi_docs)
        else:
            file_rows = []
            for pt in rec["page_texts"]:
                row = parse_single_page_noi(rec, pt, doc_type, site_permits, existing_noi_permits, existing_noi_docs)
                if row is not None:
                    file_rows.append(row)

        for row in file_rows:
            conf_counts[row["confidence"]] += 1
            overlap_counts[row["in_calagpermits_noi_csv"]] += 1
            if row["operator_name"] == "Private landowner (withheld)":
                private_rows_withheld += 1
            noi_rows.append(row)

        san_label, was_redacted = sanitize_filename_label(rec["filename"])
        if was_redacted:
            manifest_labels_redacted += 1

        if rec["ext"] != ".pdf":
            f_method = rec["ext"].lstrip(".")
        elif rec["text_pages"] > 0 and rec["ocr_pages"] == 0:
            f_method = "text"
        elif rec["text_pages"] == 0 and rec["ocr_pages"] > 0:
            f_method = "ocr"
        else:
            f_method = "text+ocr"

        f_conf = "high"
        if any(r["confidence"] == "low" for r in file_rows) or not file_rows:
            f_conf = "low"
        elif any(r["confidence"] == "medium" for r in file_rows):
            f_conf = "medium"

        manifest_rows.append({
            "sha256": rec["sha256"],
            "sha256_prefix": rec["sha256"][:12],
            "sanitized_label": san_label,
            "file_ext": rec["ext"],
            "bytes": str(rec["bytes"]),
            "pages": str(rec["pages"]),
            "text_pages": str(rec["text_pages"]),
            "ocr_pages": str(rec["ocr_pages"]),
            "extraction_method": f_method,
            "document_type": doc_type,
            "rows_extracted": str(len(file_rows)),
            "confidence": f_conf,
            "privacy_redacted": "true" if was_redacted else "false",
        })

    # Write outputs deterministically (LF line endings, sorted keys)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    noi_fields = [
        "source_sha256_prefix",
        "source_page",
        "document_type",
        "extraction_method",
        "permit_number",
        "applicator_permit_number",
        "operator_name",
        "commercial_applicator",
        "site_id",
        "site_label",
        "meridian",
        "township",
        "range",
        "section",
        "commodity",
        "planned_application_dates",
        "application_method",
        "products",
        "epa_reg_numbers",
        "target_pest",
        "planned_amount",
        "planned_units",
        "review_status",
        "calagpermits_doc_number",
        "in_calagpermits_noi_csv",
        "record_classification",
        "confidence",
        "flags",
    ]
    noi_csv = args.out_dir / "san-diego-noi-direct-26-7881.csv"
    with noi_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=noi_fields, lineterminator="\n")
        w.writeheader()
        w.writerows(noi_rows)

    manifest_fields = [
        "sha256",
        "sha256_prefix",
        "sanitized_label",
        "file_ext",
        "bytes",
        "pages",
        "text_pages",
        "ocr_pages",
        "extraction_method",
        "document_type",
        "rows_extracted",
        "confidence",
        "privacy_redacted",
    ]
    manifest_csv = args.out_dir / "san-diego-noi-direct-manifest.csv"
    with manifest_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=manifest_fields, lineterminator="\n")
        w.writeheader()
        w.writerows(manifest_rows)

    # Compute unique permit overlap summary
    extracted_permits = sorted({r["permit_number"] for r in noi_rows if r["permit_number"]} | {r["applicator_permit_number"] for r in noi_rows if r["applicator_permit_number"]})
    extracted_web_docs = sorted({r["calagpermits_doc_number"] for r in noi_rows if r["calagpermits_doc_number"]})
    pdf_recs = [r for r in recs if r["ext"] == ".pdf"]

    summary = {
        "county": "San Diego",
        "source_release": "San Diego County Agricultural Commissioner CPRA #26-7881 supplemental direct-submitted NOIs",
        "classification": "reference_or_monitoring_only",
        "loadable_to_applications": False,
        "loaded": False,
        "note": "Notices of Intent (NOIs) are planned pesticide application filings, not confirmed application reports, and must not be loaded into public.applications.",
        "files": {
            "total": len(recs),
            "by_ext": dict(sorted(ext_counts.items())),
            "pdfs_text_only": sum(1 for r in pdf_recs if r["text_pages"] > 0 and r["ocr_pages"] == 0),
            "pdfs_ocr_only": sum(1 for r in pdf_recs if r["text_pages"] == 0 and r["ocr_pages"] > 0),
            "pdfs_mixed_text_and_ocr": sum(1 for r in pdf_recs if r["text_pages"] > 0 and r["ocr_pages"] > 0),
            "total_pdf_pages": sum(r["pages"] for r in pdf_recs),
            "total_pages_incl_doc_docx": sum(r["pages"] for r in recs),
            "text_pages": sum(r["text_pages"] for r in recs),
            "ocr_pages": sum(r["ocr_pages"] for r in recs),
            "by_document_type": dict(sorted(doc_type_counts.items())),
        },
        "extracted_rows": {
            "total": len(noi_rows),
            "by_confidence": dict(sorted(conf_counts.items())),
            "by_overlap_status": dict(sorted(overlap_counts.items())),
            "rows_with_permit": sum(1 for r in noi_rows if r["permit_number"]),
            "rows_with_plss": sum(1 for r in noi_rows if r["township"] and r["range"]),
            "rows_with_products_or_epa": sum(1 for r in noi_rows if r["products"] or r["epa_reg_numbers"]),
            "rows_with_planned_amount": sum(1 for r in noi_rows if r["planned_amount"]),
            "rows_denied": sum(1 for r in noi_rows if r["review_status"] == "Denied"),
            "rows_flagged_needs_transcription": sum(1 for r in noi_rows if "needs_transcription" in r["flags"]),
        },
        "overlap_with_calagpermits_noi_csv": {
            "unique_permits_extracted": len(extracted_permits),
            "permits_also_in_existing_noi_csv": len(set(extracted_permits) & existing_noi_permits),
            "permits_also_in_existing_permit_sites_csv": len(set(extracted_permits) & set(site_permits)),
            "net_new_permits_not_in_existing_noi_csv": sorted(set(extracted_permits) - existing_noi_permits),
            "web_document_numbers_found": len(extracted_web_docs),
            "web_document_numbers_exact_match_in_existing_noi_csv": len(set(extracted_web_docs) & existing_noi_docs),
        },
        "privacy": {
            "private_operator_rows_withheld": private_rows_withheld,
            "manifest_labels_redacted": manifest_labels_redacted,
            "fields_stripped": [
                "private individual grower/landowner names",
                "individual applicator/PCA/QAL/QAC names and license numbers",
                "county staff names and reviewer initials",
                "street addresses, phone/fax numbers, and emails",
                "raw filenames containing personal surnames",
            ],
        },
    }

    summary_json = args.out_dir / "noi_direct_normalize_summary.json"
    summary_json.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
