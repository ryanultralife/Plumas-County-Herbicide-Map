#!/usr/bin/env python3
"""Normalize the Solano County Water Agency NPDES annual aquatic herbicide application reports, 2020-2025.

Source: Solano County Water Agency response (received 2026-12-23) to a California Public Records Act
request. Six PDFs, all with a text layer, prepared by the Agency's consultant:
  2020 SCWA No Use Letter.pdf          no aquatic algaecide or herbicide applications in 2020
  2021 SCWA No Use Letter.pdf          no aquatic algaecide or herbicide applications in 2021
  2022 SCWA Annual Report.pdf          one monitored glyphosate treatment, Horse Creek, 2022-09-29 to 2022-10-07
  2023 Solano County WA Annual Report.pdf   one monitored glyphosate treatment, Ulatis Creek, 2023-09-27 to 2023-10-30
  2024 Solano County WA - Annual Report.pdf one monitored glyphosate treatment, A-1 Channel, 2024-09-05 to 2024-09-27
  2025 Solano County WA - Annual Report.pdf one monitored glyphosate treatment, A-1 Channel, November 2025
                                        (treatment dates not stated; monitoring samples 2025-11-11 to 2025-11-18)

Each annual report describes one monitored application event per year (the permit requires sampling of
one application event per environmental setting per year) and gives water-quality samples with
coordinates. It gives no product name beyond "glyphosate-containing", no amount, no acreage and no
applicator. The reports are self-monitoring reports under the statewide aquatic pesticide NPDES permit
(WQO 2013-0002-DWQ, CAG990005).

Writes under the output folder (default data/incoming/2026-12/scwa):
  scwa-annual-reports-2020-2025.csv        one row per report year: aquatic use yes/no, waterbody, dates
  scwa-treatment-events-2022-2025.csv      one row per monitored treatment, public.applications column order
                                           (+ loc_quality), NOT loaded (see README: PUR overlap unresolved)
  scwa-monitoring-samples-2022-2025.csv    Table 1 sample rows (monitoring results, not applications)
  normalize_summary.json                   counts, SHA-256 of the source PDFs, checks

Privacy: names, signatures, phone numbers and addresses in the letters and certification pages are not
read into any output. Only the Agency name is kept.

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_scwa.py <folder with the six PDFs> [--out DIR]
"""
import argparse, csv, hashlib, json, os, re, subprocess, sys

FILES = {
    2020: "2020 SCWA No Use Letter.pdf",
    2021: "2021 SCWA No Use Letter.pdf",
    2022: "2022 SCWA Annual Report.pdf",
    2023: "2023 Solano County WA Annual Report.pdf",
    2024: "2024 Solano County WA - Annual Report.pdf",
    2025: "2025 Solano County WA - Annual Report.pdf",
}
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "url", "pulled", "acres", "loc_quality"]
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                      "August", "September", "October", "November", "December"], 1)}

def text(path):
    return subprocess.run(["pdftotext", "-layout", path, "-"], check=True, capture_output=True, text=True).stdout

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()

def iso(month, day, year):
    return f"{int(year):04d}-{MONTHS[month]:02d}-{int(day):02d}"

def mdy(s):
    m, d, y = s.split("/")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"

def stype_pre(rest):
    return next((s for s in ["BG", "Event", "Duplicate", "Blank", "Post"] if re.search(r"\b" + s + r"\b", rest)), "")

def parse_samples(t, year):
    """Table 1 rows: a date line, with coordinates on the lines around it."""
    lines = t.splitlines()
    start = next(i for i, l in enumerate(lines) if "Table 1: Summary of Glyphosate Monitoring Data" in l and i > 100)
    end = next(i for i in range(start, len(lines)) if lines[i].lstrip().startswith("Notes"))
    block = lines[start:end]
    rows = []
    for i, l in enumerate(block):
        m = re.match(r"\s*(\d{1,2}/\d{1,2}/\d{4})\s+(\d{1,2}:\d\d)\s+(.*)", l)
        if not m: continue
        rest = m.group(3)
        lat = lon = None
        window = block[max(0, i - 2): i + 3]
        lats, lons = [], []
        for w in window:
            lats += re.findall(r"(?<![\d.])(3\d\.\d{5,})", w)
            lons += re.findall(r"(-12\d\.\d{5,})", w.replace("\u2010", "-").replace("\u2011", "-").replace("\u2212", "-"))
        # choose the coordinate pair closest to this row: same line first, else nearest line
        stype = stype_pre(rest)
        best = None
        for j, w in (enumerate(window) if stype != "Blank" else []):
            la = re.findall(r"(?<![\d.])(3\d\.\d{5,})", w)
            if la:
                dist = abs((max(0, i - 2) + j) - i)
                if best is None or dist < best[0]: best = (dist, la[0], j)
        if best is not None:
            lat = float(best[1])
            for j in range(best[2], len(window)):
                lo = re.findall(r"(-12\d\.\d{5,})", window[j].replace("\u2010", "-").replace("\u2011", "-").replace("\u2212", "-"))
                if lo: lon = float(lo[0]); break
        site = "Horse Creek" if "Horse Creek" in t else ("Ulatis Creek" if "Ulatis Creek" in rest or ("Ulatis Creek" in t and "A-1" not in t and "A\u20101" not in t) else "A-1 Channel")
        nums = rest
        gly = None
        gm = re.findall(r"ND \(<\s*[\d.]+\)|(?<![\d.,])\d+(?:\.\d+)?(?=\s+700\s*$)", l)
        rows.append(dict(year=year, sample_date=mdy(m.group(1)), time=m.group(2), site=site, sample_type=stype,
                         lat=lat if lat is not None else "", lon=lon if lon is not None else "",
                         glyphosate_ug_l=(gm[-1] if gm else ""), line=l.strip()))
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--out", default=os.path.join(root, "data", "incoming", "2026-12", "scwa"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    reports, events, samples, hashes = [], [], [], {}
    for year, fn in FILES.items():
        p = os.path.join(a.raw, fn)
        hashes[fn] = sha(p)
        t = text(p)
        flat = " ".join(t.split())
        if year in (2020, 2021):
            assert re.search(r"no aquatic applications|No applications of algaecides", flat), year
            reports.append(dict(year=year, report_type="No-use letter", aquatic_applications="none reported",
                                monitored_waterbody="", treatment_start="", treatment_end="",
                                note=f"Letter states the Agency made no aquatic applications of algaecides or aquatic herbicides in {year}."))
            continue
        water = None
        m = re.search(r"application was made to the ([^,]+),", flat)
        if m: water = m.group(1).strip()
        start = end = ""
        m = re.search(r"treatment began on ([A-Z][a-z]+ \d{1,2}, \d{4}) and completed on ([A-Z][a-z]+ \d{1,2}, \d{4})", flat)
        if not m:
            m = re.search(r"treatment was initiated on ([A-Z][a-z]+ \d{1,2}, \d{4}) and was deemed complete on ([A-Z][a-z]+ \d{1,2}, \d{4})", flat)
        if m:
            s = m.group(1).replace(",", "").split(); e = m.group(2).replace(",", "").split()
            start = iso(s[0], s[1], s[2]); end = iso(e[0], e[1], e[2])
        ss = parse_samples(t, year)
        samples += ss
        bg = next((s for s in ss if s["sample_type"] == "BG"), None)
        reports.append(dict(year=year, report_type="Annual self-monitoring report", aquatic_applications="yes (glyphosate-containing herbicide)",
                            monitored_waterbody=water or "", treatment_start=start, treatment_end=end,
                            note="One monitored application event described." + ("" if start else " Treatment start and end dates are not stated; monitoring sample dates are listed instead.")))
        events.append(dict(year=year, water=water, start=start, end=end, bg=bg, samples=ss))
    # events -> applications-shaped rows (prepared, not loaded)
    out_events = []
    for e in events:
        bg = e["bg"]
        lat = bg["lat"] if bg and bg["lat"] != "" else ""
        lon = bg["lon"] if bg and bg["lon"] != "" else ""
        if e["start"]:
            y, m, d = e["start"].split("-"); date = f"{m}/{d}/{y}"; precision = "day (treatment start)"
        else:
            date = ""; precision = "month only: monitoring samples 2025-11-11 to 2025-11-18; treatment dates not stated"
        out_events.append({
            "app_id": f"cpra-scwa:{e['year']}:monitored-treatment", "source": "cpra-scwa", "region": "sacramento-valley",
            "date": date, "year": e["year"], "lat": lat, "lon": lon, "county": "Solano", "land_type": "other",
            "owner": "Solano County Water Agency", "product": "Glyphosate-containing aquatic herbicide (product not named)",
            "active_ingredient": "GLYPHOSATE", "amount": "", "unit": "", "method": "", "activity": "Aquatic weed control, flood control channel",
            "project": e["water"] or "", "status": "completed", "url": "", "pulled": "2026-12-23", "acres": "",
            "loc_quality": "sample_point" if lat != "" else "",
            "treatment_start": e["start"], "treatment_end": e["end"], "date_precision": precision,
            "waterbody": e["water"] or "", "loaded": "no"})
    with open(os.path.join(a.out, "scwa-annual-reports-2020-2025.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(reports[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(reports)
    with open(os.path.join(a.out, "scwa-treatment-events-2022-2025.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(out_events[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(out_events)
    scols = ["year", "sample_date", "time", "site", "sample_type", "lat", "lon", "glyphosate_ug_l"]
    with open(os.path.join(a.out, "scwa-monitoring-samples-2022-2025.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, scols, lineterminator="\n", extrasaction="ignore"); w.writeheader(); w.writerows(samples)
    summ = dict(source_sha256=hashes, reports=len(reports), no_use_years=[r["year"] for r in reports if r["aquatic_applications"] == "none reported"],
                monitored_treatments=len(out_events), monitoring_samples=len(samples),
                samples_by_year={y: sum(1 for s in samples if s["year"] == y) for y in (2022, 2023, 2024, 2025)},
                loaded_rows=0)
    json.dump(summ, open(os.path.join(a.out, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))
    for r in reports: print(r)
    for r in out_events: print({k: r[k] for k in ("app_id", "date", "lat", "lon", "waterbody", "treatment_start", "treatment_end")})
    for s in samples: print(s["year"], s["sample_date"], s["time"], s["site"], s["sample_type"], s["lat"], s["lon"], s["glyphosate_ug_l"], "|", s["line"][:150])

if __name__ == "__main__":
    main()
