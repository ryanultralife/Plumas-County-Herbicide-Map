#!/usr/bin/env python3
"""Build the transcribed Brown County, MN spray record tables.

Values were read by hand from the page images. Illegible or overwritten values
are blank and nothing is estimated. Applicator names, license numbers and
signatures are not transcribed.
"""
import csv
import json
import os
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_KEY = "mn_brown_county_spray_records_2025_2026"
DITCH_FILE = "Brown Co Application Records_2025.pdf"
PARK_FILE = "Mound Creek Park_App Record.pdf"
NOTE_FILE = "6.9.26 Mound Creek Spray Records.pdf"
FILES = {
    DITCH_FILE: (15, "3cb61e19a1f31025ad023e6e895a3e593bec3fa9054c41bdc31782412fa3fe07"),
    PARK_FILE: (1, "a2f6b2ab6ad6fe9d19d4aeb51e4b819b020569a0dbf733ad7e2489e9c103d8c3"),
    NOTE_FILE: (1, "367ad9ec663f0624b5705ccd244e9e833cf6f9fe7b03c43fc74bf55528aa194b"),
}
LM = "L & M Road Services Inc."
STAGE_COLS = ["state_abbr", "source_key", "record_id", "year", "county", "operator", "activity",
              "chemical", "helicopter", "acres", "lat", "lon", "raw_props"]

# page|date|start|end|amount as written for each product|amount unit|ditches|flags
DITCH = """
1|2025-06-16|09:45|14:30|432|oz|CD 60=7.5;CD 5=6|
2|2025-06-16|10:30|14:15|4.25|gal|JD 30 R&B=13.5|amount is more than 32 oz/acre on 13.5 acres
3|2025-06-17|06:15|19:15|||CD 60=6;CD 5=12;JD 29 R+B=18.5|
4|2025-06-17|06:30||7.5||JD 30 R&B=26.25;CD 13=3.75|amount has no unit; end time struck out
5|2025-06-18|06:15|17:45|6.25||CD 45=1;JD 13=17.5;CD 18=0.75;CD 4=|amount has no unit; CD 4 acres overwritten; 12 acres written beside each product
6|2025-06-18|06:00|18:45|||JD 29 R+B=14;JD 18 B+R=3;JD 17 B+R=8;CD 57=3;CD 12=2.5|
7|2025-06-19|06:00|17:00|||CD 10=12.5;CD 1=6;CD 75=4.5;CD 71=6.5;CD 3=3|
8|2025-06-20|06:15|10:15|||CD 5=2;CD 69=3.5;JD 17 B+R=1.5|
9|2025-06-23|09:00|19:00|||JD 36 R+B=4.5;JD 35 R+B=3.5;CD 55=0.5;JD 24 R+B=2.5;CD 28=11.5|
10|2025-06-24|06:45|11:30|||CD 13=0.75;CD 68=5.25|
11|2025-06-24|06:15|13:00|||CD 11=20.5|
12|2025-06-25|11:00|13:00|||CD 68=5|
13|2025-06-25|10:15|13:00|||CD 67=11.5|
14|2025-06-26|17:00|20:00|||CD 67=1.5;CD 71=3.5;CD 58=7.5|
15|2025-06-27|06:00|14:00|||CD 58=7.5;JD 10 B+BE=24.5|
"""

# page: time,wind speed,wind direction,temperature per reading
WEATHER = {
    1: "10,11,S,78;12,13,SE,80;2,13,SE,82",
    2: "10:30,11,,76;12:30,12,SSE,80",
    3: "7,5,NW,64;9,5,N,69;11,4,NE,72;1,2,NE,76;3,3,NE,79;5,2,N,80;7,2,N,81",
    4: "6:30,4,NNW,62;9:30,4,N,68;11:30,4,NNE,73;1:30,4,ENE,76;3:30,4,NE,77;5:30,3,NNW,78;7:30,3,NW,76",
    5: "6,2,N,60;8,2,N,62;10,4,NW,67;12,4,NNW,70;2,5,NW,77;4,12,NW,72",
    6: "6,1,NW,61;8,2,NW,67;10,3,NW,73;12,5,NW,77;2,8,NW,76;4,12,NW,73;6,8,NW,72",
    7: "6,6,W,62;8,8,SW,73;10,9,SW,76;12,10,SW,82;2,10,SW,86;4,13,SW,89",
    8: "6,9,SE,67;8,11,SE,71;10,14,SE,75",
    9: "9,9,NW,63;11,11,NW,69;1,13,NW,73;3,12,NW,75;5,10,NW,77;7,10,NW,78",
    10: "7,7,NE,61;9,9,NE,65;11,8,ENE,65",
    11: "6,6,NE,64;8,8,NE,68;10,7,NE,70;12,6,E,72",
    12: "11,10,SE,72",
    13: "10,9,SE,71;12,10,SE,73",
    14: "5,6,NE,67;7,5,,67",
    15: "6,6,NW,60;8,7,NW,61;10,5,W,63;12,3,W,66;2,3,W,68",
}


def write_csv(name, rows, cols=None):
    cols = cols or list(rows[0])
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def fmt(d):
    return format(d.normalize(), "f")


def main():
    records, products, ditches, weather = [], [], [], []

    def add(rid, src, page, date, site, contractor, start, end, acres, acres_ok, targets, flags, prods):
        records.append({"record_id": rid, "source_file": src, "page": page, "application_date": date,
                        "site": site, "contractor": contractor, "start_time": start, "end_time": end,
                        "acres": acres, "acres_in_totals": "yes" if acres_ok else "no", "targets": targets,
                        "flags": flags, "extraction": "transcribed"})
        for name, epa, rate, amt, unit, ok in prods:
            products.append({"record_id": rid, "product": name, "epa_reg_no": epa, "rate_as_written": rate,
                             "amount_as_written": amt, "amount_unit": unit,
                             "amount_in_totals": "yes" if ok else "no"})

    def wx(rid, text):
        for item in text.split(";"):
            t, s, d, temp = item.split(",")
            weather.append({"record_id": rid, "time_as_written": t, "wind_speed": s, "wind_direction": d,
                            "temperature": temp})

    for line in DITCH.strip().splitlines():
        page, date, start, end, amt, unit, dl, flags = line.split("|")
        page = int(page)
        rid = f"brownmn_2025_p{page:02d}"
        total, complete = Decimal(0), True
        for item in dl.split(";"):
            name, ac = item.split("=")
            ditches.append({"record_id": rid, "ditch": name, "acres": ac})
            if ac:
                total += Decimal(ac)
            else:
                complete = False
        ok = bool(amt and unit and page != 2)
        prods = [("Vastlan", "62719-687", "32 oz./acre", amt, unit, ok),
                 ("Freelex", "62719-634", "32 oz./acre", amt, unit, ok)]
        add(rid, DITCH_FILE, page, date, "Brown County drainage ditches", LM, start, end,
            fmt(total) if complete else "", complete, "", flags, prods)
        wx(rid, WEATHER[page])

    rid = "brownmn_mound_creek_2025-09-15"
    add(rid, PARK_FILE, 1, "2025-09-15", "Mound Creek County Park", LM, "12:00", "16:00", "8", True,
        "Canada thistle; leafy spurge; brush", "",
        [("Tahoe 3a", "228-00520", "1 gal./100", "2", "gal", True),
         ("Freelex", "62719-634", "1 gal./100", "2", "gal", True),
         ("Surfactant", "", "1 gal./100", "1", "gal", True)])
    wx(rid, "12,13,SW,81;2,14,SW,83;4,14,SW,83")

    for day, date, start, end, acres, temp, wd, ws in [
            (1, "2026-06-08", "11:19", "13:41", "30.81", "77", "ESE", "9"),
            (2, "2026-06-09", "06:22", "09:38", "52.79", "68", "E", "7")]:
        rid = f"brownmn_mound_creek_{date}"
        add(rid, NOTE_FILE, 1, date, "Mound Creek Park", "", start, end, acres, True, "",
            f"day {day}; contractor not named",
            [("Grazon NXT", "", "32 oz/A", "", "", False), ("Fulltec Adjuvant", "", "2 oz/A", "", "", False)])
        wx(rid, f",{ws},{wd},{temp}")

    staged = []
    for r in records:
        prods = [p for p in products if p["record_id"] == r["record_id"]]
        chem = []
        for p in prods:
            t = p["product"]
            if p["amount_as_written"]:
                t += " " + p["amount_as_written"] + (" " + p["amount_unit"] if p["amount_unit"] else "")
                if p["amount_in_totals"] == "no":
                    t += " [as written; not used in totals]"
            chem.append(t)
        dl = [{"ditch": d["ditch"], "acres": d["acres"]} for d in ditches if d["record_id"] == r["record_id"]]
        props = {
            "application_date": r["application_date"], "start_time": r["start_time"], "end_time": r["end_time"],
            "site": r["site"], "contractor": r["contractor"], "source_file": r["source_file"], "page": r["page"],
            "products": [{k: v for k, v in p.items() if k != "record_id"} for p in prods],
            "extraction": "transcribed from the scanned handwritten record", "confidence": "medium",
            "loc_quality": "ditch numbers or park name only; not geocoded",
        }
        if dl:
            props["ditches"] = dl
            props["method"] = "spot sprayed with hand wand or boomless nozzles"
        if r["targets"]:
            props["targets"] = r["targets"]
        if r["flags"]:
            props["flags"] = r["flags"]
        kind = "drainage ditch weed control" if dl else "county park weed control"
        staged.append({
            "state_abbr": "MN", "source_key": SOURCE_KEY, "record_id": r["record_id"],
            "year": r["application_date"][:4], "county": "Brown", "operator": "Brown County (MN)",
            "activity": f"Herbicide application, {kind} (transcribed spray record; not geolocated)",
            "chemical": "; ".join(chem), "helicopter": "false",
            "acres": r["acres"] if r["acres_in_totals"] == "yes" else "", "lat": "", "lon": "",
            "raw_props": json.dumps(props, sort_keys=True),
        })

    write_csv("brown-mn-spray-records.csv", records)
    write_csv("brown-mn-spray-products.csv", products)
    write_csv("brown-mn-ditches.csv", ditches)
    write_csv("brown-mn-weather.csv", weather)
    write_csv("brown-mn-staged-rows.csv", staged, STAGE_COLS)
    summary = {
        "tracker_id": "mn-brown-county-weed-program-herbicide",
        "files": {k: {"pages": v[0], "sha256": v[1]} for k, v in FILES.items()},
        "records": len(records), "ditch_forms": 15, "park_records": 3,
        "ditch_entries": len(ditches), "product_lines": len(products), "weather_readings": len(weather),
        "acres_in_totals": fmt(sum(Decimal(r["acres"]) for r in staged if r["acres"])),
        "staging_source_id": 179, "staging_source_key": SOURCE_KEY, "loaded_to_staging": True, "staged_rows": len(staged), "mapped_rows": 0,
    }
    with open(os.path.join(HERE, "normalize_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
