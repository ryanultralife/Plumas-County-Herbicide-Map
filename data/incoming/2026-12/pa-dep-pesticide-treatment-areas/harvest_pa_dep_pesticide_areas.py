#!/usr/bin/env python3
"""Harvest and normalize PA DEP eMapPA Layer 289 (Pesticide Treatment Area).

Source: https://gis.dep.pa.gov/depgisprd/rest/services/emappa/eMapPA_External/MapServer/289
Downloads all permitted Pesticide Treatment Area points in WGS84 (EPSG:4326),
deduplicates by SUB_FACILITY_ID, strictly withholds private individuals' names
(including personal/family trusts) as 'Private individual (withheld)', strips
street addresses from site labels, and writes pa-dep-pesticide-treatment-areas.csv
and normalize_summary.json.
"""
import collections
import csv
import hashlib
import json
import os
import re
import ssl
import time
import urllib.parse
import urllib.request

BASE_URL = "https://gis.dep.pa.gov/depgisprd/rest/services/emappa/eMapPA_External/MapServer/289"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = os.path.join(HERE, "pa-dep-pesticide-treatment-areas.csv")

# Personal / family trust / individual indicators -> always withhold
PRIVATE_RE = re.compile(
    r"\b(FAMILY\s+TRUST|REVOCABLE|IRREVOCABLE|LIVING\s+TRUST|HOMESTEAD\s+TRUST|"
    r"ESTATE\s+OF|TRUSTEE|TRUSTEES|ET\s+AL|ET\s+UX|\bJR\b|\bSR\b|\bIII\b)\b",
    re.IGNORECASE,
)

# Strict allowlist of institutional/corporate/government/HOA/club tokens.
ORG_RE = re.compile(
    r"\b("
    r"INC|LLC|LLP|LP|CORP|CO|COMPANY|LTD|PLC|PC|COMMONWEALTH|STATE|"
    r"DEPT|DEPARTMENT|BUREAU|COMMISSION|COMM|AUTHORITY|AUTH|DISTRICT|DIST|BOARD|COUNCIL|"
    r"BOROUGH|BORO|TOWNSHIP|TWP|CITY|COUNTY|CNTY|MUNICIPAL|MUNI|PUBLIC|WORKS|"
    r"PENNDOT|DOT|TURNPIKE|HIGHWAY|TRANSIT|PORT|AIRPORT|METRO|REGIONAL|JOINT|"
    r"ASSOC|ASSN|ASSOCIATION|POA|HOA|HOMEOWNERS|OWNERS|PROPERTY|PROPERTIES|PROP|"
    r"CONDO|CONDOMINIUM|APARTMENTS|TOWNHOMES|VILLAGE|VILLAGES|COMMUNITY|CIVIC|MANOR|COMMONS|MHP|"
    r"GOLF|CC|GC|COUNTRY\s+CLUB|CLUB|RESORT|LODGE|CAMP|CAMPGROUND|YMCA|YWCA|SCOUT|SPORTSMEN|SPORTSMAN|"
    r"ROD\s*&?\s*GUN|GUN\s+CLUB|FISH\s*&?\s*BOAT|GAME\s+COMM|CONSERVANCY|CONSERVATION|WATERSHED|"
    r"LAND\s+TRUST|PRESERVE|SANCTUARY|STATE\s+PARK|PARK|PARKS|RECREATION|REC|NATURE|ARBORETUM|BOTANIC|"
    r"ELECTRIC|POWER|ENERGY|UTILITY|UTILITIES|WATER|SEWER|SANITARY|GAS|OIL|PIPELINE|"
    r"RAIL|RAILROAD|RAILWAY|NORFOLK|CSX|AMTRAK|PPL|PECO|MET-ED|PENELEC|DUQUESNE|WEST\s+PENN|"
    r"SCHOOL|ISD|SD|UNIV|UNIVERSITY|COLLEGE|ACADEMY|SEMINARY|INSTITUTE|FOUNDATION|"
    r"CHURCH|PARISH|DIOCESE|SYNAGOGUE|TEMPLE|MINISTRIES|CEMETERY|MEMORIAL|"
    r"HOSPITAL|HEALTH|MEDICAL|CLINIC|CENTER|CTR|CARE|NURSING|RETIREMENT|SENIOR|"
    r"LANDSCAPE|LANDSCAPING|LAWN|TURF|AQUATIC|ENVIRONMENTAL|ENV|ECOLOGICAL|BIOLOGICAL|"
    r"MGMT|MANAGEMENT|REALTY|DEVELOPMENT|DEV|HOLDINGS|VENTURES|ENTERPRISES|PARTNERS|GROUP|"
    r"SERVICES|SOLUTIONS|INDUSTRIES|INDUSTRIAL|COMMERCIAL|MFG|MANUFACTURING|MINING|COAL|"
    r"HOTEL|INN|MOTEL|MALL|PLAZA|OFFICE|BUSINESS|BANK|STORAGE|SUPPLY|SYSTEMS|TECH|"
    r"FIRE|RESCUE|VOLUNTEER|SOCIETY|FEDERATION|ALLIANCE|COALITION|LEAGUE|UNION|CORPS|"
    r"USDA|USFS|USACE|ACOE|NPS|FWS|EPA|ARMY|NAVY|FEDERAL|NATIONAL|NATL|PENN|PENNSYLVANIA|"
    r"QUARRY|PLANT|FACILITY|MARINA|YACHT|SWIM|POOL|TENNIS|ATHLETIC|MASONIC"
    r")\b",
    re.IGNORECASE,
)

# Street address pattern to strip from site_label
STREET_ADDR_RE = re.compile(
    r"\b\d{1,6}\s+[A-Z0-9.'-]+(?:\s+[A-Z0-9.'-]+){0,3}\s+"
    r"(?:RD|ROAD|ST|STREET|AVE|AVENUE|DR|DRIVE|LN|LANE|CT|COURT|BLVD|WAY|PKWY|PIKE|HWY|CIR|CIRCLE|PL|PLACE|TRL|TRAIL|TER|TERRACE)\b\.?",
    re.IGNORECASE,
)

PA_COUNTIES = [
    "ADAMS", "ALLEGHENY", "ARMSTRONG", "BEAVER", "BEDFORD", "BERKS", "BLAIR", "BRADFORD",
    "BUCKS", "BUTLER", "CAMBRIA", "CAMERON", "CARBON", "CENTRE", "CHESTER", "CLARION",
    "CLEARFIELD", "CLINTON", "COLUMBIA", "CRAWFORD", "CUMBERLAND", "DAUPHIN", "DELAWARE",
    "ELK", "ERIE", "FAYETTE", "FOREST", "FRANKLIN", "FULTON", "GREENE", "HUNTINGDON",
    "INDIANA", "JEFFERSON", "JUNIATA", "LACKAWANNA", "LANCASTER", "LAWRENCE", "LEBANON",
    "LEHIGH", "LUZERNE", "LYCOMING", "MCKEAN", "MERCER", "MIFFLIN", "MONROE", "MONTGOMERY",
    "MONTOUR", "NORTHAMPTON", "NORTHUMBERLAND", "PERRY", "PHILADELPHIA", "PIKE", "POTTER",
    "SCHUYLKILL", "SNYDER", "SOMERSET", "SULLIVAN", "SUSQUEHANNA", "TIOGA", "UNION",
    "VENANGO", "WARREN", "WASHINGTON", "WAYNE", "WESTMORELAND", "WYOMING", "YORK",
]
COUNTY_RE = re.compile(r"\b(" + "|".join(PA_COUNTIES) + r")\s+(?:CNTY|COUNTY|CO\.?)\b", re.IGNORECASE)

SSL_CTX = ssl.create_default_context()
SSL_CTX.options |= getattr(ssl, "OP_LEGACY_SERVER_CONNECT", 0x4)

def is_organization(name: str) -> bool:
    s = (name or "").strip()
    if not s or PRIVATE_RE.search(s):
        return False
    if ORG_RE.search(s):
        return True
    if re.search(r"\b(L\.?L\.?C\.?|I\.?N\.?C\.?|L\.?P\.?|P\.?O\.?A\.?|H\.?O\.?A\.?)\b", s, re.I):
        return True
    return False

def clean_site_label(label: str, county: str) -> str:
    s = STREET_ADDR_RE.sub("", label or "").strip(" -/,")
    # Also strip leading bare house-number labels like "1 WEYHILL PESTICIDES"
    s = re.sub(r"^\d{1,5}\s+[A-Z]+\s+(?=PESTICIDE|POND|LAKE)", "", s, flags=re.I).strip(" -/,")
    s = re.sub(r"\s+", " ", s)
    if not s or s.upper() in ("POND", "PONDS", "PESTICIDES", "POND PESTICIDES", "AT", "POND AT"):
        return f"{county} County permitted treatment area" if county else "Permitted treatment area"
    return s

def extract_county(text: str) -> str:
    m = COUNTY_RE.search(text or "")
    return m.group(1).title() if m else ""

def classify_permit_program(other_id: str, site_name: str, org_name: str) -> str:
    oid = (other_id or "").upper().strip()
    combined = f"{site_name} {org_name}".upper()
    if oid.startswith("PAG15"):
        return "NPDES PAG-15 Pesticide General Permit"
    if oid.startswith("PA") and len(oid) >= 7:
        return "NPDES Individual Pesticide Permit"
    if re.search(r"\b(ROW|RIGHT[- ]OF[- ]WAY|UTILITY|ELECTRIC|POWER|PIPELINE|RAIL|RAILROAD|PENNDOT|TURNPIKE|HIGHWAY)\b", combined):
        return "PA DEP Pesticide Treatment Area (ROW/Utility)"
    return "PA DEP Chapter 91 / Pesticide Treatment Area"

def fetch_json(url: str, data: dict | None = None) -> dict:
    encoded = urllib.parse.urlencode(data).encode("utf-8") if data is not None else None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=encoded, headers={"User-Agent": "SprayMapDataHarvest/1.0"})
            with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception:
            if attempt == 3:
                raise
            time.sleep(1.5 * (attempt + 1))

def main():
    ids_url = f"{BASE_URL}/query?" + urllib.parse.urlencode({
        "where": "1=1",
        "returnIdsOnly": "true",
        "f": "json",
    })
    ids_data = fetch_json(ids_url)
    oids = sorted(ids_data.get("objectIds") or [])
    if not oids:
        raise RuntimeError("No objectIds returned from PA DEP Layer 289")

    raw_hash = hashlib.sha256()
    features = []
    for i in range(0, len(oids), 500):
        chunk = oids[i:i + 500]
        data = fetch_json(f"{BASE_URL}/query", {
            "objectIds": ",".join(str(x) for x in chunk),
            "outFields": "*",
            "outSR": "4326",
            "f": "json",
        })
        feats = data.get("features") or []
        raw_hash.update(json.dumps(feats, sort_keys=True).encode("utf-8"))
        features.extend(feats)

    fieldnames = [
        "record_id", "sub_facility_id", "primary_facility_id", "site_id",
        "permit_id", "program", "operator", "is_private_withheld",
        "site_label", "county", "facility_kind", "site_status",
        "primary_status", "sub_status", "lat", "lon"
    ]

    n_total = 0
    n_private = 0
    n_org = 0
    n_with_coords = 0
    by_program = collections.Counter()
    by_status = collections.Counter()
    by_county = collections.Counter()
    seen_ids = set()

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for feat in features:
            a = feat.get("attributes") or {}
            g = feat.get("geometry") or {}
            lon = g.get("x")
            lat = g.get("y")
            valid_coord = (
                isinstance(lat, (int, float)) and isinstance(lon, (int, float))
                and 39.4 <= lat <= 42.6 and -80.8 <= lon <= -74.4
            )

            sub_fid = a.get("SUB_FACILITY_ID") or a.get("SHAPE_FID")
            rec_id = f"pa_dep_pta_{int(sub_fid)}" if sub_fid is not None else f"pa_dep_pta_{n_total}"
            if rec_id in seen_ids:
                continue
            seen_ids.add(rec_id)
            if valid_coord:
                n_with_coords += 1

            raw_org = (a.get("ORGANIZATION_NAME") or a.get("CLIENT_NAME") or "").strip()
            raw_site = (a.get("SITE_NAME") or a.get("PRIMARY_FACILITY_NAME") or "").strip()
            raw_sub = (a.get("SUB_FACILITY_NAME") or "").strip()
            other_id = (a.get("OTHER_FACILITY_ID") or "").strip()

            county = extract_county(f"{raw_site} {raw_sub}")
            org_ok = is_organization(raw_org)
            if org_ok:
                operator = raw_org
                is_priv = "false"
                site_label = clean_site_label(raw_site or raw_sub, county)
                n_org += 1
            else:
                operator = "Private individual (withheld)"
                is_priv = "true"
                site_label = f"{county} County private treatment area (withheld)" if county else "Private treatment area (withheld)"
                n_private += 1

            prog = classify_permit_program(other_id, site_label if org_ok else "", operator if org_ok else "")
            sub_status = (a.get("SUB_FACILITY_STATUS") or "").strip()

            w.writerow({
                "record_id": rec_id,
                "sub_facility_id": str(int(sub_fid)) if sub_fid is not None else "",
                "primary_facility_id": str(int(a["PRIMARY_FACILITY_ID"])) if a.get("PRIMARY_FACILITY_ID") is not None else "",
                "site_id": str(int(a["SITE_ID"])) if a.get("SITE_ID") is not None else "",
                "permit_id": other_id,
                "program": prog,
                "operator": operator,
                "is_private_withheld": is_priv,
                "site_label": site_label,
                "county": county,
                "facility_kind": (a.get("PRIMARY_FACILITY_KIND") or "").strip(),
                "site_status": (a.get("SITE_STATUS") or "").strip(),
                "primary_status": (a.get("PRIMARY_FACILITY_STATUS") or "").strip(),
                "sub_status": sub_status,
                "lat": f"{lat:.6f}" if valid_coord else "",
                "lon": f"{lon:.6f}" if valid_coord else "",
            })
            n_total += 1
            by_program[prog] += 1
            by_status[sub_status] += 1
            if county:
                by_county[county] += 1

    csv_hash = hashlib.sha256(open(OUT_CSV, "rb").read()).hexdigest()
    summary = {
        "source_url": BASE_URL,
        "raw_feature_count": len(features),
        "raw_features_sha256": raw_hash.hexdigest(),
        "normalized_csv": "pa-dep-pesticide-treatment-areas.csv",
        "normalized_csv_sha256": csv_hash,
        "total_rows": n_total,
        "with_valid_pa_coords": n_with_coords,
        "organization_rows": n_org,
        "private_individual_withheld_rows": n_private,
        "by_program": dict(by_program.most_common()),
        "by_sub_status": dict(by_status.most_common()),
        "top_counties": by_county.most_common(15),
    }
    with open(os.path.join(HERE, "normalize_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps({
        "raw_features": len(features),
        "total": n_total,
        "coords": n_with_coords,
        "org": n_org,
        "private_withheld": n_private,
        "by_program": dict(by_program.most_common()),
        "by_status": dict(by_status.most_common()),
    }))

if __name__ == "__main__":
    main()
