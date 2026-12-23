#!/usr/bin/env python3
"""Harvest Iowa DNR (21IOWA_WQX / AQuIA) surface-water pesticide monitoring results (2020-2026) via Water Quality Portal.

Downloads public pesticide water-monitoring results and station metadata from the
Water Quality Portal (waterqualitydata.us), normalizes to compact CSVs, strips
free-text comments and any personnel identifiers, and writes normalize_summary.json.
Water-monitoring results are not pesticide applications and are documented only.
"""
import collections
import csv
import hashlib
import io
import json
import os
import urllib.request

RESULTS_URL = "https://www.waterqualitydata.us/data/Result/search?organization=21IOWA_WQX&characteristicType=Organics%2C%20Pesticide&siteType=Stream&siteType=Lake%2C%20Reservoir%2C%20Impoundment&startDateLo=01-01-2020&mimeType=csv&zip=no"
STATIONS_URL = "https://www.waterqualitydata.us/data/Station/search?organization=21IOWA_WQX&characteristicType=Organics%2C%20Pesticide&siteType=Stream&siteType=Lake%2C%20Reservoir%2C%20Impoundment&startDateLo=01-01-2020&mimeType=csv&zip=no"
OUT_RESULTS = "iowa-dnr-surface-water-pesticides-2020-2026.csv"
OUT_STATIONS = "iowa-dnr-surface-water-stations-2020-2026.csv"

HERE = os.path.dirname(os.path.abspath(__file__))

def fetch_bytes(url: str, timeout: int = 180) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "SprayMapDataHarvest/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    raw_stations = fetch_bytes(STATIONS_URL)
    raw_results = fetch_bytes(RESULTS_URL)

    stations_by_id = {}
    station_rows = []
    reader = csv.DictReader(io.StringIO(raw_stations.decode("utf-8-sig", errors="replace")))
    for r in reader:
        loc_id = (r.get("MonitoringLocationIdentifier") or "").strip()
        if not loc_id:
            continue
        row = {
            "organization_id": (r.get("OrganizationIdentifier") or "").strip(),
            "organization_name": (r.get("OrganizationFormalName") or "").strip(),
            "location_id": loc_id,
            "location_name": (r.get("MonitoringLocationName") or "").strip(),
            "location_type": (r.get("MonitoringLocationTypeName") or "").strip(),
            "huc8": (r.get("HUCEightDigitCode") or "").strip(),
            "lat": (r.get("LatitudeMeasure") or "").strip(),
            "lon": (r.get("LongitudeMeasure") or "").strip(),
            "state_fips": (r.get("StateCode") or "").strip(),
            "county_fips": (r.get("CountyCode") or "").strip(),
            "provider": (r.get("ProviderName") or "").strip(),
        }
        stations_by_id[loc_id] = row
        station_rows.append(row)

    station_fields = [
        "organization_id", "organization_name", "location_id", "location_name",
        "location_type", "huc8", "lat", "lon", "state_fips", "county_fips", "provider"
    ]
    stations_path = os.path.join(HERE, OUT_STATIONS)
    with open(stations_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=station_fields)
        w.writeheader()
        w.writerows(station_rows)

    result_fields = [
        "organization_id", "activity_date", "location_id", "location_name", "location_type",
        "lat", "lon", "media", "characteristic", "detection_condition",
        "measure_value", "measure_unit", "sample_fraction", "detection_limit", "detection_limit_unit",
        "provider"
    ]
    results_path = os.path.join(HERE, OUT_RESULTS)
    n_rows = 0
    n_detected = 0
    by_org = collections.Counter()
    by_year = collections.Counter()
    by_chem = collections.Counter()
    by_chem_detected = collections.Counter()
    by_site_type = collections.Counter()
    min_date, max_date = None, None

    r_reader = csv.DictReader(io.StringIO(raw_results.decode("utf-8-sig", errors="replace")))
    with open(results_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=result_fields)
        w.writeheader()
        for r in r_reader:
            loc_id = (r.get("MonitoringLocationIdentifier") or "").strip()
            st = stations_by_id.get(loc_id, {})
            org = (r.get("OrganizationIdentifier") or st.get("organization_id") or "").strip()
            dt = (r.get("ActivityStartDate") or "").strip()
            chem = (r.get("CharacteristicName") or "").strip()
            det_cond = (r.get("ResultDetectionConditionText") or "").strip()
            val = (r.get("ResultMeasureValue") or "").strip()
            unit = (r.get("ResultMeasure/MeasureUnitCode") or "").strip()
            frac = (r.get("ResultSampleFractionText") or "").strip()
            dl_val = (r.get("DetectionQuantitationLimitMeasure/MeasureValue") or "").strip()
            dl_unit = (r.get("DetectionQuantitationLimitMeasure/MeasureUnitCode") or "").strip()
            media = (r.get("ActivityMediaName") or "").strip()
            prov = (r.get("ProviderName") or st.get("provider") or "").strip()

            w.writerow({
                "organization_id": org,
                "activity_date": dt,
                "location_id": loc_id,
                "location_name": st.get("location_name", ""),
                "location_type": st.get("location_type", ""),
                "lat": st.get("lat", ""),
                "lon": st.get("lon", ""),
                "media": media,
                "characteristic": chem,
                "detection_condition": det_cond,
                "measure_value": val,
                "measure_unit": unit,
                "sample_fraction": frac,
                "detection_limit": dl_val,
                "detection_limit_unit": dl_unit,
                "provider": prov,
            })
            n_rows += 1
            by_org[org] += 1
            if dt:
                if min_date is None or dt < min_date:
                    min_date = dt
                if max_date is None or dt > max_date:
                    max_date = dt
                by_year[dt[:4]] += 1
            if chem:
                by_chem[chem] += 1
            by_site_type[st.get("location_type", "unknown")] += 1
            # Detected if numeric value present and not "Not Detected"
            if val and "not detect" not in det_cond.lower() and "below" not in det_cond.lower():
                n_detected += 1
                if chem:
                    by_chem_detected[chem] += 1

    summary = {
        "results_url": RESULTS_URL,
        "stations_url": STATIONS_URL,
        "raw_results_sha256": sha256_bytes(raw_results),
        "raw_stations_sha256": sha256_bytes(raw_stations),
        "normalized_results_csv": OUT_RESULTS,
        "normalized_results_sha256": sha256_file(results_path),
        "normalized_stations_csv": OUT_STATIONS,
        "normalized_stations_sha256": sha256_file(stations_path),
        "station_count": len(station_rows),
        "result_count": n_rows,
        "detected_count": n_detected,
        "min_date": min_date,
        "max_date": max_date,
        "by_org": dict(by_org.most_common()),
        "by_year": dict(sorted(by_year.items())),
        "by_site_type": dict(by_site_type.most_common()),
        "top_detected_chemicals": by_chem_detected.most_common(15),
    }
    with open(os.path.join(HERE, "normalize_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps({
        "csv": OUT_RESULTS,
        "stations": len(station_rows),
        "results": n_rows,
        "detected": n_detected,
        "dates": [min_date, max_date],
        "orgs": dict(by_org.most_common(5)),
    }))

if __name__ == "__main__":
    main()
