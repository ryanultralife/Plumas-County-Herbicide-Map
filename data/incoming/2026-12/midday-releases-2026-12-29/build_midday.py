#!/usr/bin/env python3
"""Build staged-row CSVs for the 2026-12-29 midday out-of-state releases.
Raw files stay outside git. Free text, staff names and contact details are not written."""
import csv, json, hashlib
from pathlib import Path

OUT = Path(__file__).resolve().parent

def write_csv(name, rows, fields):
    p = OUT / name
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})
    return p

SR = ["state_abbr","source_key","record_id","year","county","operator","activity","chemical","helicopter","acres","lat","lon","raw_props"]

def sr(state, key, rid, year, county, operator, activity, chemical, acres, lat, lon, props):
    return {
        "state_abbr": state, "source_key": key, "record_id": rid, "year": year,
        "county": county, "operator": operator, "activity": activity, "chemical": chemical,
        "helicopter": "false", "acres": "" if acres is None else acres,
        "lat": "" if lat is None else lat, "lon": "" if lon is None else lon,
        "raw_props": json.dumps(props, sort_keys=True, ensure_ascii=False),
    }

ADAMS = "co_adams_county_parks_spraying_2026"

# Shapefile survey records. Coordinates are the midpoint of the recorded line, or empty when the feature has no geometry.
survey = [
    dict(n=1, gid="{1699B51A-DDBF-41BB-AC8E-01789ED2B885}", date="2026-07-16", spray="Spot spray", method="Handgun", chem="Buccaneer 5lb Glyphosate", acres=2.0, mix=18.0, start=18.0, end=0.0, lat=None, lon=None, site="Fairground rock beds, parking lots and sidewalks", flag=""),
    dict(n=2, gid="{780AA55A-6E0B-43FA-80CB-159B76D26070}", date="2026-07-16", spray="Broadcast spray", method="Boom", chem="Speed Zone", acres=8.0, mix=80.0, start=100.0, end=20.0, lat=39.876125, lon=-104.907828, site="South Platte River Trail", flag=""),
    dict(n=3, gid="{4FCA7B9B-037A-4FA1-A1E1-FC236F519D54}", date="2026-08-05", spray="Spot spray", method="Handgun", chem="Buccaneer 5lb Glyphosate; Surfactant", acres=2.1, mix=19.0, start=24.0, end=5.0, lat=39.83307, lon=-104.948517, site="South Platte River Trail", flag=""),
    dict(n=4, gid="{014CFD54-5844-4898-837D-F0F54680B17A}", date="2026-10-07", spray="Spot spray", method="Handgun", chem="Whetstone; Allagare 2-4-D Aquatic", acres=0.5, mix=0.5, start=50.0, end=45.0, lat=None, lon=None, site="South Platte River Trail", flag="Start level 50 and end level 45 differ by 5, but AmtMixUsed is 0.5. Tank figures disagree and are kept out of totals. Recorded acres 0.5 are left as recorded. Already asked.", tank_only=True),
    dict(n=5, gid="{14B212F2-25DA-4ED8-965E-B151777EC163}", date="2026-10-07", spray="Spot spray", method="Handgun", chem="Whetstone; Allagare 2-4-D Aquatic", acres=0.5, mix=5.0, start=45.0, end=40.0, lat=None, lon=None, site="Right of way; Rotella park", flag=""),
    dict(n=6, gid="{1817715F-EEE0-4A04-9FC9-EB7AF5AFA7B5}", date="2026-10-08", spray="Spot spray", method="Handgun", chem="Whetstone; Allagare 2-4-D Aquatic", acres=3.5, mix=35.0, start=0.0, end=5.0, lat=None, lon=None, site="Clear Creek Trail", flag="Start level is 0 and end level is 5, but AmtMixUsed is 35. Tank figures disagree and are kept out of totals. Recorded acres 3.5 match AmtMixUsed divided by the tank-mix rate of 10 and are left as recorded. Already asked.", tank_only=True),
    dict(n=7, gid="{781F371B-E136-4169-8810-CCFC338B9F50}", date="2026-10-14", spray="Broadcast spray", method="Boom", chem="Other: Imidacloprid", acres=30.0, mix=300.0, start=300.0, end=0.0, lat=None, lon=None, site="Rotella Park", flag="Chemical 1 is entered as Other. The new-chemical field says Imidacloprid, EPA 53883-514. Already asked which product Other is."),
    dict(n=8, gid="{F376B67C-BB77-41C4-A263-996E27B36153}", date="2026-11-10", spray="Spot spray", method="Handgun", chem="Allagare 2-4-D Aquatic; Whetstone; Surfactant", acres=2.0, mix=20.0, start=40.0, end=20.0, lat=39.916492, lon=-104.885863, site="Right of way", flag=""),
    dict(n=9, gid="{DB8AC26E-6D64-4E0F-AAD9-4999139CEF08}", date="2026-12-07", spray="Rodent bait", method="Scoop", chem="Rozol", acres=1.0, mix=0.0, start=0.0, end=0.0, lat=39.892067, lon=-104.907838, site="Elaine T. Valente Open Space", flag="Rodent bait, not a herbicide."),
    dict(n=10, gid="{D5B91606-F09A-4E1F-AF90-18CB373648D9}", date="2026-12-07", spray="Bare ground", method="Handgun", chem="Chlorsulfuron 75", acres=1.3, mix=8.0, start=10.0, end=2.0, lat=39.925685, lon=-104.811152, site="Other land use", flag=""),
    dict(n=11, gid="{7B61E535-1887-47A4-BCEF-5670854A4EA8}", date="2026-12-07", spray="Rodent bait", method="Scoop", chem="Rozol", acres=1.0, mix=0.0, start=0.0, end=0.0, lat=39.861196, lon=-104.932642, site="Pelican Ponds Open Space", flag="Rodent bait, not a herbicide."),
]

adams_rows = []
for s in survey:
    props = {
        "record_type": "spraying survey record",
        "source_file": "ADCO Weeds Spraying shapefile",
        "date": s["date"],
        "spray_type": s["spray"],
        "method": s["method"],
        "globalid": s["gid"],
        "amt_mix_used_as_recorded": s["mix"],
        "start_level_as_recorded": s["start"],
        "end_level_as_recorded": s["end"],
        "site": s["site"],
        "acres_basis": "survey field: acres treated based on rate and amount used",
        "confidence": "medium" if s["flag"] else "high",
        "loc_quality": "midpoint of recorded line" if s["lat"] is not None else "no geometry",
        "counts_toward_totals": ("record count and recorded acres" if s.get("tank_only") else "record count; acres not used in totals") if s["flag"] else "record count",
    }
    if s["flag"]:
        props["flag"] = s["flag"]
        if s.get("tank_only"):
            props["tank_figures_in_totals"] = "no"
        else:
            props["acres_in_totals"] = "no"
    if s["lat"] is None:
        props["geometry_check"] = "shapefile geometry is null; the all-records PDF has no map for this record"
    adams_rows.append(sr("CO", ADAMS, f"adamsco_survey_{s['n']:02d}", 2026, "Adams", "Adams County Parks, Open Space and Cultural Arts", f"County parks spraying survey: {s['spray'].lower()} ({s['method'].lower()}), {s['date']}", s["chem"], s["acres"], s["lat"], s["lon"], props))

adams_rows.append(sr("CO", ADAMS, "adamsco_survey_20260319", 2026, "Adams", "Adams County Parks, Open Space and Cultural Arts", "County parks backpack spot spray, 2026-03-19", "Credit 41 Extra (71368-20)", None, 39.86841, -104.93055, {
    "record_type": "spraying survey record",
    "source_file": "sprayer session report archive, survey export dated 2026-03-19",
    "date": "2026-03-19",
    "spray_type": "Spot spray",
    "method": "Backpack sprayer",
    "site": "South parks shop",
    "confidence": "medium",
    "loc_quality": "point recorded on the survey export",
    "note": "Unlabeled numbers on the export are not read as acres or amounts.",
}))

# Session reports with a spray note. acres is filled only when the note states acres sprayed or used.
# duplicate_of marks the second device's copy of the April 22 fairground job.
sessions = [
    (1, "device A", "snapshot", "2026-04-14", "136th trail head to 104th trail head", "2,4-D (81927-38); Milestone (62719-519)", None, ""),
    (2, "device A", "snapshot", "2026-04-13", "136th trailhead to 120th trailhead", "Imitator Plus (19713-526)", 1.0, ""),
    (3, "device A", "snapshot", "2026-04-20", "Fairgrounds lakes, disc golf course and Park Boulevard areas", "2,4-D (81927-38); Milestone (62719-519)", 5.0, ""),
    (4, "device A", "snapshot", "2026-04-21", "Fairgrounds disc golf course area", "2,4-D (81927-38); Milestone (62719-519)", None, ""),
    (5, "device A", "snapshot", "2026-04-22", "Fairground disc golf", "Broadrange 55 (2217-813-2935)", None, "duplicate"),
    (6, "device A", "snapshot", "2026-04-28", "Aggregate Industries property and Mirada and Crystal property", "Broadrange 55 (2217-813-2935)", None, "two areas"),
    (7, "device A", "snapshot", "2026-04-06", "104th to end of Denver line, then Niver and sand", "Imitator Plus (19713-526)", 2.0, ""),
    (8, "device A", "snapshot", "2026-04-08", "Confluence up to Sheridan on Clear Creek Trail and 104th", "Imitator Plus (19713-526)", 2.0, ""),
    (9, "device A", "snapshot", "2026-07-15", "104 trailhead to 136 trailhead", "Whetstone (81927-82); 2,4-D Amine (81927-39)", None, "note dates 6/13-6/15"),
    (10, "device A", "snapshot", "2026-07-16", "Highway 7 property", "Whetstone (81927-82); 2,4-D Amine (81927-39)", None, ""),
    (11, "device A", "snapshot", "2026-07-09", "Confluence trailhead to deadhead trailhead", "Whetstone (81927-82); 2,4-D Amine (81927-39)", None, ""),
    (12, "device A", "snapshot", "2026-07-09", "Midtown", "Whetstone (81927-82); 2,4-D Amine (81927-39)", None, ""),
    (13, "device A", "snapshot", "2026-06-16", "", "Garlon 3A (62719-37)", None, "note dates 6/15 and 6/16"),
    (14, "device A", "snapshot", "2026-06-10", "136th to 55th and Lowell", "Buccaneer Extra (55467-15)", None, "note dates 6/8 and 6/10"),
    (15, "device A", "snapshot", "2026-06-11", "Field off 120th and Park; bindweed from 136th to 104th", "Broadrange 55 (2217-813-2935)", None, ""),
    (16, "device A", "snapshot", "2026-06-18", "", "Garlon 3A (62719-37)", None, "note dates 6/17 and 6/18"),
    (17, "device A", "session", "2026-03-23", "104th trail head to 120th trail head", "2,4-D (81927-38)", 0.5, ""),
    (18, "device A", "session", "2026-03-23", "Shop to McKay", "2,4-D (94730-40)", 1.5, ""),
    (19, "device A", "session", "2026-03-24", "104th trail down to Pelican Ponds", "2,4-D (81927-38)", 2.0, ""),
    (20, "device A", "session", "2026-03-24", "9500 Riverdale Road to 104th trail head", "2,4-D (81927-38)", 0.5, ""),
    (21, "device A", "snapshot", "2026-03-30", "136th trail head to 120th trail", "2,4-D (81927-38); Whetstone (81927-82)", None, ""),
    (22, "device A", "snapshot", "2026-05-11", "Fence rail at Riverdale Regional Park", "2,4-D (81927-38); Imitator Plus (19713-526)", None, ""),
    (23, "device A", "snapshot", "2026-05-12", "124th trail system to Pelican trail closure", "2,4-D (81927-38); Imitator Plus (19713-526)", None, ""),
    (24, "device A", "snapshot", "2026-05-01", "Bluffs property", "2,4-D (81927-38); Milestone (62719-519)", 12.0, ""),
    (25, "device A", "snapshot", "2026-10-12", "Hazelton property, Mirada property, Highway 7 property", "Broadrange 55 (2217-813-2935)", None, ""),
    (26, "device A", "snapshot", "2026-09-09", "120th to 104th through the 104th top line of ditch", "Whetstone (81927-82); 2,4-D Amine (81927-39)", None, ""),
    (27, "device A", "snapshot", "2026-09-14", "Signs and sign posts from 136th to 104th trailhead", "Buccaneer 5 Extra (55467-15)", None, ""),
    (28, "device A", "snapshot", "2026-09-17", "Rotella", "SpeedZone EW (2217-1055)", None, ""),
    (29, "device A", "snapshot", "2026-09-18", "City View", "SpeedZone EW (2217-1055)", None, ""),
    (30, "device A", "snapshot", "2026-09-22", "Twin Lakes, 224 and York, Denver line", "Buccaneer 5 Extra (55467-15)", None, ""),
    (31, "device A", "snapshot", "2026-09-23", "Trail side from 104th to Little Dry Creek Trail", "Buccaneer 5 Extra (55467-15)", None, ""),
    (32, "device A", "snapshot", "2026-10-06", "Lost 40 trees", "Whetstone (81927-82); Broadrange 55 (2217-813-2935)", None, ""),
    (33, "device A", "snapshot", "2026-10-07", "Field by fishing lake", "Whetstone (81927-82); Broadrange 55 (2217-813-2935)", None, ""),
    (34, "device A", "snapshot", "2026-09-08", "136 trailhead to 120th and fairgrounds", "Whetstone (81927-82); 2,4-D Amine (81927-39)", None, ""),
    (35, "device A", "snapshot", "2026-10-08", "Rotella and Coronado Park", "2,4-D (81927-38)", None, ""),
    (36, "device B", "session", "2026-04-16", "Clear Creek Trail and roadside of Lowell ponds", "Vista (62719-586); AD 90", 18.0, ""),
    (37, "device B", "session", "2026-04-20", "Clear Creek Trail from confluence to Sheridan, and Lowell", "Broadrange 55 (2217-813-2935)", 7.0, ""),
    (38, "device B", "session", "2026-04-22", "Adams County fairground disc golf course east of ditch", "Broadrange 55 (2217-813-2935)", 6.0, "kept duplicate pair"),
    (39, "device B", "session", "2026-04-28", "South Platte trail 204th to 136th, and 124th", "Broadrange 55 (2217-813-2935)", 7.0, ""),
    (40, "device B", "session", "2026-04-06", "Riverdale fairgrounds roads and trails", "2,4-D (81927-38); Whetstone (81927-82)", 2.5, ""),
    (41, "device B", "session", "2026-04-06", "Valente Open Space", "2,4-D (81927-38); Whetstone (81927-82)", 1.0, ""),
    (42, "device B", "session", "2026-04-08", "South Platte trail from 120th to 104th", "Vista (62719-586)", 20.0, ""),
    (43, "device B", "session", "2026-04-09", "Niver Creek Trail from Steele Street to Washington", "Vista (62719-586)", 3.0, ""),
    (44, "device B", "session", "2026-04-09", "South Platte River Trail from 96th Ave south to confluence", "Vista (62719-586)", 25.0, ""),
    (45, "device B", "session", "2026-06-16", "Pelican Ponds Open Space", "2,4-D (81927-38); Whetstone (81927-82)", None, ""),
    (46, "device B", "session", "2026-06-23", "South Platte trail McKay to Highway 224", "2,4-D (81927-38); Whetstone (81927-82); Chlorsulfuron 75 (81927-43)", 3.0, ""),
    (47, "device B", "session", "2026-03-23", "South Platte River Trail from 136th to 120th", "2,4-D (81927-38); Whetstone (81927-82)", 2.0, ""),
    (48, "device B", "session", "2026-03-23", "", "2,4-D (81927-38); Whetstone (81927-82)", 0.5, ""),
    (49, "device B", "session", "2026-03-24", "Willow Bay trail head to mile post 14 along South Platte River", "2,4-D (81927-38)", 3.0, ""),
    (50, "device B", "session", "2026-03-30", "Sidewalk along Lowell Boulevard between I-76 and 67th Ave", "2,4-D (81927-38); Whetstone (81927-82)", 2.5, ""),
    (51, "device B", "session", "2026-03-30", "Denver line, South Platte River Trail confluence to Race Street", "2,4-D (81927-38); Whetstone (81927-82)", 2.0, ""),
    (52, "device B", "session", "2026-05-26", "Valente Open Space reseeded areas", "Broadrange 55 (2217-813-2935)", 15.0, ""),
]

session_inventory = []
for n, dev, kind, date, site, chem, acres, flag in sessions:
    session_inventory.append({
        "session_index": n, "device": dev, "report_kind": kind, "date": date,
        "site": site, "products_as_written": chem,
        "acres_stated_sprayed": "" if acres is None else acres,
        "staged": "no" if flag == "duplicate" else "yes",
        "note": {
            "duplicate": "Same April 22 fairground disc golf job as the other device session four minutes later. Not staged again. This copy says a full 7 acre tank mix; the kept session says 6 acres sprayed.",
            "two areas": "Note says boom spraying for 9 acres, then spot spraying of about a whole acre at another property. Acres left empty because the two figures are not one treated area.",
            "note dates 6/13-6/15": "Snapshot date is 2026-07-15. The note writes 6/13-6/15. Date kept as the snapshot date.",
            "note dates 6/15 and 6/16": "Snapshot date is 2026-06-16. The note writes 6/15 and 6/16.",
            "note dates 6/8 and 6/10": "Snapshot date is 2026-06-10. The note writes 6/8 and 6/10.",
            "note dates 6/17 and 6/18": "Snapshot date is 2026-06-18. The note writes 6/17 and 6/18.",
            "kept duplicate pair": "Kept as the April 22 fairground disc golf application. The other device snapshot four minutes earlier describes the same place and product and is not staged.",
        }.get(flag, ""),
    })
    if flag == "duplicate":
        continue
    lat = lon = None
    if n == 47:
        lat, lon = 39.9134175, -104.8865631
    props = {
        "record_type": "sprayer session report",
        "report_kind": kind,
        "date": date,
        "site": site,
        "confidence": "medium",
        "loc_quality": "device coordinate" if lat is not None else "site description only; not geocoded",
        "acres_basis": "acres stated as sprayed or used in the session note" if acres is not None else "no single sprayed-acre figure stated",
    }
    if flag and flag != "kept duplicate pair":
        props["flag"] = session_inventory[-1]["note"]
    if flag == "kept duplicate pair":
        props["duplicate_note"] = session_inventory[-1]["note"]
    adams_rows.append(sr("CO", ADAMS, f"adamsco_session_{n:02d}", 2026, "Adams", "Adams County Parks, Open Space and Cultural Arts", f"County parks sprayer {kind} report, {date}", chem, acres, lat, lon, props))

write_csv("adams-co-staged-rows.csv", adams_rows, SR)
write_csv("adams-co-session-inventory.csv", session_inventory, ["session_index","device","report_kind","date","site","products_as_written","acres_stated_sprayed","staged","note"])

# Hancock logs
HAN = "ia_hancock_county_contractor_spray_logs_2026"
brush = [
    ("26-May", "2026-05-26", "Ellington", 250, 5, 30),
    ("26-May", "2026-05-26", "Madison", 150, 5, 20),
    ("28-May", "2026-05-28", "Concord", 160, 4, 16),
    ("28-May", "2026-05-28", "Garfield", 150, 5, 25),
]
ditch = [
    ("9-Jun", "2026-06-09", "Bingham", 400),
    ("9-Jun", "2026-06-09", "Orthel", 280),
    ("18-Jun", "2026-06-18", "Boone", 250),
    ("18-Jun", "2026-06-18", "Magor", 300),
    ("15-Jun", "2026-06-15", "Crystal", 250),
    ("15-Jun", "2026-06-15", "Britt", 250),
    ("15-Jun", "2026-06-15", "Erin", 250),
    ("15-Jun", "2026-06-15", "Amsterdam", 250),
    ("9-Jun", "2026-06-09", "Ellington", 350),
    ("9-Jun", "2026-06-09", "Concord", 300),
    ("1-Jun", "2026-06-01", "Ell", 300),
    ("1-Jun", "2026-06-01", "Avery", 350),
    ("8-Jun", "2026-06-08", "Madison", 300),
    ("8-Jun", "2026-06-08", "Garfield", 300),
    ("9-Jun", "2026-06-09", "Liberty", 350),
    ("1-Jun", "2026-06-01", "Twin Lakes", 350),
    ("20-May", "2026-05-20", "Bridges", 75),
    ("10-Jul", "2026-07-10", "Respray", 150),
]
han_rows = []
for i, (dw, date, twp, gal, machines, hrs) in enumerate(brush, 1):
    han_rows.append(sr("IA", HAN, f"hancockia_brush_{i:02d}", 2026, "Hancock", "Legge Farms (contractor for Hancock County)", f"Road brush control spray log, {twp} Township, {date}", "Method; Vastlan; Premier 90; MSM60", None, None, None, {
        "record_type": "contractor spray log row",
        "program": "Road brush control",
        "date_as_written": dw,
        "township": twp,
        "gal_as_recorded": gal,
        "gal_basis": "log Gal column; treated as spray volume, not product quantity",
        "machines": machines,
        "total_hrs": hrs,
        "products": [
            {"product": "Method", "tank_mix": "1%", "tank_rate": "36"},
            {"product": "Vastlan", "tank_mix": "6%", "tank_rate": "192"},
            {"product": "Premier 90", "tank_mix": "2%", "tank_rate": "48"},
            {"product": "MSM60", "tank_mix": "12%", "tank_rate": "3"},
        ],
        "confidence": "medium",
        "loc_quality": "township name; not geocoded",
        "counts_toward_totals": "record count; gallons not used as product totals",
    }))
for i, (dw, date, twp, gal) in enumerate(ditch, 1):
    program = "Secondary roads ditch spraying"
    activity = f"Secondary roads ditch spray log, {twp} Township, {date}"
    if twp == "Respray":
        activity = f"Secondary roads ditch spray log, respray, {date}"
    han_rows.append(sr("IA", HAN, f"hancockia_ditch_{i:02d}", 2026, "Hancock", "Legge Farms (contractor for Hancock County)", activity, "TerraVue; Freeflexx; Premier 90", None, None, None, {
        "record_type": "contractor spray log row",
        "program": program,
        "date_as_written": dw,
        "township": twp,
        "gal_as_recorded": gal,
        "gal_basis": "log Gal column; treated as spray volume, not product quantity",
        "products": [
            {"product": "TerraVue", "tank_mix": "2.4%", "tote_rate": "7.8"},
            {"product": "Freeflexx", "tank_mix": "3.0%", "tote_rate": "13"},
            {"product": "Premier 90", "tank_mix": "1qt/50Gal"},
        ],
        "confidence": "medium",
        "loc_quality": "township name; not geocoded" if twp != "Respray" else "no township; not geocoded",
        "counts_toward_totals": "record count; gallons not used as product totals",
        **({"flag": "Bridges row writes 75 Gallons beside the township, outside the Gal column alignment of the other rows. Kept as 75 gallons as written."} if twp == "Bridges" else {}),
    }))
write_csv("hancock-ia-spray-log-staged-rows.csv", han_rows, SR)

# Rutland
RUT = "vt_rutland_city_knotweed_application_2026"
rut_rows = [sr("VT", RUT, "rutlandvt_knotweed_20260916", 2026, "Rutland", "Sedge & Soil LLC (contractor for City of Rutland)", "Knotweed treatment, Godnick Adult Center, 2026-09-16", "ROUNDUP WEED & GRASS KILLER SUPER CONCENTRATE (EPA 71995-25); written as Roundup Grass + Weed Killer Super Concentrate", None, None, None, {
    "record_type": "pesticide application information sheet",
    "date": "2026-09-16",
    "time": "9:45 AM - 12:30 PM",
    "site": "Godnick Adult Center, eastern fenceline area east of building",
    "amount_of_pesticide_applied": "2.5 + 1.8 = 4.3 oz",
    "amount_of_total_dilution": "1.75 gal (with water)",
    "target": "Japanese knotweed (Fallopia japonica)",
    "product_as_read": "Roundup Grass + Weed Killer Super Concentrate",
    "registered_name": "ROUNDUP WEED & GRASS KILLER SUPER CONCENTRATE",
    "registered_name_source": "EPA pesticide product label system, registration 71995-25, status Active",
    "epa_as_read": "71995-25",
    "confidence": "medium",
    "confidence_note": "handwritten form",
    "loc_quality": "named public site; not geocoded",
})]
write_csv("rutland-vt-staged-rows.csv", rut_rows, SR)

# Calumet approximate summaries, not dated applications
CAL = "wi_calumet_county_highway_approximate_use_2026"
cal_rows = [
    sr("WI", CAL, "calumetwi_cornerstone_annual", None, "Calumet", "Calumet County Highway Department", "Approximate annual Cornerstone mixed-product use, applied throughout the year as needed; not a dated application", "Cornerstone", None, None, None, {
        "record_type": "source-stated approximate annual quantity",
        "quantity_as_written": "roughly 300 gallons of the mixed product annually",
        "approximate": True,
        "timing": "throughout the year as needed",
        "confidence": "medium",
        "counts_toward_totals": "no",
        "loc_quality": "county; not geocoded",
    }),
    sr("WI", CAL, "calumetwi_parsnip_2024", 2024, "Calumet", "Calumet County Highway Department", "Approximate wild parsnip treatment quantity, May 2024; not a dated application", "2,4-D product", None, None, None, {
        "record_type": "source-stated approximate annual quantity",
        "quantity_as_written": "about 2000 gallons of the final mix",
        "approximate": True,
        "timing": "May",
        "confidence": "medium",
        "counts_toward_totals": "no",
        "loc_quality": "county; not geocoded",
    }),
    sr("WI", CAL, "calumetwi_parsnip_2025", 2025, "Calumet", "Calumet County Highway Department", "Approximate wild parsnip treatment quantity, May 2025; not a dated application", "2,4-D product", None, None, None, {
        "record_type": "source-stated approximate annual quantity",
        "quantity_as_written": "about 2000 gallons of the final mix",
        "approximate": True,
        "timing": "May",
        "confidence": "medium",
        "counts_toward_totals": "no",
        "loc_quality": "county; not geocoded",
    }),
    sr("WI", CAL, "calumetwi_growth_inhibitor_2026", 2026, "Calumet", "Calumet County Highway Department", "Approximate May 2026 growth inhibitor mix; not a dated application", "Escort XP; HighNoon; Plateau; MSO", None, None, None, {
        "record_type": "source-stated approximate annual quantity",
        "quantity_as_written": "roughly 1000 gallons water, with 24 oz Escort XP, 3 gallons HighNoon, 3 qts Plateau, and 2.5 gallons MSO",
        "approximate": True,
        "timing": "May",
        "confidence": "medium",
        "counts_toward_totals": "no",
        "loc_quality": "county; not geocoded",
    }),
]
write_csv("calumet-wi-approximate-staged-rows.csv", cal_rows, SR)

print("adams staged", len(adams_rows), "mapped", sum(1 for r in adams_rows if r["lat"] != ""))
print("hancock staged", len(han_rows))
print("rutland", len(rut_rows), "calumet", len(cal_rows))
for name in ["adams-co-staged-rows.csv","hancock-ia-spray-log-staged-rows.csv","rutland-vt-staged-rows.csv","calumet-wi-approximate-staged-rows.csv"]:
    h = hashlib.sha256((OUT/name).read_bytes()).hexdigest()
    print(name, h)
