#!/usr/bin/env python3
"""Normalize Indiana Department of Environmental Management surface-water pesticide results.

Monitoring results, not applications. This script does not touch any database.
It writes a gzip CSV in the staging.water_monitoring_results layout, which
build_public_extract.py reads to regenerate the map layer.

    python3 data/water-monitoring/normalize_indiana_monitoring.py --work <dir> --download
    python3 data/water-monitoring/normalize_indiana_monitoring.py --work <dir>

--work is a scratch directory outside the repository for the raw downloads.
"""

from __future__ import annotations

import argparse
import collections
import csv
import gzip
import io
import json
import re
import sys
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import normalize_followup_monitoring as nf  # noqa: E402

COLUMNS = nf.COLUMNS
DATASET = "in_idem_fixed_station_wqp"
AGENCY = "Indiana Department of Environmental Management"
ORG = "INSTOR_WQX"
OUT_PATH = HERE / "indiana_monitoring_results.csv.gz"
STATS_PATH = HERE / "indiana_monitoring_stats.json"
START = "2024-01-01"
END = "2026-05-26"
# IDEM Fixed Station Monitoring projects for 2024, 2025 and 2026.
PROJECTS = {"2187", "2214", "2240"}
DEA = "2-Chloro-6-ethylamino-4-amino-s-triazine"
TAIL = "&mimeType=csv&dataProfile=basicPhysChem&startDateLo=01-01-2024&zip=yes"
QUERIES = {
    "pesticides": "characteristicType=Organics%2C%20Pesticide",
    # The portal files this atrazine breakdown product outside the pesticide type.
    "desethylatrazine": "characteristicName=" + urllib.parse.quote(DEA),
}
NAMES = {
    DEA: "Desethylatrazine",
    "2-Chloro-4-isopropylamino-6-amino-s-triazine": "Deisopropylatrazine",
}
# One sample whose ug/L panel reads about 10 ug/L for nearly every chemical,
# including long-banned insecticides, while its ng/L panel is ordinary.
SPIKED_SAMPLE = "INSTOR_WQX-AC46432.LAB.CHEM"
# Endrin and DDT detections from one week, matched by field blanks that week.
BLANK_CONTAMINATION = {"Endrin", "p,p'-DDT"}
BLANK_WEEK = ("2024-11-14", "2024-11-18")
# A field blank taken ten minutes after this sample was heavily contaminated.
BLANK_DAY = ("INSTOR_WQX-2011", "2024-05-22")


def download(raw: Path) -> None:
    for key, query in QUERIES.items():
        nf.fetch(f"{nf.WQX3}organization={ORG}&{query}{TAIL}", raw / f"{key}.zip")


def number(value: str) -> str:
    value = value.strip()
    return "0" + value if value.startswith(".") else value


def project_id(value: str) -> str:
    try:
        ids = json.loads(value)
    except ValueError:
        return value.strip()
    return str(ids[0]) if isinstance(ids, list) and len(ids) == 1 else value


def site_name(r: dict) -> str:
    desc = re.sub(r"\s+", " ", r["Location_Description"]).strip()
    code = r["Location_Name"].strip()
    if not desc:
        return "Monitoring site " + code
    desc = desc.replace(" @ ", " at ")
    county = r["Location_CountyName"].strip()
    if county and "," not in desc:
        desc += f", {county} County"
    return f"{desc} ({code})"


class Builder(nf.Builder):
    def __init__(self, raw: Path):
        self.raw = raw
        self.rows = []
        self.stats = collections.defaultdict(collections.Counter)

    def run(self):
        S = self.stats[DATASET]
        seen = set()
        for key in QUERIES:
            for r in nf.read_zip_csv(self.raw / f"{key}.zip"):
                S["raw"] += 1
                d = r["Activity_StartDate"]
                if r["Org_Identifier"] != ORG or d < START or d > END:
                    S["outside_window"] += 1; continue
                if r["Activity_Media"] != "Water":
                    S["out_of_scope_" + r["Activity_Media"].lower()] += 1; continue
                if project_id(r["Project_Identifier"]) not in PROJECTS:
                    S["out_of_scope_other_project"] += 1; continue
                rid = r["Result_MeasureIdentifier"]
                if rid in seen:
                    S["duplicate"] += 1; continue
                seen.add(rid)
                if r["Location_Type"].startswith("Facility Public Water Supply"):
                    # Intake locations are not published on the map.
                    S["out_of_scope_water_supply_intake"] += 1; continue
                at = r["Activity_TypeCode"]
                if at.startswith("Quality Control"):
                    self.exclude(DATASET, "qc"); continue
                source_name = r["Result_Characteristic"].strip()
                unit = r["Result_MeasureUnit"].strip()
                if nf.surrogate(source_name, unit):
                    self.exclude(DATASET, "surrogate"); continue
                if nf.non_pesticide(source_name):
                    self.exclude(DATASET, "non_pesticide"); continue
                if r["Result_StatisticalBase"]:
                    self.exclude(DATASET, "statistic"); continue
                a = NAMES.get(source_name, source_name)
                cond = r["Result_ResultDetectionCondition"].strip()
                q = r["Result_MeasureQualifierCode"].strip()
                v = number(r["Result_Measure"])
                lv = number(r["DetectionLimit_MeasureA"])
                lu = r["DetectionLimit_MeasureUnitA"].strip()
                lim = nf.limit(lv, lu, unit)
                qa = [r["ProviderName"], "project=" + project_id(r["Project_Identifier"])]
                if a != source_name:
                    qa.append("source_analyte=" + source_name)
                if r["DetectionLimit_TypeA"]:
                    qa.append("limit_type=" + r["DetectionLimit_TypeA"])
                hold = None
                if cond == "Present Below Quantification Limit" and not v:
                    # IDEM records every unquantified result this way, field blanks included.
                    st = "non_detect"
                    S["idem_below_limit_as_nondetect"] += 1
                    if q:
                        qa.append("qualifier=" + q)
                elif not cond and nf.is_num(v) and float(v) > 0:
                    if q == "J" or r["Result_MeasureType"] == "Estimated":
                        st, note = nf.estimated(v, lim)
                        if note:
                            qa.append(note)
                    else:
                        st = "detect"
                else:
                    self.exclude(DATASET, "not_reported"); continue
                sid = r["Location_Identifier"]
                sample = r["Activity_ActivityIdentifier"]
                stype = r["Location_Type"]
                med, mhold = nf.medium("Water", r["Activity_MediaSubdivision"], r["Result_SampleFraction"], stype, unit)
                hold = mhold
                if at != "Sample-Routine":
                    hold = "unclear_sample_type"
                if unit not in ("ug/L", "ng/L"):
                    hold = "unit_mixup"
                if sample == SPIKED_SAMPLE and unit == "ug/L":
                    hold = "suspected_spiked_sample"
                elif unit == "ng/L" and nf.is_num(lv) and float(lv) >= 400:
                    hold = "implausible_magnitude"
                elif st != "non_detect" and a in BLANK_CONTAMINATION and BLANK_WEEK[0] <= d <= BLANK_WEEK[1]:
                    hold = "field_blank_contamination"
                elif st != "non_detect" and unit == "ng/L" and (sid, d) == BLANK_DAY:
                    hold = "field_blank_contamination"
                self.add(DATASET, "wqx3", (ORG, rid, sample, d, source_name, unit), qa, hold,
                         agency=AGENCY, state="IN", station_id=sid, station_name=site_name(r),
                         sample_id=sample, sample_date=d, media=med, sample_type=nf.T(stype), analyte=a,
                         result_reported=nf.T(v), numeric_value=v if nf.is_num(v) else None,
                         qualifier=nf.T(cond) or nf.T(q), detect_status=st, detection_limit=lim,
                         unit=nf.T(unit), fraction=nf.T(r["Result_SampleFraction"]),
                         latitude=nf.T(r["Location_Latitude"]), longitude=nf.T(r["Location_Longitude"]))
        self.key()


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
    stats = {"rows": len(b.rows), "datasets": {k: dict(sorted(v.items())) for k, v in sorted(b.stats.items())}}
    Path(args.stats).write_text(json.dumps(stats, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
