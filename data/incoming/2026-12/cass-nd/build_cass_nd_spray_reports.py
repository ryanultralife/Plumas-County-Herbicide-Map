#!/usr/bin/env python3
"""Build the transcribed Cass County ND Weed Control spray report tables.

The values below were read by hand from the page images of the three scanned
spray report PDFs. Illegible or overwritten values are blank. Nothing is
estimated. Run from anywhere; reads cass-nd-gps-grid-cells.csv beside it.
"""
import collections
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {
    "24": ("Cass Spray Reports 2024.pdf", 37, "e398cdc35fc07ab939d4e284d73ad1001f60e150319f304ea6a7ed2777207c3c"),
    "25": ("Cass Spray Reports 2025.pdf", 35, "92e310d797188c4661f9cdd5d124621cb91be0a5f0c37a7e19b2a5769bdd184c"),
    "26": ("Cas Spray Reports 2026.pdf", 20, "49a750a6b168641c52de2f99b0ec30dbe2ef3f191613b185520515111e2839b2"),
}

# page|date|site_type|targets|start|end|miles|gallons_applied|acres|sprayer|waypoints|chemicals
# chemical = product@epa_reg@rate_per_acre@gpa@quantity_mixed
REPORTS = """
c24-01|2024-05-21|county_facility|lawn weeds; bareground|12:00|14:00||||hand_sprayer||Freelexx 2,4-D@62719-634@1 qt@@;Plateau@241-365@12@30@2 2 2;MSO@@1 qt@@;Kleenup Pro@34704-890@1 qt@@
c24-03|2024-06-03|lake|water weeds|10:30|11:30||||boat||Sonar Q@67690-3@40 lb/A@@40 lb
c24-05|2024-06-14|test_strips||11:01|12:45||||kubota; hand_sprayer||
c24-09|2024-06-19|guardrails||09:15|15:30||||kubota; hand_sprayer|Hwy 17; Hwy 22|Plateau@241-365@12@@;MSO@@3.2@@;Makaze@34704-890@5 gal@@20 gal
c24-10|2024-06-14|guardrails|bareground|14:20|15:00||||kubota; hand_sprayer|Page|Plateau@241-365@12 oz@@;MSO@@3.2 oz@@;Roundup QuickPro@@2.5 gal/A@60@20
c24-11|2024-06-20|guardrails|bareground|09:05|12:20||||kubota; hand_sprayer|Co 14; Hwy 81; Hwy 14|Plateau@241-365@12@@;MSO@@3.2@@;Roundup QuickPro@@2.5 gal/A@@;Makaze@34704-890@2.5 gal/A@65@20 5
c24-12|2024-06-25|guardrails|bareground|09:00|||||kubota; hand_sprayer|Hwy 14; 52; Hwy 17|Plateau@241-365@12@@;MSO@@3.2@@;Makaze@34704-890@2.5 gal/A@60@20
c24-13||guardrails|bareground|10:45|||||kubota; hand_sprayer|Hwy 16; Hwy 36; Hwy 6; Hwy 5; Hwy 14 West; Hwy 12; Hwy 32|Plateau@241-365@12@@;MSO@@3.2@@;Makaze@34704-890@5 gal/acre@60@20
c24-14|2024-07-09|guardrails|bareground|08:50|09:40|11470|||kubota; hand_sprayer|Hwy 10; Hwy 11|Plateau@241-365@12@@;MSO@@3.2@@;Makaze@34704-890@5 gal/acre@60@20
c24-16|2024-07-09|radio_towers|bareground|10:30|||||kubota; hand_sprayer|Alice; Buffalo; Gardner|Plateau@241-365@12@@;MSO@@3.2@@;Makaze@34704-890@5 gal/acre@60@20
c24-20|2024-07-11|town_or_area|Canada thistle; leafy spurge|10:30|12:00||||kubota||Tordon 22K@62719-6@22 oz@@50 gal;Freelexx 2,4-D@62719-634@16 oz@@;Liberate@@3.2@@;Choice@@3.2@@
c24-22|2024-07-17|roadside|Canada thistle|09:00|09:25||||kubota; hand_sprayer|76th Ave|Tordon 22K@62719-6@22@10@20;Liberate@@3.2@@;Choice@@3.2@@;HighNoon@62719-755@16@@
c24-24|2024-07-17|roadside|spotted hemlock|12:00|12:20||||hand_sprayer|Hwy 34; Hwy 18|Liberate@@3.2@@;Choice@@3.2@@;HighNoon@62719-755@20 oz@@2
c24-26|2024-08-06|lagoon|Canada thistle; leafy spurge|09:00|||||honda; kubota||Tordon 22K@62719-6@22@10@50 40 40 50 40 40 20;Freelexx 2,4-D@62719-634@16@@;Liberate@@3.2@@;Choice@@3.2@@
c24-28|2024-08-12|lake||12:00|12:30||||kubota||Tordon 22K@62719-6@22@@15;Freelexx 2,4-D@62719-634@16@@;Liberate@@3.2@@;Choice@@3.2@@
c24-30|2024-08-19|town_or_area|Canada thistle|13:20|14:30||||hand_sprayer||Liberate@@3.2@@10;Choice@@3.2@@;Milestone@62719-519@5@@
c24-32|2024-10-02|flood_lot|Canada thistle|10:15|10:45||||kubota||Liberate@@3.2@@;Choice@@3.2@@;HighNoon@62719-755@20 oz@@50
c24-34|2024-08-13|flood_lot|Canada thistle|09:00|10:30||||kubota||Liberate@@3.2@@;Choice@@3.2@@;HighNoon@62719-755@20 oz@@40 gal 20 gal
c24-36|2024-10-14|lake|absinth wormwood; Canada thistle; leafy spurge|11:30|13:00||100||kubota||Tordon 22K@62719-6@22@@50 50;Freelexx 2,4-D@62719-634@16@@;Liberate@@3.2@@;Choice@@3.2@@
c25-01|2025-06-05|lake|aquatic weeds|10:00|11:00||||boat||Sonar Q@67690-3@40 lb/A@@40 lb
c25-03|2025-06-19|town_or_area|Canada thistle|11:00|12:00||||kubota||Liberate@@3.2 oz@@;Choice@@3.2 oz@@;HighNoon@62719-755@20 oz@@40 gal
c25-05|2025-07-17|lagoon|Canada thistle; leafy spurge|12:30|14:00||||kubota||Tordon 22K@62719-6@22@10@50 20;Freelexx 2,4-D@62719-634@16@@;Liberate@@3.2@@;Choice@@3.2@@
c25-07|2025-07-25|lagoon|rocks|11:15|12:30||||kubota||Liberate@@3.2@@50 gal;Choice@@3.2@@;Aquaneat@228-365@2 qt@10@
c25-09|2025-08-12|guardrails|bareground|09:30|14:30||||kubota; hand_sprayer|Hwy 2; 21st St; 32nd; 11; 15|Choice@@3.2 oz@@;Plateau@241-365@12 oz@@;MSO@@3.2 oz@@;Makaze@34704-890@@60 gal@50
c25-10|2025-08-13|guardrails|bareground|09:00|15:17||||kubota; hand_sprayer|22; 17; 81; 14; 18|Choice@@3.2@@;Plateau@241-365@12@@;MSO@@3.2@@;Makaze@34704-890@2.5 gal@60 gal@40 gal
c25-11|2025-08-14|guardrails|bareground|09:00|||||kubota; hand_sprayer|14; 16; 6|Choice@@3.2@@;Plateau@241-365@12 oz@@;MSO@@3.2@@;Makaze@34704-890@2.5 gal@60 gal@
c25-25|2025-08-20|town_or_area|Canada thistle; bareground|09:00|09:30||||kubota; hand_sprayer||Liberate@@3.2 oz@50 gal@10 gal;Choice@@3.2 oz@@;Milestone@62719-519@5 oz@@
c25-27|2025-09-17|flood_lot|Canada thistle|10:00|12:00||||kubota||Liberate@@3.2@@;Choice@@3.2@@;HighNoon@62719-755@20 oz@@40 gal 20 gal
c25-29|2025-09-26|radio_towers|bareground|10:00|11:00||||kubota; hand_sprayer|Buffalo; Alice|Choice@@3.2 oz@@;Plateau@241-365@12 oz@@;MSO@@3.2 oz@@;Makaze@34704-890@2.5 gal@@20 gal
c25-32|2025-10-07|radio_towers|bareground|10:30|11:30||||kubota; hand_sprayer||Choice@@3.2 oz@@;Plateau@241-365@12 oz@@;MSO@@3.2 oz@@;Makaze@34704-890@2.5 gal@60 gal@10 gal
c25-34|2025-10-15|lake|absinth wormwood; Canada thistle; leafy spurge|14:00|16:00||||kubota||Tordon 22K@62719-6@22 oz@@50 50;Freelexx 2,4-D@62719-634@16@@;Liberate@@3.2@@;Choice@@3.2@@
c26-01|2026-07-08|guardrails|bareground|12:30|14:30||||hand_sprayer|Cty 17; Cty 81; Cty 14; Cty 18; Cty 22|Plateau@241-365@12 oz@@;MSO@@3.2 oz@@;Makaze@34704-890@2.5 gal/acre@@5 5
c26-02|2026-07-23|guardrails|bareground|10:00|14:30||||hand_sprayer|26; Hwy 2; 21st St; 32nd; Cty 11; Cty 15|Plateau@241-365@12@@;MSO@@3.2 oz@@;Makaze@34704-890@2.5 gal/acre@65@5 5
c26-03|2026-07-28|guardrails|bareground|10:00|13:30||||hand_sprayer|6; Cty 5; Cty 12; Cty 1+2|Overdrive@7969-150@12 oz@@;MSO@@3.2 oz@@;Makaze@34704-890@2.5 gal@65@5 5
c26-05|2026-08-20|town_or_area|Canada thistle|11:30|12:30||||kubota||Liberate@@3.2 oz@@;Choice@@3.2 oz@@;HighNoon@62719-755@20 oz@10@40 gal
c26-07|2026-08-27|gravel_lot|bareground|10:00|10:30||||kubota; hand_sprayer||Liberate@@3.2 oz@50@10 gal;Choice@@3.2 oz@@;Milestone@62719-519@5 oz@@
c26-09|2026-09-01|lake|aquatic weeds||12:00||||boat; hand_sprayer||Sonar Q@67690-3@40 lb/A@@40 lb
c26-11|2026-09-11|lagoon|rocks|10:00|11:20||||kubota||Liberate@@3.2@@;Choice@@3.2@@;Aquaneat@228-365@2 qt@10@
c26-13|2026-09-21|radio_towers||10:30|14:00||||kubota; hand_sprayer|Buffalo; Alice; Gardner|Choice@@3.2 oz@@;Plateau@241-365@12 oz@@;MSO@@3.2 oz@@;Makaze@34704-890@2.5 gal@60@30 gal
c26-17|2026-10-02|flood_lot|Canada thistle|10:30|12:00||||kubota; hand_sprayer||Liberate@@3.2@@;Choice@@3.2@@;HighNoon@62719-755@20 oz@60@50 gal
c26-19|2026-10-19|lake|absinth wormwood; Canada thistle; leafy spurge|12:15|14:00||||kubota||Tordon 22K@62719-6@22 oz@10@50 50;Freelexx 2,4-D@62719-634@16 oz@@;Liberate@@3.2 oz@@;Choice@@3.2 oz@@
"""

# time/temperature_f/wind_mph/wind_direction_deg
WEATHER = """
c24-01|12:00/63/4/40;14:00/64/4/40
c24-03|10:30/64/4/
c24-05|11:01/74/4/325
c24-09|14:01/66/8/337;14:45/67/8/;15:05/67/8/344
c24-10|14:20/79/8/
c24-11|/66/5/180;10:39/67/8/157;11:40/68/7/166
c24-12|09:00/72/5/;09:35/73/7/328;10:10/75/7/312;10:47/80/6/337
c24-13|10:45/73/4/332;11:30/75/1/301;12:45/78/4/294;/79/4/308;13:30/79/1/318;14:30/81/2/252;15:30/82/6/269
c24-14|08:50/72/6/360;09:25/73/7/6
c24-16|10:30/77/6/336;11:20/79/7/356;13:00//8/353
c24-20|10:30//12/207
c24-22|09:00/59/2/7
c24-24|12:00/68/4/26;13:15/69/5/310
c24-26|09:00/60/3/92;11:00/66/5/110
c24-28|12:00/74/1/5
c24-30|13:20/81/5/175
c24-32|10:15/57/5/264
c24-34|09:00/70//150
c24-36|11:30/45/4/144
c25-01|10:00/68/7/280
c25-03|11:00/74/6/145
c25-05|12:30//12/197
c25-07|11:15/79/9/148
c25-09|09:30/67/8/296;/70/7/291;11:10/73/8/288;12:15/77/11/288;13:30//11/315
c25-10|09:00/63/4/80;10:00/67/5/;11:15/71/6/103;13:00/76/7/135;14:03/76/6/122
c25-11|09:00/71/13/148;10:02/73/11/158;11:28/79/12/203
c25-25|09:00/69/7/163
c25-27|10:00/64/7/
c25-29|10:00/62/9/;10:45/65/10/
c25-32|10:30/43/7/34
c25-34|14:00/53/10/61
c26-01|12:30/72/5/;13:00/75/7/;13:30/75/6/;14:00/76/7/;14:30/75/6/
c26-02|10:00/72/9/197;11:00//10/170;11:30/78/14/180;12:00/78/13/185;13:00/80/14/210;14:00/81/14/160
c26-03|10:00/79/3/179;11:00/82/3/184;11:45/85/2/185;/85/2/190;13:30/86/4/188
c26-05|11:30/81/5/0
c26-07|10:00/66/8/32
c26-09|11:00/78/8/302
c26-11|10:00/71/9/170
c26-13|10:30/55/7/125;11:30/60/4/95;13:00/61/6/130
c26-17|10:30/54/6/203
c26-19|12:15/60/9/152
"""

PLACES = {
    "c24-01": "Cass County Highway Department",
    "c24-03": "Brewer Lake",
    "c24-20": "Briarwood",
    "c24-26": "West Fargo",
    "c24-28": "Brewer Lake",
    "c24-30": "Durbin",
    "c24-32": "Round Hill",
    "c24-34": "Chrisann",
    "c24-36": "Brewer Lake",
    "c25-01": "Brewer Lake",
    "c25-03": "Round Hill",
    "c25-05": "West Fargo",
    "c25-07": "West Fargo",
    "c25-25": "Durbin",
    "c25-27": "Chrisann",
    "c25-29": "Buffalo; Alice",
    "c25-32": "Gardner",
    "c25-34": "Brewer Lake",
    "c26-05": "Round Hill",
    "c26-07": "Durbin",
    "c26-09": "Brewer Lake",
    "c26-11": "West Fargo",
    "c26-17": "Chrisann",
    "c26-19": "Brewer Lake"
}

# Structured entries written outside the form table.
EXTRA = {
    "c24-01": [("mix_recipe", "Kleenup Pro", "4.2 oz", "2 gal water"),
               ("mix_recipe", "Plateau", "1.0 oz", "2 gal water"),
               ("mix_recipe", "MSO", "4.2 oz", "2 gal water"),
               ("mix_recipe", "2,4-D", "4.2 oz", "2 gal")],
    "c24-10": [("mix_recipe", "Roundup", "1.25 gal", "10 gal"),
               ("mix_recipe", "Plateau", "12 oz", "10 gal")],
    "c24-22": [("quantity_used", "", "5 gal", "")],
    "c24-26": [("quantity_left", "", "15", ""),
               ("mix_recipe", "Tordon 22K", "110", "50 gal"),
               ("mix_recipe", "Freelexx 2,4-D", "80", "50 gal"),
               ("mix_recipe", "Liberate", "16", "50 gal"),
               ("mix_recipe", "Choice", "16", "50 gal"),
               ("mix_recipe", "Tordon 22K", "88", "40 gal"),
               ("mix_recipe", "Freelexx 2,4-D", "64", "40 gal"),
               ("mix_recipe", "Liberate", "13", "40 gal"),
               ("mix_recipe", "Choice", "13", "40 gal")],
    "c24-32": [("quantity_left", "", "20 gal", "")],
}

SOURCE_KEY = "nd_cass_county_weed_control_spray_reports"

ADJUVANTS = {"Liberate", "Choice", "MSO"}

SAMPLE = ["c24-01", "c24-09", "c24-20", "c24-32", "c25-01", "c25-09", "c25-27", "c26-01", "c26-09", "c26-17"]

# Pages that are not spray report forms.
GUARDRAIL_MAPS = {"c24-15", "c25-12", "c26-04"}
STRIP_TEST = {"c24-06", "c24-07"}
SYNC_MAPS = {"c24-04", "c24-21", "c24-27", "c24-29", "c24-31", "c24-33", "c24-35", "c24-37",
             "c25-04", "c25-06", "c25-08", "c25-30", "c25-31", "c25-33"} | {f"c25-{i}" for i in range(13, 25)}
ATTACHED = {
    "c24-02": "c24-01", "c24-04": "c24-03", "c24-06": "c24-05", "c24-07": "c24-05", "c24-08": "c24-05",
    "c24-17": "c24-16", "c24-18": "c24-16", "c24-19": "c24-16", "c24-21": "c24-20", "c24-23": "c24-22",
    "c24-25": "c24-24", "c24-27": "c24-26", "c24-29": "c24-28", "c24-31": "c24-30", "c24-33": "c24-32",
    "c24-35": "c24-34", "c24-37": "c24-36",
    "c25-02": "c25-01", "c25-04": "c25-03", "c25-06": "c25-05", "c25-08": "c25-07", "c25-26": "c25-25",
    "c25-28": "c25-27", "c25-30": "c25-29", "c25-31": "c25-29", "c25-33": "c25-32", "c25-35": "c25-34",
    "c26-06": "c26-05", "c26-08": "c26-07", "c26-10": "c26-09", "c26-12": "c26-11", "c26-14": "c26-13",
    "c26-15": "c26-13", "c26-16": "c26-13", "c26-18": "c26-17", "c26-20": "c26-19",
}
for i in range(13, 25):
    ATTACHED[f"c25-{i}"] = "c25-09; c25-10; c25-11"

OVERRIDE = {
    "c24-05": ("not_in_gps", "", "same_day_gps_cell_matches_c24-10_at_page"),
    "c24-13": ("probable_gps_overlap", "2024-07-08", "date_illegible_july_2024"),
    "c24-14": ("probable_gps_overlap", "2024-07-10", "adjacent_day_bareground_gps"),
    "c24-16": ("probable_gps_overlap", "2024-07-10", "adjacent_day_gps_at_same_three_tower_towns"),
}

REPORT_FLAGS = {
    "c24-05": "chemicals_on_attached_strip_test_list",
    "c24-13": "date_illegible",
    "c24-14": "miles_suspect",
    "c24-24": "spot_sprayed; weather_time_after_end_time",
    "c26-09": "start_time_am_pm_both_marked",
}

CHEM_FLAGS = {
    ("c24-09", "Makaze"): "rate_suspect",
    ("c24-13", "Makaze"): "rate_suspect",
    ("c24-14", "Makaze"): "rate_suspect",
    ("c24-16", "Makaze"): "rate_suspect",
    ("c25-25", "Liberate"): "gpa_suspect",
    ("c26-07", "Liberate"): "gpa_suspect",
    ("c26-17", "HighNoon"): "gpa_suspect",
}

STRIPS = [
    (1, "Freelexx", "32 oz", "16 oz", "2.0 oz Liberate + 1.6 oz Choice Weathermaster"),
    (2, "Venue/Freelexx", "3.5 oz/32 oz", "1.75 oz/16 oz", "12.8 oz MSO + 1.6 oz Choice Weathermaster"),
    (3, "Facet L", "64 oz/acre", "32 oz", "16 oz MSO + 1.6 oz Choice Weathermaster"),
    (4, "Tordon/Freelexx", "23 oz/16 oz", "11.5 oz/8 oz", "2.0 oz Liberate + 1.6 oz Choice Weathermaster"),
    (5, "Tordon/HighNoon", "16 oz/16 oz", "8 oz/8 oz", "2.0 oz Liberate + 1.6 oz Choice Weathermaster"),
    (6, "Tordon/HighNoon/Freelexx", "16 oz/20 oz/16 oz", "8 oz/10 oz/8 oz", "2.0 oz Liberate + 1.6 oz Choice Weathermaster"),
    (7, "Tordon/Overdrive", "12 oz/4 oz", "6 oz/2 oz", "2.0 oz Liberate + 1.6 oz Choice Weathermaster"),
]


def rid(p):
    return f"cassnd_report_20{p[1:3]}_p{p[4:]}"


def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def split_mixed(s):
    if not s:
        return ""
    out = []
    for tok in s.split():
        if tok in ("gal", "lb", "oz") and out:
            out[-1] += " " + tok
        else:
            out.append(tok)
    return "; ".join(out)


def main():
    gps = collections.defaultdict(list)
    with open(os.path.join(HERE, "cass-nd-gps-grid-cells.csv")) as f:
        for r in csv.DictReader(f):
            if r["operator"] == "Cass County Weed Control" and r["year"] >= "2024":
                gps[r["date"]].append(r)

    reports, chems, weather, extra, overlap = [], [], [], [], []
    forms = {}
    for line in REPORTS.strip().splitlines():
        p, date, site, targets, start, end, miles, gal, acres, unit, wp, chem = line.split("|")
        forms[p] = date
        fname = FILES[p[1:3]][0]
        items = [c.split("@") for c in chem.split(";")] if chem else []
        if p in OVERRIDE:
            status, gdate, why = OVERRIDE[p]
        elif date in gps:
            status, gdate, why = "gps_overlap", date, "same_day_county_gps"
        else:
            status, gdate, why = "not_in_gps", "", "no_county_gps_on_date"
        g = gps.get(gdate, [])
        gprod = sorted({x for r in g for x in r["products"].split("; ") if x})
        gtgt = sorted({x for r in g for x in r["targets"].split("; ") if x})
        prods = [c[0] for c in items]
        herb = [x for x in prods if x not in ADJUVANTS]
        gl = {x.lower() for x in gprod}
        added = [x for x in herb if x.lower() not in gl and x.lower().replace(" 2,4-d", "") not in gl] if g else []
        base = {"report_id": rid(p), "source_file": fname, "page": int(p[4:])}
        reports.append({
            **base, "year": "20" + p[1:3], "date": date, "operator": "Cass County Weed Control",
            "site_type": site, "place": PLACES.get(p, ""), "waypoints": wp, "targets": targets,
            "start_time": start, "end_time": end, "miles_as_written": miles,
            "total_gallons_applied": gal, "acres_sprayed": acres, "sprayer_unit": unit,
            "products": "; ".join(prods), "gps_relation": status, "gps_date": gdate,
            "flags": REPORT_FLAGS.get(p, ""), "in_totals": "no", "transcribed": "yes",
        })
        overlap.append({
            "report_id": rid(p), "date": date, "in_initial_sample": "yes" if p in SAMPLE else "no",
            "gps_relation": status, "basis": why, "gps_date": gdate, "gps_cells": len(g),
            "gps_acres": round(sum(float(r["acres_applied"] or 0) for r in g), 2) if g else "",
            "gps_products": "; ".join(gprod), "gps_targets": "; ".join(gtgt),
            "report_herbicides": "; ".join(herb), "report_herbicides_not_in_gps": "; ".join(added),
            "report_targets": targets,
        })
        for i, (prod, epa, rate, gpa, mixed) in enumerate(items, 1):
            flag = CHEM_FLAGS.get((p, prod), "")
            chems.append({
                "report_id": rid(p), "line": i, "date": date, "product": prod,
                "product_role": "adjuvant" if prod in ADJUVANTS else "herbicide",
                "epa_reg_no": epa, "rate_per_acre_as_written": rate, "gpa_as_written": gpa,
                "quantity_mixed_as_written": split_mixed(mixed), "flags": flag,
                "in_totals": "no", "transcribed": "yes",
            })
        for kind, prod, amt, basis in EXTRA.get(p, []):
            extra.append({"report_id": rid(p), "entry": kind, "product": prod, "amount_as_written": amt,
                          "per": basis, "in_totals": "no", "transcribed": "yes"})
    for line in WEATHER.strip().splitlines():
        p, rest = line.split("|")
        for i, obs in enumerate(rest.split(";"), 1):
            t, temp, wind, d = obs.split("/")
            weather.append({"report_id": rid(p), "reading": i, "time": t, "temperature_f": temp,
                            "wind_mph": wind, "wind_direction_deg": d, "transcribed": "yes"})

    pages = []
    for y, (fname, n, sha) in FILES.items():
        for i in range(1, n + 1):
            p = f"c{y}-{i:02d}"
            if p in forms:
                kind, link = "spray_report_form", rid(p)
            elif p in GUARDRAIL_MAPS:
                kind, link = "county_guardrail_map", ""
            elif p in STRIP_TEST:
                kind, link = "strip_test_list", rid("c24-05")
            else:
                kind = "spraysync_screenshot" if p in SYNC_MAPS else "site_map"
                link = "; ".join(rid(x) for x in ATTACHED[p].split("; "))
            pages.append({"source_file": fname, "sha256": sha, "page": i, "page_kind": kind, "report_ids": link})

    strips = [{"source_file": FILES["24"][0], "page": 6, "report_id": rid("c24-05"),
               "applied_date_as_printed": "2023-06-12", "strip": s, "herbicide_mix": m,
               "rate_per_acre": r, "mix_for_5_gal_at_10_gal_per_acre": q, "adjuvant": a,
               "flags": "printed_year_differs_from_report", "in_totals": "no", "transcribed": "yes"}
              for s, m, r, q, a in STRIPS]

    staged = []
    for r in reports:
        r["staged"] = "yes" if r["gps_relation"] == "not_in_gps" else "no"
        if r["staged"] == "no":
            continue
        lines = [c for c in chems if c["report_id"] == r["report_id"]]
        props = {
            "application_date": r["date"], "source_file": r["source_file"], "page": r["page"],
            "site_type": r["site_type"], "place": r["place"], "waypoints": r["waypoints"],
            "targets": r["targets"], "start_time": r["start_time"], "end_time": r["end_time"],
            "sprayer_unit": r["sprayer_unit"], "flags": r["flags"],
            "products": [{"product": c["product"], "epa_reg_no": c["epa_reg_no"],
                          "rate_per_acre_as_written": c["rate_per_acre_as_written"],
                          "gpa_as_written": c["gpa_as_written"],
                          "quantity_mixed_as_written": c["quantity_mixed_as_written"],
                          "flags": c["flags"]} for c in lines],
            "location": "place or road names only; not geolocated",
            "extraction": "transcribed from the scanned handwritten form",
            "transcribed": True, "amounts_in_totals": False, "confidence": "medium",
        }
        staged.append({
            "state_abbr": "ND", "source_key": SOURCE_KEY, "record_id": r["report_id"], "year": r["year"],
            "county": "Cass", "operator": r["operator"],
            "activity": "Noxious weed control, " + r["site_type"].replace("_", " ") + " (handwritten spray report; not geolocated)",
            "chemical": r["products"], "helicopter": "false", "acres": "", "lat": "", "lon": "",
            "raw_props": json.dumps(props, sort_keys=True),
        })

    write("cass-nd-spray-report-staged-rows.csv", staged)
    write("cass-nd-spray-reports.csv", reports)
    write("cass-nd-spray-report-chemicals.csv", chems)
    write("cass-nd-spray-report-weather.csv", weather)
    write("cass-nd-spray-report-extra-entries.csv", extra)
    write("cass-nd-spray-report-gps-overlap.csv", overlap)
    write("cass-nd-spray-report-pages.csv", pages)
    write("cass-nd-strip-test-list.csv", strips)

    rel = collections.Counter(r["gps_relation"] for r in reports)
    by_year = {y: dict(collections.Counter(r["gps_relation"] for r in reports if r["year"] == y))
               for y in ("2024", "2025", "2026")}
    summary = {
        "pages": len(pages),
        "page_kinds": dict(collections.Counter(r["page_kind"] for r in pages)),
        "reports": len(reports),
        "chemical_lines": len(chems),
        "weather_readings": len(weather),
        "extra_entries": len(extra),
        "gps_relation": dict(rel),
        "gps_relation_by_year": by_year,
        "initial_sample": dict(collections.Counter(o["gps_relation"] for o in overlap if o["in_initial_sample"] == "yes")),
        "staged": len(staged),
        "staging_source_key": SOURCE_KEY,
        "staging_source_id": 177,
    }
    path = os.path.join(HERE, "normalize_summary.json")
    with open(path) as f:
        d = json.load(f)
    d["handwritten_spray_reports"] = summary
    with open(path, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
