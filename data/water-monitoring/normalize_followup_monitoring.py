#!/usr/bin/env python3
"""Download and normalize the follow-up water pesticide monitoring sets.

Monitoring results, not applications. This script does not touch any database.
It writes a privacy-scrubbed gzip CSV in the staging.water_monitoring_results
layout, which build_public_extract.py reads to regenerate the map layer.

    python3 data/water-monitoring/normalize_followup_monitoring.py --work <dir> --download
    python3 data/water-monitoring/normalize_followup_monitoring.py --work <dir>

--work is a scratch directory outside the repository for the raw downloads.
Only duckdb (with its spatial extension) is needed beyond the standard library.
"""

from __future__ import annotations

import argparse
import collections
import csv
import gzip
import hashlib
import io
import json
import math
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import load_water_monitoring as loader  # noqa: E402

csv.field_size_limit(10**9)
COLUMNS = loader.COLUMNS
OUT_PATH = HERE / "followup_monitoring_results.csv.gz"
STATS_PATH = HERE / "followup_monitoring_stats.json"
CFG = json.loads((HERE / "followup_sources.json").read_text(encoding="utf-8"))
RULES = json.loads((HERE / "non_pesticide_analytes.json").read_text(encoding="utf-8"))

WQP = "https://www.waterqualitydata.us/data/"
WQP_TAIL = "&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=yes"
WQX3 = "https://www.waterqualitydata.us/wqx3/Result/search?"
WQX3_TAIL = "&characteristicType=Organics%2C%20Pesticide&mimeType=csv&dataProfile=basicPhysChem&startDateLo=03-11-2024&zip=yes"
MN_ORGS = "organization=MNDA_PESTICIDE&organization=MNPCA&organization=USGS-MN"
HOUSTON_BOX = "bBox=-95.97%2C29.66%2C-95.27%2C29.96"
SM_BOX = "bBox=-118.98%2C33.65%2C-118.30%2C34.15"
ACT = "statecode=US%3A01&huc=0315"
TN = "statecode=US%3A47&statecode=US%3A01&huc=0601&huc=0602&huc=0603"
QUERIES = {
    "mda": "organization=MNDA_PESTICIDE&startDateLo=01-01-2025",
    "mncedar": MN_ORGS + "&huc=07080201",
    "mndodge": MN_ORGS + "&countycode=US%3A27%3A039",
    "houston": HOUSTON_BOX,
    "act": ACT,
    "ks": "statecode=US%3A20&startDateLo=01-01-2018",
    "tn": TN + "&startDateLo=01-01-2010",
    "sm": SM_BOX,
}
WQX3_QUERIES = {"hou": HOUSTON_BOX, "act": ACT, "ks": "statecode=US%3A20", "tn": TN}
CEDEN_URL = ("https://publish.data.ca.gov/dataset/28d7a81d-6458-47bd-9b79-4fcbfbb88671/resource/"
             "aa7472fd-1d50-4810-abfc-7eb720944b4f/download/waterchemistrydata_2026-12-15.parquet")
REGION3_URL = ("https://gispublic.waterboards.ca.gov/portalserver/rest/services/Hosted/"
               "Regional_Board_Boundary_Features/FeatureServer/1/query?where=rb%3D3&outFields=rb,rb_name&outSR=4326&f=geojson")
HCFCD_URL = ("https://services2.arcgis.com/nLl0k0Mja5hnSeSl/arcgis/rest/services/HCFCD_Watershed_Layer/FeatureServer/0/query?"
             + urllib.parse.urlencode({"where": "WTSHNAME in ('BUFFALO BAYOU','ADDICKS RESERVOIR','BARKER RESERVOIR')",
                                       "outFields": "WTSHNAME", "outSR": "4326", "f": "geojson"}))
CWI = "https://enterprise.gisdata.mn.gov/aghost/rest/services/us_mn_state_health/water_well_information_non_pws/FeatureServer"

FIPS = {"01": "AL", "06": "CA", "19": "IA", "20": "KS", "27": "MN", "47": "TN", "48": "TX"}
WINDOWS = {
    "ca_central_coast_ceden": "2020-01-01",
    "mn_mda_pesticide_wqp": "2025-01-01",
    "ia_cedar_shellrock_wqp": "2010-01-01",
    "al_act_basin_wqp": "2018-01-01",
    "ks_statewide_wqp": "2020-01-01",
    "tn_al_tennessee_basin_wqp": "2018-01-01",
}
MDA_HUC4 = ("0704", "0708", "0710")
MONITORING_WELL_CODES = {"MW", "OB", "EN", "PZ"}
STATE_NAMES = {"AL": "Alabama", "CA": "California", "IA": "Iowa", "KS": "Kansas", "MN": "Minnesota", "TN": "Tennessee", "TX": "Texas"}
AGENCIES = {
    "Minnesota Pollution Control Agency - Ambient Surface Water  (State)": "Minnesota Pollution Control Agency",
    "Minnesota Department of Agriculture - Pesticide Monitoring": "Minnesota Department of Agriculture",
    "Iowa DNR Surface Water Monitoring Data  (State)": "Iowa DNR",
    "ALABAMA DEPT. OF ENVIRONMENTAL MANAGEMENT - WATER QUALITY DATA": "Alabama Department of Environmental Management",
    "Kansas Department Of Health And Environment  (State)": "Kansas Department of Health and Environment",
    "Kickapoo Tribe of Indians of the Kickapoo Reservation in Kansas (Tribal)": "Kickapoo Tribe in Kansas",
    "Prairie Band Potawatomi Nation (Tribal)": "Prairie Band Potawatomi Nation",
    "Missouri Dept. of Natural Resources": "Missouri Department of Natural Resources",
    "Nebraska Department of Environment and Energy  (State)": "Nebraska Department of Environment and Energy",
    "EPA R7": "U.S. EPA Region 7",
    "TDEC Division of Water Resources": "Tennessee Department of Environment and Conservation",
    "California State Water Resources Control Board  (State)": "California State Water Resources Control Board",
    "EPA National Aquatic Resources Survey (NARS)": "U.S. EPA National Aquatic Resources Survey",
    "Environmental Monitoring and Assessment Program": "U.S. EPA Environmental Monitoring and Assessment Program",
    "Central Coast Long term Environmental Assessment Network": "Central Coast Long-term Environmental Assessment Network",
}
# Organizations whose "Present Below Quantification Limit" rows cover whole
# unquantified panels, the pattern of miscoded non-detects.
MISCODED_PBQL_ORGS = {"PRAIRIEBAND", "MDNR"}
CEDEN_WASTEWATER = {"Svalley", "WatsInf"}
IMPLAUSIBLE = {("21AWIC-1140", "2023-07-18", "Azinphos-methyl")}

NON_PESTICIDE = set(CFG["wqp_non_pesticide"])
TOKENS = ("dioxin", "dibenzofuran", "polychlorinated biphenyl", "pcb", "aroclor", "phthalate",
          "cocaine", "methamphetamine", "sulfadimethoxine", "carbamazepine", "caffeine")
HK=["glyphos","atraz","2,4-d","2,4,5-t","silvex","simaz","metol","diur","tricl","prometon","dicamba","imaza","imaze","clopyralid","aminopyralid","acetochlor","alachlor","pendimethalin","hexazinone","tebuthiuron","bromacil","bentazon","mcpa","mcpb","mecoprop","picloram","fluridone","paraquat","cyanazine","metribuzin","propazine","oryzalin","norflurazon","sulfuron","oxyfluorfen","benfluralin","ethalfluralin","butylate","molinate","thiobencarb","propanil","linuron","terbacil","bromoxynil","fluometuron","prometryn","ametryn","terbutryn","napropamide","pronamide","dichlobenil","bensulide","dacthal","chlorthal","flumetsulam","cloransulam","isoxaflutole","mesotrione","tembotrione","fomesafen","lactofen","acifluorfen","sulfentrazone","pyroxasulfone","saflufenacil","indaziflam","trifluralin","dimethenamid","eptc","dipropylthiocarbamate","s-triazine","dichlorprop","dinoseb","neburon","siduron","fenuron","monuron","propachlor","butachlor","vernolate","cycloate","pebulate","allate","asulam","dalapon","chloramben","chlorimuron","penoxsulam","diflufenzopyr","dithiopyr","ethofumesate","flufenacet","clomazone","thiazopyr","prodiamine","butralin","cyhalofop","florpyrauxifen","halauxifen","bicyclopyrone","methiozolin","benzobicyclon","pyrimsulfan","simetryn","simetone","atraton","secbumeton","terbuthylazine","cyprazine","propham","diphenamid","cacodylic","glufosinate","aminomethylphosphonic","oxadiazon","flumetralin","barban","triazines mixture","dichlorophenoxyacetic","pyridinyl)oxy)acetic","dichlorophenyl","dichlorophenyl)-3-methyl","3,4-dichloroaniline","dichloroaniline, 3,4-","2,6-diethylaniline","2-ethyl-6-methylaniline","2-ethyl-6-methylphenyl","diethylacetanilide","(1-hydroxyethyl)-6-methylaniline","3-(trifluoromethyl)aniline","4-chloro-2-methylphenol","chlorophenyl)-n'-methylurea","benzenepropanenitrile","trichloro-2-propene-1-sulfonic","chlorosulfonamide","4-chlorobenzyl methyl sulfoxide","1-chloro-4-(methylsulfonyl)"]


def agency_name(name: str, state: str) -> str:
    name = (name or "").strip()
    if name == "U.S. Geological Survey" or re.fullmatch(r"USGS .+ Water Science Center", name):
        return "USGS " + STATE_NAMES.get(state, state)
    return AGENCIES.get(name, re.sub(r"\s+", " ", name))


def norm_analyte(name: str) -> str:
    text = (name or "").lower()
    for greek in ("alpha", "beta", "delta", "gamma"):
        text = text.replace("." + greek + ".", greek)
    return re.sub(r"[^a-z0-9]+", "", text)


def non_pesticide(name: str) -> bool:
    key = norm_analyte(name)
    if key in RULES["keep_even_if_matched"]:
        return False
    low = name.lower()
    return (name in NON_PESTICIDE or any(t in low for t in TOKENS) or key in RULES["normalized_exact"]
            or any(c in key for c in RULES["normalized_contains"]))


def surrogate(name: str, unit: str) -> bool:
    low = name.lower()
    return "(surrogate)" in low or re.search(r"-d\d+\b", low) is not None or "13c" in low or "%" in (unit or "")


def group(name: str) -> str:
    low = name.lower()
    return "herbicide" if any(k in low for k in HK) else "pesticide"


def is_num(value) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def T(value):
    if isinstance(value, str):
        value = value.strip()
    return value if value not in ("", None) else None


def limit(value, unit, result_unit):
    value = T(value)
    if not value:
        return None
    unit = T(unit)
    return value if (not unit or unit == result_unit) else f"{value} {unit}"


def read_csv(path):
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as fh:
        yield from csv.DictReader(fh)


def read_zip_csv(path):
    with zipfile.ZipFile(path) as z:
        with z.open(z.namelist()[0]) as fh:
            yield from csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8-sig", errors="replace", newline=""))


def fetch(url: str, path: Path) -> None:
    if path.exists() and path.stat().st_size > 0:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "SprayMapDataHarvest/1.0"})
            part = path.with_suffix(path.suffix + ".part")
            with urllib.request.urlopen(req, timeout=900) as resp, part.open("wb") as fh:
                while chunk := resp.read(1 << 20):
                    fh.write(chunk)
            part.replace(path)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(5 * (attempt + 1))
    raise last


def download(raw: Path) -> None:
    raw.mkdir(parents=True, exist_ok=True)
    for key, query in QUERIES.items():
        for kind in ("Result", "Station"):
            z = raw / f"{key}_{kind}.zip"
            fetch(f"{WQP}{kind}/search?{query}{WQP_TAIL}", z)
            with zipfile.ZipFile(z) as zz:
                zz.extractall(raw / f"{key}_{kind}")
    ids = list(CFG["iowa_sites"])
    for kind in ("Result", "Station"):
        with (raw / f"ia_{kind}.csv").open("w", newline="", encoding="utf-8") as out:
            writer = None
            for i in range(0, len(ids), 25):
                q = "&".join("siteid=" + urllib.parse.quote(x) for x in ids[i:i + 25])
                z = raw / f"ia_{kind}_{i}.zip"
                fetch(f"{WQP}{kind}/search?{q}{WQP_TAIL}", z)
                with zipfile.ZipFile(z) as zz:
                    reader = csv.reader(io.TextIOWrapper(zz.open(zz.namelist()[0]), encoding="utf-8-sig", newline=""))
                    header = next(reader)
                    if writer is None:
                        writer = csv.writer(out)
                        writer.writerow(header)
                    writer.writerows(reader)
    queries = dict(WQX3_QUERIES)
    queries["ia"] = "&".join("siteid=" + urllib.parse.quote(x) for x in ids if x.startswith("USGS-"))
    for key, query in queries.items():
        fetch(f"{WQX3}{query}{WQX3_TAIL}", raw / "wqx3" / f"{key}.zip")
    fetch(CEDEN_URL, raw / "ceden.parquet")
    fetch(REGION3_URL, raw / "rb_boundaries.geojson")
    fetch(HCFCD_URL, raw / "hcfcd.geojson")
    fetch_well_use(raw)


def fetch_well_use(raw: Path) -> None:
    path = raw / "mn_well_use.json"
    if path.exists():
        return
    ids = {}
    for key in ("mda", "mncedar", "mndodge"):
        for s in read_csv(raw / f"{key}_Station" / "station.csv"):
            if s["MonitoringLocationTypeName"] != "Well":
                continue
            sid = s["MonitoringLocationIdentifier"]
            if sid.startswith("USGS"):
                m = re.search(r"\b0*(\d{5,6})\s*$", s["MonitoringLocationName"])
            else:
                m = re.fullmatch(r"MNDA_PESTICIDE-(\d{5,6})", sid)
            if m:
                ids[sid] = int(m.group(1))
    nums = sorted(set(ids.values()))
    use = {}
    for i in range(0, len(nums), 50):
        params = {"where": "wellid in (" + ",".join(map(str, nums[i:i + 50])) + ")",
                  "outFields": "wellid,use_c", "returnGeometry": "false", "f": "json"}
        with urllib.request.urlopen(f"{CWI}/1/query?" + urllib.parse.urlencode(params), timeout=120) as resp:
            for f in json.load(resp)["features"]:
                use[f["attributes"]["wellid"]] = f["attributes"]["use_c"]
    path.write_text(json.dumps({sid: use.get(n) for sid, n in ids.items()}), encoding="utf-8")


def in_ring(x, y, ring):
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][:2]
        xj, yj = ring[j][:2]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def in_geometry(x, y, geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        if in_ring(x, y, poly[0]) and not any(in_ring(x, y, h) for h in poly[1:]):
            return True
    return False


def is_well(site_type: str) -> bool:
    low = (site_type or "").lower()
    return "well" in low or "test hole" in low


def medium(media: str, sub: str, fraction: str, site_type: str, unit: str):
    """Return (medium, hold_reason)."""
    m, s, st = media.lower(), (sub or "").lower(), (site_type or "").lower()
    if "septic" in st or s in ("effluent", "influent") or "wastewater" in st:
        return "Wastewater", "wastewater_or_septic"
    if (fraction or "").lower() == "bed sediment" or m == "sediment":
        return "Sediment", None
    if m == "tissue":
        return "Tissue", None
    if m not in ("water", "samplewater"):
        return media, "unknown_medium"
    if re.search(r"/(k?g)\b", (unit or "").lower()):
        return media, "unknown_medium"
    if s in ("leachate", "elutriation"):
        return sub, "lab_extract_medium"
    if s == "rainwater":
        return "Rainwater", None
    if s == "finished water":
        return "Treated", None
    if st == "spring":
        return "Spring water", None
    if is_well(site_type):
        return "Well water", None
    if s == "groundwater":
        return "Groundwater", None
    return "Water", None


def estimated(value, lim):
    """estimated_detect only when the value is below the limit on the same row."""
    if lim and " " not in lim and is_num(lim) and float(value) < float(lim):
        return "estimated_detect", None
    return "detect", "source_estimated"


class Builder:
    def __init__(self, raw: Path):
        self.raw = raw
        self.rows = []
        self.stats = collections.defaultdict(collections.Counter)
        self.seen = {}
        self.well_use = json.loads((raw / "mn_well_use.json").read_text(encoding="utf-8"))
        self.loaded = collections.Counter()
        self.loaded_ds = {}
        for load in loader.LOADERS:
            for r in load():
                if r["dataset"] in ("iowa_dnr_surface_water", "iowa_usgs_river", "ri_newport_wqp"):
                    k = self.overlap_key(r["station_id"], r["sample_date"], r["analyte"], r["fraction"],
                                         r["result_reported"], r["unit"], r["qualifier"])
                    self.loaded[k] += 1
                    self.loaded_ds[k] = r["dataset"]
        self.ceden_rl = {}

    @staticmethod
    def overlap_key(*parts):
        return tuple((p or "").strip() for p in parts)

    def stations(self, rel):
        return {r["MonitoringLocationIdentifier"]: r for r in read_csv(self.raw / rel)}

    def exclude(self, ds, kind):
        self.stats[ds]["excluded_" + kind] += 1

    def add(self, ds, source, ident, qa, hold=None, **kw):
        row = {c: None for c in COLUMNS}
        row.update(kw)
        row["dataset"] = ds
        row["record_class"] = "environmental"
        row["agency"] = agency_name(row["agency"], row["state"])
        row["analyte_group"] = group(row["analyte"])
        if row["detect_status"] == "non_detect":
            row["numeric_value"] = None
        if not hold and row["detect_status"] in ("detect", "estimated_detect") and not row["unit"]:
            hold = "no_unit"
        if hold:
            qa.append("hold=" + hold)
            self.stats[ds]["held_" + hold] += 1
        row["qa_note"] = "; ".join(x for x in qa if x)
        row["_source"] = source
        row["_ident"] = ident
        self.rows.append(row)
        self.stats[ds]["rows"] += 1
        self.stats[ds]["status_" + row["detect_status"]] += 1

    def legacy(self, ds, rel, stations, state, keep=lambda r, s: True, extra=lambda r, s: []):
        S = self.stats[ds]
        lo = WINDOWS.get(ds, "")
        for r in read_csv(self.raw / rel):
            S["raw"] += 1
            sid = r["MonitoringLocationIdentifier"]
            s = stations.get(sid, {})
            k = keep(r, s)
            if k is not True:
                S[k if isinstance(k, str) else "out_of_scope"] += 1
                continue
            d = r["ActivityStartDate"]
            if lo and d < lo:
                S["before_window"] += 1
                continue
            org = r["OrganizationIdentifier"]
            a = r["CharacteristicName"]
            unit = r["ResultMeasure/MeasureUnitCode"].strip()
            at = r["ActivityTypeCode"]
            sub = r["ActivityMediaSubdivisionName"]
            com = r["ResultCommentText"]
            if at.startswith("Quality Control") or sub == "Artificial":
                self.exclude(ds, "qc"); continue
            if re.search(r'LabRep="[2-9]"', com) or (org == "CEDEN" and re.match(r"[2-9];", com)):
                self.exclude(ds, "qc"); continue
            if surrogate(a, unit):
                self.exclude(ds, "surrogate"); continue
            if non_pesticide(a):
                self.exclude(ds, "non_pesticide"); continue
            if r["StatisticalBaseCode"]:
                self.exclude(ds, "statistic"); continue
            cond = r["ResultDetectionConditionText"].strip()
            v = r["ResultMeasureValue"].strip()
            frac = r["ResultSampleFractionText"]
            ok = self.overlap_key(sid, d, a, frac, v, unit, cond)
            if self.loaded[ok] > 0:
                self.loaded[ok] -= 1
                S["overlap_loaded_" + self.loaded_ds[ok]] += 1
                continue
            key = (org, r["ActivityIdentifier"], sid, d, r["ActivityStartTime/Time"], a, frac, v, unit, cond,
                   r["USGSPCode"], r["ResultAnalyticalMethod/MethodIdentifier"], r["SubjectTaxonomicName"],
                   r["SampleTissueAnatomyName"])
            prev = self.seen.get(key)
            if prev and prev != ds:
                S["overlap_" + prev] += 1
                continue
            self.seen[key] = ds

            q = r["MeasureQualifierCode"].strip()
            qs = q.split(";")
            lab = r["ResultLaboratoryCommentText"].lower()
            cl = cond.lower()
            lv = r["DetectionQuantitationLimitMeasure/MeasureValue"]
            lu = r["DetectionQuantitationLimitMeasure/MeasureUnitCode"].strip()
            note = []
            hold = None
            reported = T(v)
            if cl in ("not detected", "*non-detect", "below reporting limit", "not detected at detection limit"):
                st = "non_detect"
            elif cl in ("present below quantification limit", "detected not quantified"):
                st = "estimated_detect"
                if not unit and lu:
                    unit = lu
                    note.append("unit_from_limit")
                    S["unit_from_limit"] += 1
                if org in MISCODED_PBQL_ORGS:
                    hold = "suspected_miscoded_nondetect"
            elif cl == "not reported":
                if re.search(r'Qualifier="nd"', com, re.I):
                    st = "non_detect"; note.append("condition Not Reported with ND qualifier")
                else:
                    self.exclude(ds, "not_reported"); continue
            elif v.upper() == "NA":
                self.exclude(ds, "not_reported"); continue
            elif v[:1] in ("<", "\u02c2"):
                st = "non_detect"; note.append("value reported as less-than")
            elif "U" in qs and v:
                st = "non_detect"; note.append("qualifier U (not detected)")
            elif is_num(v):
                f = float(v)
                if f < 0:
                    if org != "CEDEN":
                        self.exclude(ds, "not_reported"); continue
                    st = "non_detect"; reported = "ND"
                    note.append(f"CEDEN ND placeholder {v} replaced")
                    S["ceden_negative_nondetect"] += 1
                elif f == 0:
                    if "below the detection level" in lab or re.search(r"undetectable|not detect|non-?detect", com, re.I):
                        st = "non_detect"; note.append("reported 0 documented as non-detect")
                    elif "at or above the detection level" in lab:
                        st = "estimated_detect"; note.append("reported 0 documented below reporting level")
                    else:
                        st = "reported_zero"; note.append("reported 0 with no non-detect note")
                elif "J" in qs or r["ResultValueTypeName"] == "Estimated":
                    lim = limit(lv, lu, unit)
                    if not lim and org == "CEDEN":
                        lim = self.ceden_limit(sid[6:], d, a, f, unit)
                        if lim:
                            lv, lu = lim, unit
                            note.append("limit_from_ceden")
                    st, n = estimated(v, lim)
                    if n:
                        note.append(n)
                        S["estimated_reclassified_detect"] += 1
                else:
                    st = "detect"
            else:
                self.exclude(ds, "not_reported"); continue

            stype = s.get("MonitoringLocationTypeName", "")
            stc = state or FIPS.get(s.get("StateCode", ""), s.get("StateCode", ""))
            med, mhold = medium(r["ActivityMediaName"], sub, frac, stype, unit or lu)
            hold = mhold or hold
            if org == "21KAN001_WQX" and (unit or lu).lower() == "mg/l":
                if st in ("detect", "estimated_detect"):
                    hold = "unit_mixup"
                else:
                    note.append("possible_unit_mixup")
            if (sid, d, a) in IMPLAUSIBLE and st == "detect":
                hold = "implausible_magnitude"
            qa = [r["ProviderName"]] + extra(r, s)
            if sub:
                qa.append("media_subdivision=" + sub)
            if at != "Sample-Routine":
                qa.append("activity_type=" + at)
            if r["ResultStatusIdentifier"] not in ("Final", "Accepted", ""):
                qa.append("status=" + r["ResultStatusIdentifier"])
            if r["ResultValueTypeName"] == "Calculated":
                qa.append("calculated value")
            if cond and q:
                qa.append("qualifier=" + q)
            if r["DetectionQuantitationLimitTypeName"]:
                qa.append("limit_type=" + r["DetectionQuantitationLimitTypeName"])
            if r["SubjectTaxonomicName"]:
                qa.append("taxon=" + r["SubjectTaxonomicName"])
            if r["SampleTissueAnatomyName"]:
                qa.append("tissue=" + r["SampleTissueAnatomyName"])
            qa += note
            ident = (org, r["ActivityIdentifier"], d, r["ActivityStartTime/Time"], a, frac, r["USGSPCode"],
                     r["ResultAnalyticalMethod/MethodIdentifier"], r["SubjectTaxonomicName"], r["SampleTissueAnatomyName"],
                     v, cond)
            self.add(ds, "wqp", ident, qa, hold,
                     agency=r["OrganizationFormalName"], state=stc, station_id=sid,
                     station_name=T(s.get("MonitoringLocationName")), sample_id=T(r["ActivityIdentifier"]),
                     sample_date=d, media=med, sample_type=T(stype), analyte=a, result_reported=reported,
                     numeric_value=v if is_num(v) else None, qualifier=T(cond) or T(q), detect_status=st,
                     detection_limit=limit(lv, lu, unit), unit=T(unit),
                     method=T(r["ResultAnalyticalMethod/MethodName"]) or T(r["ResultAnalyticalMethod/MethodIdentifier"]),
                     fraction=T(frac), latitude=T(s.get("LatitudeMeasure")), longitude=T(s.get("LongitudeMeasure")))

    def ceden_limit(self, station, date, analyte, value, unit):
        import duckdb
        con = duckdb.connect()
        rows = con.execute(
            f"select RL, Unit from read_parquet('{self.raw / 'ceden.parquet'}') where StationCode=? "
            "and cast(SampleDate as varchar) like ? and lower(trim(DW_AnalyteName))=? and isQA='False' "
            "and abs(Result-?)<1e-9", [station, date + "%", analyte.lower(), value]).fetchall()
        con.close()
        for rl, u in rows:
            if rl is not None and not math.isnan(rl) and rl >= 0 and u == unit:
                return repr(rl)
        return None

    def wqx3(self, ds, key, keep=lambda r: True, extra=lambda r: []):
        S = self.stats[ds]
        for r in read_zip_csv(self.raw / "wqx3" / f"{key}.zip"):
            if r["Org_Identifier"] != "USGS":
                continue
            S["raw_wqx3_usgs"] += 1
            if not keep(r):
                S["out_of_scope"] += 1
                continue
            a = r["Result_Characteristic"]
            unit = r["Result_MeasureUnit"].strip()
            at = r["Activity_TypeCode"]
            if at.startswith("Quality Control"):
                self.exclude(ds, "qc"); continue
            if surrogate(a, unit):
                self.exclude(ds, "surrogate"); continue
            if non_pesticide(a):
                self.exclude(ds, "non_pesticide"); continue
            if r["Result_StatisticalBase"]:
                self.exclude(ds, "statistic"); continue
            mid = ("wqx3", r["Result_MeasureIdentifier"])
            if mid in self.seen:
                S["overlap_" + self.seen[mid]] += 1
                continue
            self.seen[mid] = ds
            cond = r["Result_ResultDetectionCondition"]
            v = r["Result_Measure"].strip()
            qa = [r["ProviderName"] or "USGS", "WQX3 profile"] + extra(r)
            sub = r["Activity_MediaSubdivision"]
            if sub:
                qa.append("media_subdivision=" + sub)
            if at != "Sample-Routine":
                qa.append("activity_type=" + at)
            if r["Result_MeasureStatusIdentifier"] not in ("Final", "Accepted", ""):
                qa.append("status=" + r["Result_MeasureStatusIdentifier"])
            dl = rl = mdl = None
            for x in "AB":
                t = r["DetectionLimit_Type" + x]
                val = limit(r["DetectionLimit_Measure" + x], r["DetectionLimit_MeasureUnit" + x], unit)
                if not val:
                    continue
                qa.append("limit_type=" + t)
                if "Reporting" in t:
                    rl = val
                elif "Method Detection" in t:
                    mdl = val
                else:
                    dl = val
            if cond.lower() == "not detected":
                st = "non_detect"
            elif is_num(v) and float(v) >= 0:
                if float(v) == 0:
                    if "below the detection level" in r["LabInfo_LaboratoryComment"].lower():
                        st = "non_detect"; qa.append("reported 0 documented as non-detect")
                    else:
                        st = "reported_zero"; qa.append("reported 0 with no non-detect note")
                elif r["Result_MeasureType"] == "Estimated":
                    st, n = estimated(v, rl or dl or mdl)
                    if n:
                        qa.append(n)
                        S["estimated_reclassified_detect"] += 1
                else:
                    st = "detect"
            else:
                self.exclude(ds, "not_reported"); continue
            stype = r["Location_Type"]
            frac = r["Result_SampleFraction"]
            med, hold = medium(r["Activity_Media"], sub, frac, stype, unit)
            self.add(ds, "wqx3", (r["Result_MeasureIdentifier"],), qa, hold,
                     agency=r["Org_FormalName"], state=r["Location_StatePostalCode"],
                     station_id=r["Location_Identifier"], station_name=T(r["Location_Name"]),
                     sample_id=T(r["Activity_ActivityIdentifier"]), sample_date=r["Activity_StartDate"],
                     media=med, sample_type=T(stype), analyte=a, result_reported=T(v),
                     numeric_value=v if is_num(v) else None,
                     qualifier=T(cond) or T(r["Result_MeasureQualifierCode"]), detect_status=st,
                     detection_limit=dl, reporting_limit=rl, mdl=mdl, unit=T(unit),
                     method=T(r["ResultAnalyticalMethod_Name"]), fraction=T(frac),
                     latitude=T(r["Location_Latitude"]), longitude=T(r["Location_Longitude"]))

    def std(self, ds, key, state, keep=lambda r, s: True, w3=None, keep3=lambda r: True,
            extra=lambda r, s: [], extra3=lambda r: []):
        self.legacy(ds, f"{key}_Result/result.csv", self.stations(f"{key}_Station/station.csv"), state, keep, extra)
        if w3:
            self.wqx3(ds, w3, keep3, extra3)

    def ceden(self):
        import duckdb
        ds = "ca_central_coast_ceden"
        S = self.stats[ds]
        con = duckdb.connect()
        con.execute("install spatial; load spatial")
        gj = json.loads((self.raw / "rb_boundaries.geojson").read_text(encoding="utf-8"))
        geom = next(f["geometry"] for f in gj["features"] if f["properties"].get("rb") == 3)
        con.execute("create table region as select ST_GeomFromGeoJSON(?) g", [json.dumps(geom)])
        src = str(self.raw / "ceden.parquet").replace("'", "''")
        con.execute(f"create table pts as select distinct Latitude lat, Longitude lon from read_parquet('{src}') "
                    "where Latitude between 33.5 and 37.6 and Longitude between -123.5 and -119.0")
        con.execute("create table r3 as select lat, lon from pts, region where ST_Contains(g, ST_Point(lon, lat))")
        con.execute("create table pl(a varchar)")
        con.executemany("insert into pl values (?)", [(x,) for x in CFG["ceden_pesticides"]])
        cols = ["Program", "Project", "StationName", "StationCode", "SampleDate", "CollectionTime", "LocationCode",
                "CollectionDepth", "SampleTypeCode", "CollectionReplicate", "ResultsReplicate", "LabSampleID",
                "SampleID", "MatrixName", "MethodName", "DW_AnalyteName", "Unit", "Result", "MDL", "RL",
                "ResultQualCode", "QACode", "DataQuality", "Datum", "Latitude", "Longitude", "FractionName",
                "isQA", "ResultsComments"]
        cur = con.execute(
            f"select {', '.join(cols)} from read_parquet('{src}') where trim(DW_AnalyteName) in (select a from pl) "
            "and ((Latitude, Longitude) in (select (lat, lon) from r3) "
            "or regexp_matches(StationCode, '^3(0[2-9]|1[0-7])[A-Za-z_-]'))")

        def fm(x):
            if x is None or (isinstance(x, float) and math.isnan(x)):
                return None
            return repr(x) if isinstance(x, float) else str(x)

        def limc(x):
            return fm(x) if x is not None and not math.isnan(x) and x >= 0 else None

        for t in cur.fetchall():
            r = dict(zip(cols, t))
            S["raw"] += 1
            d = str(r["SampleDate"])[:10]
            if d < WINDOWS[ds]:
                S["before_window"] += 1
                continue
            a = r["DW_AnalyteName"].strip()
            unit = r["Unit"] or ""
            lab_id = r["LabSampleID"] or ""
            if r["isQA"] == "True" or r["SampleTypeCode"] not in ("Grab", "Integrated"):
                self.exclude(ds, "qc"); continue
            if (r["ResultsReplicate"] or 1) > 1 or (r["CollectionReplicate"] or 1) > 1:
                self.exclude(ds, "qc"); continue
            if re.search(r"-MSD?\d*$", lab_id) or re.match(r"PR \d", r["ResultsComments"] or ""):
                self.exclude(ds, "qc"); continue
            if surrogate(a, unit):
                self.exclude(ds, "surrogate"); continue
            if non_pesticide(a):
                self.exclude(ds, "non_pesticide"); continue
            q = (r["ResultQualCode"] or "").strip()
            v = fm(r["Result"])
            if q == "ND":
                st = "non_detect"
                if v is not None and float(v) < 0:
                    v = "ND"
            elif q == "DNQ":
                st = "estimated_detect"
            elif q == "=" and v is not None and float(v) >= 0:
                st = "reported_zero" if float(v) == 0 else "detect"
            else:
                self.exclude(ds, "not_reported"); continue
            sid = r["StationCode"]
            lat, lon = fm(r["Latitude"]), fm(r["Longitude"])
            if lat is not None and float(lat) < 0:
                lat = lon = None
            med, hold = medium(r["MatrixName"] or "", "", r["FractionName"], "", unit)
            if sid in CEDEN_WASTEWATER:
                med, hold = "Wastewater", "wastewater_or_septic"
            qa = ["CEDEN"]
            if r["Project"]:
                qa.append("project=" + r["Project"])
            if r["QACode"] and r["QACode"] != "None":
                qa.append("QACode=" + r["QACode"])
            if r["DataQuality"]:
                qa.append("DataQuality=" + r["DataQuality"])
            if r["Datum"]:
                qa.append("datum=" + r["Datum"])
            ident = (sid, d, str(r["CollectionTime"]), str(r["LocationCode"]), str(r["CollectionDepth"]),
                     lab_id, r["MatrixName"], r["MethodName"], a, r["FractionName"])
            self.add(ds, "ceden", ident, qa, hold,
                     agency=r["Program"], state="CA", station_id=sid, station_name=T(r["StationName"]),
                     sample_id=T(lab_id) or T(r["SampleID"]), sample_date=d, media=med,
                     sample_type=T(r["SampleTypeCode"]), analyte=a, result_reported=v,
                     numeric_value=v if is_num(v) else None, qualifier=q, detect_status=st,
                     reporting_limit=limc(r["RL"]), mdl=limc(r["MDL"]), unit=T(unit),
                     method=T(r["MethodName"]), fraction=T(r["FractionName"]), latitude=lat, longitude=lon)
        con.close()

    def run(self):
        ds = "mn_cedar_river_wqp"
        self.legacy(ds, "mncedar_Result/result.csv", self.stations("mncedar_Station/station.csv"), "MN",
                    lambda r, s: s.get("StateCode") == "27", lambda r, s: ["area=Upper Cedar HUC 07080201"])
        self.legacy(ds, "mndodge_Result/result.csv", self.stations("mndodge_Station/station.csv"), "MN",
                    lambda r, s: r["OrganizationIdentifier"] == "MNDA_PESTICIDE",
                    lambda r, s: ["area=Dodge County, Zumbro River watershed"])
        self.std("mn_mda_pesticide_wqp", "mda", "MN",
                 lambda r, s: True if s.get("HUCEightDigitCode", "")[:4] in MDA_HUC4 else "outside_huc4_window")

        gj = json.loads((self.raw / "hcfcd.geojson").read_text(encoding="utf-8"))
        polys = [(f["properties"]["WTSHNAME"], f["geometry"]) for f in gj["features"]]
        hs = {}
        for sid, s in self.stations("houston_Station/station.csv").items():
            if not s["LatitudeMeasure"]:
                continue
            x, y = float(s["LongitudeMeasure"]), float(s["LatitudeMeasure"])
            for name, g in polys:
                if in_geometry(x, y, g):
                    hs[sid] = name
        hs["TCEQMAIN-11292"] = "downstream Houston Ship Channel turning basin"

        def hkeep(r, s):
            org = r["OrganizationIdentifier"]
            if r["MonitoringLocationIdentifier"] not in hs:
                return False
            return org == "TCEQMAIN" or (org == "USGS-TX" and r["ActivityMediaSubdivisionName"] in ("Surface Water", "Groundwater"))

        self.std("tx_houston_buffalo_bayou_wqp", "houston", "TX", hkeep, "hou",
                 lambda r: r["Location_Identifier"] in hs and r["Activity_MediaSubdivision"].lower() in ("surface water", "groundwater"),
                 lambda r, s: ["area=" + hs[r["MonitoringLocationIdentifier"]]],
                 lambda r: ["area=" + hs[r["Location_Identifier"]]])

        ia = CFG["iowa_sites"]
        ds = "ia_cedar_shellrock_wqp"
        self.legacy(ds, "ia_Result.csv", self.stations("ia_Station.csv"), "IA",
                    lambda r, s: "overlap_21IOWA_legacy_copy" if r["OrganizationIdentifier"] == "21IOWA" else True,
                    lambda r, s: ["river=" + ia[r["MonitoringLocationIdentifier"]]])
        self.wqx3(ds, "ia", lambda r: r["Location_Identifier"] in ia, lambda r: ["river=" + ia[r["Location_Identifier"]]])
        self.std("al_act_basin_wqp", "act", "AL", w3="act")
        self.std("ks_statewide_wqp", "ks", "KS", w3="ks")
        self.std("tn_al_tennessee_basin_wqp", "tn", "", w3="tn")
        self.std("ca_santa_monica_bay_wqp", "sm", "CA")
        self.ceden()
        self.scrub()
        self.key()

    def scrub(self):
        neutral = CFG["neutral_site_names"]
        wells = {}
        for r in self.rows:
            sid = r["station_id"]
            if r["_source"] != "ceden" and is_well(r["sample_type"]):
                code = self.well_use.get(sid) if r["state"] == "MN" else None
                if code in MONITORING_WELL_CODES:
                    r["station_name"] = "Monitoring well " + sid.split("-")[-1]
                    continue
                wells.setdefault(sid, (r["state"], round(float(r["latitude"]), 2), round(float(r["longitude"]), 2)))
            elif sid in neutral:
                r["station_name"] = neutral[sid]
            elif r["station_name"]:
                r["station_name"] = re.sub(r"\s+", " ", r["station_name"]).strip()
        # Opaque ids: numbered within each state by rounded location.
        opaque = {}
        per_state = collections.Counter()
        for sid in sorted(wells, key=lambda s: (wells[s], s)):
            st = wells[sid][0]
            per_state[st] += 1
            opaque[sid] = f"groundwater-well-{st.lower()}-{per_state[st]:03d}"
        samples = {}
        for r in self.rows:
            sid = r["station_id"]
            if sid not in opaque:
                continue
            new = opaque[sid]
            _, lat, lon = wells[sid]
            old_sample = r["sample_id"]
            sk = (new, old_sample)
            if sk not in samples:
                samples[sk] = f"{new}-s{sum(1 for k in samples if k[0] == new) + 1}"
            r["station_id"] = new
            r["station_name"] = "Groundwater well"
            r["sample_id"] = samples[sk]
            r["latitude"], r["longitude"] = f"{lat:.2f}", f"{lon:.2f}"
            r["qa_note"] += "; privacy=coarsened_well"
            # Rebuild the identity from scrubbed values only.
            r["_ident"] = (new, samples[sk], r["sample_date"], r["analyte"], r["fraction"], r["method"],
                           r["result_reported"], r["qualifier"])
            self.stats[r["dataset"]]["coarsened_well_rows"] += 1
        self.well_counts = dict(per_state)

    def key(self):
        seen = collections.Counter()
        for r in self.rows:
            digest = hashlib.sha256("\x1f".join(str(x or "") for x in (r["station_id"],) + tuple(r["_ident"])).encode()).hexdigest()[:20]
            path = f"{r['_source']}:{digest}"
            seen[(r["dataset"], path)] += 1
            n = seen[(r["dataset"], path)]
            r["source_path"] = path
            r["source_line"] = n
            r["result_key"] = f"{r['dataset']}|{path}|{n}"
            del r["_source"], r["_ident"]
        self.rows.sort(key=lambda r: (r["dataset"], r["station_id"], r["sample_date"], r["sample_id"] or "",
                                      r["analyte"], r["result_key"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, help="scratch directory for raw downloads, outside the repository")
    ap.add_argument("--download", action="store_true", help="download any missing raw files first")
    ap.add_argument("--out", default=str(OUT_PATH))
    ap.add_argument("--stats", default=str(STATS_PATH))
    args = ap.parse_args()
    raw = Path(args.work)
    if args.download:
        download(raw)
    b = Builder(raw)
    b.run()
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(b.rows)
    with open(args.out, "wb") as fh, gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=0, compresslevel=9) as gz:
        gz.write(buf.getvalue().encode("utf-8"))
    stats = {"rows": len(b.rows), "coarsened_wells": b.well_counts,
             "datasets": {k: dict(sorted(v.items())) for k, v in sorted(b.stats.items())}}
    Path(args.stats).write_text(json.dumps(stats, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
