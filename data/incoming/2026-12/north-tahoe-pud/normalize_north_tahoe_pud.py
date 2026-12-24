#!/usr/bin/env python3
"""Normalize the North Tahoe PUD source-water release (2026-12-23) into
monitoring-results CSVs. Monitoring results, not applications. Nothing is loaded.

Usage: python3 normalize_north_tahoe_pud.py <folder holding the released files>

Values below were transcribed from the laboratory sample-result pages and
checked against rendered page images (scanned 2023 pages) or the PDF text
layer (2026 pages). Only sample results are transcribed; QC, blank, spike
and surrogate rows are excluded. Raw files are not committed.
"""
import csv, hashlib, json, os, sys

HERB = "herbicide"
INSECT = "insecticide"
FUM = "soil fumigant (nematicide)"
FUNG = "fungicide / pesticide intermediate"
BYP = "pesticide byproduct / regulated SOC"

# analyte -> (class)
CLS = {
 "2,4,5-T": HERB, "2,4,5-TP (Silvex)": HERB, "2,4-D": HERB, "2,4-DB": HERB,
 "Acifluorfen": HERB, "Alachlor": HERB, "Atrazine": HERB, "Bentazon": HERB,
 "Dalapon": HERB, "DCPA": HERB, "Dicamba": HERB, "Dichloroprop": HERB,
 "Dinoseb": HERB, "Diquat": HERB, "Diquat (dissolved)": HERB, "Endothall": HERB,
 "Glyphosate": HERB, "Molinate": HERB, "Picloram": HERB, "Simazine": HERB,
 "Thiobencarb": HERB, "Pentachlorophenol": "wood preservative / herbicide",
 "3,5-Dichlorobenzoic acid": "benzoic acid (herbicide-method analyte)",
 "Aldicarb": INSECT, "Aldicarb Sulfone": INSECT, "Aldicarb Sulfoxide": INSECT,
 "Carbaryl": INSECT, "Carbofuran": INSECT, "3-Hydroxycarbofuran": INSECT,
 "Methiocarb": INSECT, "Methomyl": INSECT, "Oxamyl": INSECT, "Propoxur": INSECT,
 "Chlordane (Technical)": INSECT, "Chlordane": INSECT, "a-Chlordane": INSECT,
 "g-Chlordane": INSECT, "Endrin": INSECT, "Heptachlor": INSECT,
 "Heptachlor Epoxide": INSECT, "Lindane": INSECT, "g-BHC": INSECT,
 "Methoxychlor": INSECT, "Toxaphene": INSECT,
 "EDB": FUM, "DBCP": FUM, "Hexachlorobenzene": FUNG,
 "Hexachlorocyclopentadiene": BYP,
 "2,3,7,8-TCDD": "dioxin (byproduct of some herbicides)",
}

SITES = {
 "carnelian": dict(site="Carnelian Woods Well (raw)", zip_folder="Carnelian Well",
                   water_system="Carnelian Woods", pwsid="CA3110023", source_id="CA3110023_001"),
 "park": dict(site="Regional Park Well (raw)", zip_folder="Park Well 2",
              water_system="Tahoe Main", pwsid="CA3110001", source_id="CA3110001_005"),
 "national": dict(site="National Ave intake (raw), Tahoe Main Lake Intake", zip_folder="Tahoe Main Lake Intake 3",
                  water_system="Tahoe Main", pwsid="CA3110001", source_id="CA3110001_003"),
}

def blk(analytes, method, lab):
    return [(a, rl, method, lab) for a, rl in analytes]

rows = []

def add(site, date, lab_id, sample_label, source_file, page, items, dioxin=None):
    for a, rl, method, lab in items:
        rows.append(dict(site_key=site, sample_date=date, lab_sample_id=lab_id,
                         sample_label=sample_label, analyte=a, reporting_limit=rl,
                         method=method, laboratory=lab, source_file=source_file,
                         source_page=page))
    if dioxin:
        rows.append(dict(site_key=site, sample_date=date, lab_sample_id=lab_id,
                         sample_label=sample_label, analyte="2,3,7,8-TCDD",
                         reporting_limit=dioxin[0], method="EPA 1613B",
                         laboratory=dioxin[1], source_file=source_file,
                         source_page=dioxin[2], dioxin_result=dioxin[3]))

MC = "McCampbell Analytical"
NCL = "North Coast Laboratories"

# ---- Carnelian Woods Well, 2023-10-12 (GFJ0683)
F = "Annual Carnelian Well State Report.pdf"
add("carnelian", "2023-10-12", "GFJ0683-01", "GFJ0683-01 Carnelian Woods Well Raw", F, 13,
    blk([("g-BHC","0.020"),("Chlordane (Technical)","0.10"),("a-Chlordane","0.050"),
         ("g-Chlordane","0.050"),("Endrin","0.010"),("Heptachlor","0.010"),
         ("Heptachlor Epoxide","0.010"),("Hexachlorobenzene","0.50"),
         ("Hexachlorocyclopentadiene","1.0"),("Methoxychlor","0.10"),("Toxaphene","0.50")],
        "EPA 505", MC))
add("carnelian", "2023-10-12", "GFJ0683-01", "GFJ0683-01 Carnelian Woods Well Raw", F, 14,
    blk([("Bentazon","0.20"),("2,4-D","0.20"),("Dalapon","0.20"),("DCPA","0.20"),
         ("Dinoseb","0.20"),("Pentachlorophenol","0.20"),("Picloram","0.20"),
         ("2,4,5-TP (Silvex)","0.20")], "EPA 515.3", MC))
add("carnelian", "2023-10-12", "GFJ0683-01", "GFJ0683-01 Carnelian Woods Well Raw", F, 15,
    blk([("Alachlor","0.24"),("Atrazine","0.24"),("Molinate","0.24"),("Simazine","0.24"),
         ("Thiobencarb","0.24")], "EPA 525.2", MC))
add("carnelian", "2023-10-12", "GFJ0683-01", "GFJ0683-01 Carnelian Woods Well Raw", F, 16,
    blk([("Glyphosate","5.0")], "EPA 547", MC))
add("carnelian", "2023-10-12", "GFJ0683-01", "GFJ0683-01 Carnelian Woods Well Raw", F, 17,
    blk([("Diquat","0.080")], "EPA 549.2", MC))
# ---- Carnelian Woods Well, 2023-10-31 (GFJ1435): carbamates + endothall + dioxin
F2 = "Annual Carnelian Well State Report.pdf"
add("carnelian", "2023-10-31", "GFJ1435-01", "GFJ1435-01 Carnelian Woods Well Raw", F2, 81,
    blk([("3-Hydroxycarbofuran","3.0"),("Aldicarb","3.0"),("Aldicarb Sulfone","4.0"),
         ("Aldicarb Sulfoxide","3.0"),("Carbaryl","5.0"),("Carbofuran","5.0"),
         ("Methiocarb","5.0"),("Methomyl","2.0"),("Oxamyl","5.0"),("Propoxur","5.0")],
        "EPA 531.1", NCL)
    + blk([("Endothall","45")], "EPA 548.1", NCL))

# ---- Carnelian Woods Well, 2023-12-20 (GFL0913): EDB/DBCP
add("carnelian", "2023-12-20", "GFL0913-01", "GFL0913-01 Carnelian Woods Well Raw", F2, 60,
    blk([("DBCP","0.0098"),("EDB","0.020")], "EPA 504.1", NCL))

# ---- Regional Park Well, 2023-10-11 (GFJ0604)
P = "Annual Park Well State Report.pdf"
add("park", "2023-10-11", "GFJ0604-01", "GFJ0604-01 Regional Park Well", P, 50,
    blk([("g-BHC","0.020"),("Chlordane (Technical)","0.10"),("a-Chlordane","0.050"),
         ("g-Chlordane","0.050"),("Endrin","0.010"),("Heptachlor","0.010"),
         ("Heptachlor Epoxide","0.010"),("Hexachlorobenzene","0.50"),
         ("Hexachlorocyclopentadiene","1.0"),("Methoxychlor","0.10"),("Toxaphene","0.50")],
        "EPA 505", MC))
add("park", "2023-10-11", "GFJ0604-01", "GFJ0604-01 Regional Park Well", P, 51,
    blk([("Bentazon","0.20"),("2,4-D","0.20"),("Dalapon","0.20"),("DCPA","0.20"),
         ("Dinoseb","0.20"),("Pentachlorophenol","0.20"),("Picloram","0.20"),
         ("2,4,5-TP (Silvex)","0.20")], "EPA 515.3", MC))
add("park", "2023-10-11", "GFJ0604-01", "GFJ0604-01 Regional Park Well", P, 53,
    blk([("Alachlor","0.24"),("Atrazine","0.24"),("Molinate","0.24"),("Simazine","0.24"),
         ("Thiobencarb","0.24")], "EPA 525.2", MC))
add("park", "2023-10-11", "GFJ0604-01", "GFJ0604-01 Regional Park Well", P, 54,
    blk([("Carbofuran","2.0"),("Oxamyl","2.0")], "EPA 531.1", MC))
add("park", "2023-10-11", "GFJ0604-01", "GFJ0604-01 Regional Park Well", P, 55,
    blk([("Glyphosate","5.0")], "EPA 547", MC))
add("park", "2023-10-11", "GFJ0604-01", "GFJ0604-01 Regional Park Well", P, 56,
    blk([("Endothall","6.0")], "EPA 548.1", MC))
# ---- Regional Park Well, 2023-12-20 (GFL0915): diquat + EDB/DBCP
add("park", "2023-12-20", "GFL0915-01", "GFL0915-01 Park Well", P, 75,
    blk([("Diquat (dissolved)","0.40")], "EPA 549.2", NCL)
    + blk([("DBCP","0.0099"),("EDB","0.020")], "EPA 504.1", NCL))

# ---- National Ave Raw, 2023-10-25 (GFJ1286)
N = "Annual NAWTP State Report.pdf"
add("national", "2023-10-25", "GFJ1286-01", "GFJ1286-01 National Ave Raw", N, 49,
    blk([("Diquat (dissolved)","0.40")], "EPA 549.2", NCL)
    + blk([("DBCP","0.0099"),("EDB","0.020")], "EPA 504.1", NCL)
    + blk([("Atrazine","0.25"),("Molinate","0.50"),("Simazine","0.25")], "EPA 507", NCL))
add("national", "2023-10-25", "GFJ1286-01", "GFJ1286-01 National Ave Raw", N, 50,
    blk([("Carbofuran","5.0"),("Oxamyl","5.0")], "EPA 531.1", NCL)
    + blk([("2,4-D","10"),("Bentazon","2.0"),("Dalapon","10"),("Dinoseb","2.0"),
           ("Pentachlorophenol","0.20"),("Picloram","1.0"),("2,4,5-TP (Silvex)","1.0")],
          "EPA 515.3", NCL)
    + blk([("Endothall","45")], "EPA 548.1", NCL)
    + blk([("Glyphosate","5.0")], "EPA 547", NCL))
add("national", "2023-10-25", "GFJ1286-01", "GFJ1286-01 National Ave Raw", N, 51,
    blk([("Alachlor","0.20"),("Chlordane","0.099"),("Endrin","0.0099"),
         ("Hexachlorobenzene","0.0099"),("Hexachlorocyclopentadiene","0.050"),
         ("Heptachlor","0.0099"),("Heptachlor Epoxide","0.0099"),("Lindane","0.0099"),
         ("Methoxychlor","0.099"),("Toxaphene","0.50")], "EPA 505", NCL))
add("national", "2023-10-25", "GFJ1286-01", "GFJ1286-01 National Ave Raw", N, 19,
    blk([("Thiobencarb","0.24")], "EPA 525.2", MC))

# ---- 2026 samples
G1 = "GII0821_4 CEI 10 06 26 1635.pdf"
BSK = "BSK Associates"
def soc2026_common():
    return (blk([("EDB","0.020"),("DBCP","0.010")], "EPA 504.1", BSK)
            + blk([("Chlordane (Technical)","0.10"),("Endrin","0.10"),("Heptachlor","0.010"),
                   ("Heptachlor Epoxide","0.010"),("Hexachlorobenzene","0.50"),
                   ("Hexachlorocyclopentadiene","1.0"),("Lindane","0.20"),
                   ("Methoxychlor","10"),("Toxaphene","1.0")], "EPA 505", BSK))
add("park", "2026-09-16", "GII0821-01", "GII0821-01 005_Park Well", G1, 25,
    soc2026_common()
    + blk([("2,4,5-TP (Silvex)","1.0"),("2,4-D","10"),("Bentazon","2.0"),("Dalapon","10"),
           ("Dinoseb","2.0"),("Pentachlorophenol","0.20"),("Picloram","1.0")], "EPA 515.4", BSK))
add("park", "2026-09-16", "GII0821-01", "GII0821-01 005_Park Well", G1, 26,
    blk([("Alachlor","1.0"),("Atrazine","0.50"),("Molinate","2.0"),("Simazine","1.0"),
         ("Thiobencarb","1.0")], "EPA 525.3", BSK)
    + blk([("Carbofuran","5.0"),("Oxamyl","20")], "EPA 531.1", BSK))
add("park", "2026-09-16", "GII0821-01", "GII0821-01 005_Park Well", G1, 27,
    blk([("Glyphosate","25")], "EPA 547", BSK)
    + blk([("Endothall","45")], "EPA 548.1", BSK)
    + blk([("Diquat","4.0")], "EPA 549.2", BSK))

G2 = "GII1053_4 CEI 10 29 26 1203.pdf"
add("carnelian", "2026-09-22", "GII1053-01", "GII1053-01 001_Well 01", G2, 25, soc2026_common())
add("carnelian", "2026-09-22", "GII1053-01", "GII1053-01 001_Well 01", G2, 26,
    blk([("Alachlor","1.0"),("Atrazine","0.50"),("Molinate","2.0"),("Simazine","1.0"),
         ("Thiobencarb","1.0")], "EPA 525.3", BSK)
    + blk([("Carbofuran","5.0"),("Oxamyl","20")], "EPA 531.1", BSK)
    + blk([("Glyphosate","25")], "EPA 547", BSK)
    + blk([("Endothall","45")], "EPA 548.1", BSK)
    + blk([("Diquat","4.0")], "EPA 549.2", BSK))
WECK_ACIDS = [("2,4,5-T","0.20"),("2,4,5-TP (Silvex)","0.20"),("2,4-D","0.40"),("2,4-DB","2.0"),
              ("3,5-Dichlorobenzoic acid","1.0"),("Acifluorfen","0.40"),("Bentazon","2.0"),
              ("Dalapon","0.40"),("DCPA","0.10"),("Dicamba","0.60"),("Dichloroprop","0.30"),
              ("Dinoseb","0.40"),("Pentachlorophenol","0.20"),("Picloram","0.60")]
add("carnelian", "2026-09-22", "GII1053-01", "GII1053-01 001_Well 01", G2, 45,
    blk(WECK_ACIDS, "EPA 515.4", "Weck Laboratories"))
add("national", "2026-09-29", "GII1393-01", "GII1393-01 003 National Ave", "SOC's.pdf", 15,
    blk(WECK_ACIDS, "EPA 515.4", "Weck Laboratories"))

# 2,3,7,8-TCDD (EPA 1613B, pg/L), dioxin package. Not a pesticide; kept in a
# separate file. 2023 reports print the result as "DL= <value>" (not detected,
# sample detection limit shown); 2026 reports print "ND < <value>".
DIOXIN = [
 # site, date, lab_sample_id, sample_label, result_as_printed, sdl, rl, source_file, page
 ("park", "2023-10-11", "GFJ0604-01", "Regional Park Well GFJ0604-01", "DL= 4.18", "4.18", "4.88", "Annual Park Well State Report.pdf", 15),
 ("national", "2023-10-25", "GFJ1286-01", "National Ave Raw GFJ1286-01", "DL= 2.64", "2.64", "5.01", "Annual NAWTP State Report.pdf", 11),
 ("carnelian", "2023-10-31", "GFJ1435-01", "Carnelian Woods Well Raw GFJ1435-01", "DL= 2.78", "2.78", "4.87", "Annual Carnelian Well State Report.pdf", 75),
 ("park", "2026-09-16", "GII0821-01", "GII0821-01 005_Park Well", "ND < 0.654", "0.654", "4.81", "GII0821_4 CEI 10 06 26 1635.pdf", 18),
 ("carnelian", "2026-09-22", "GII1053-01", "GII1053-01 001_Well 01", "ND < 0.112", "0.112", "4.84", "GII1053_4 CEI 10 29 26 1203.pdf", 17),
]

MANIFEST = [
 ("Carnelian Well.zip", "", "zip archive (item 1)"),
 ("Park Well 2.zip", "", "zip archive (item 1)"),
 ("Tahoe Main Lake Intake 3.zip", "", "zip archive (item 1)"),
 ("20251212_PW_TWSA_WCP_AnnualReport2025.pdf", "", "item 2: TWSA watershed control program annual report 2025"),
 ("Carnelian Well/Carnelian Well/2023/Annual Carnelian Well State Report.pdf", "Carnelian Well", "2023 state report; contains the Carnelian 2023 lab packages"),
 ("Carnelian Well/Carnelian Well/2023/Carnelian Well - Chemical.pdf", "Carnelian Well", "2023 lab package; pages repeat the annual state report"),
 ("Carnelian Well/Carnelian Well/2023/Carnelian Well - Chemical #2.pdf", "Carnelian Well", "2023 lab package; pages repeat the annual state report"),
 ("Carnelian Well/Carnelian Well/2023/Carnelian Well - Dioxin, Endothall, Carbamates.pdf", "Carnelian Well", "2023 lab package; pages repeat the annual state report"),
 ("Carnelian Well/Carnelian Well/2023/Carnelian Well Alachlor 10-30-23.pdf", "Carnelian Well", "2023 alachlor page (EPA 525.2), same results as the annual state report"),
 ("Carnelian Well/Carnelian Well/2026/GII1053_4 CEI 10 29 26 1203.pdf", "Carnelian Well", "2026 Title 22 lab report, 001_Well 01"),
 ("Park Well 2/Park Well/2023/Annual Park Well State Report.pdf", "Park Well 2", "2023 state report; contains the Park Well 2023 lab packages"),
 ("Park Well 2/Park Well/2023/Park Well - Chemical (Amended).pdf", "Park Well 2", "2023 lab package; pages repeat the annual state report"),
 ("Park Well 2/Park Well/2023/Park Well - Chemical #2.pdf", "Park Well 2", "2023 lab package; pages repeat the annual state report"),
 ("Park Well 2/Park Well/2023/Park Well Alachlor 10-30-23.pdf", "Park Well 2", "2023 alachlor page (EPA 525.2), same results as the annual state report"),
 ("Park Well 2/Park Well/2026/GII0821_4 CEI 10 06 26 1635.pdf", "Park Well 2", "2026 Title 22 lab report, 005_Park Well"),
 ("Tahoe Main Lake Intake 3/Tahoe Main Lake Intake/2023/Annual NAWTP State Report.pdf", "Tahoe Main Lake Intake 3", "2023 state report; contains the National Ave Raw 2023 lab packages"),
 ("Tahoe Main Lake Intake 3/Tahoe Main Lake Intake/2023/NAWTP - Chemical (Amended).pdf", "Tahoe Main Lake Intake 3", "2023 lab package; pages repeat the annual state report"),
 ("Tahoe Main Lake Intake 3/Tahoe Main Lake Intake/2023/National Ave Raw Alachlor 10-30-23.pdf", "Tahoe Main Lake Intake 3", "2023 organohalide pesticides page (EPA 505), same results as the annual state report"),
 ("Tahoe Main Lake Intake 3/Tahoe Main Lake Intake/2026/PRA - North Tahoe PUD raw and source-water monitoring for herbicides, 2018-present.pdf", "Tahoe Main Lake Intake 3", "copy of our own records request (lists items 1-3)"),
 ("Tahoe Main Lake Intake 3/Tahoe Main Lake Intake/2026/SOC's.pdf", "Tahoe Main Lake Intake 3", "2026 lab report, 003 National Ave (chlorinated acid herbicides)"),
]

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def pages(path):
    import subprocess
    if not path.lower().endswith(".pdf"):
        return ""
    o = subprocess.run(["pdfinfo", path], capture_output=True, text=True).stdout
    for l in o.splitlines():
        if l.startswith("Pages"):
            return l.split()[1]
    return ""

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else None
    out = os.path.dirname(os.path.abspath(__file__))
    cols = ["agency","site","water_system","pwsid","source_id","sample_label","lab_sample_id",
            "sample_date","matrix","analyte","analyte_class","result","is_detect",
            "reporting_limit","units","method","laboratory","record_type","source_file",
            "source_page"]
    fixed = []
    for r in rows:
        s = SITES[r["site_key"]]
        d = dict(agency="North Tahoe Public Utility District", site=s["site"],
                 water_system=s["water_system"], pwsid=s["pwsid"], source_id=s["source_id"],
                 sample_label=r["sample_label"], lab_sample_id=r["lab_sample_id"],
                 sample_date=r["sample_date"], matrix="drinking water (raw source)",
                 analyte=r["analyte"], analyte_class=CLS[r["analyte"]],
                 result="ND", is_detect="false", reporting_limit=r["reporting_limit"],
                 units="ug/L", method=r["method"], laboratory=r["laboratory"],
                 record_type="monitoring results, not applications",
                 source_file=r["source_file"], source_page=r["source_page"])
        fixed.append(d)
    pest = [d for d in fixed if d["analyte"] != "2,3,7,8-TCDD"]
    pest.sort(key=lambda d: (d["sample_date"], d["site"], int(d["source_page"])))
    with open(os.path.join(out, "north-tahoe-pud-monitoring-results-2023-2026.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(pest)
    dcols = ["agency","site","water_system","pwsid","source_id","sample_label","lab_sample_id",
             "sample_date","analyte","result_as_printed","sample_detection_limit","reporting_limit",
             "units","method","laboratory","record_type","source_file","source_page"]
    with open(os.path.join(out, "north-tahoe-pud-dioxin-tcdd-2023-2026.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(dcols)
        for site, date, lid, lab, res, sdl, rl, sf, pg in DIOXIN:
            s2 = SITES[site]
            w.writerow(["North Tahoe Public Utility District", s2["site"], s2["water_system"], s2["pwsid"],
                        s2["source_id"], lab, lid, date, "2,3,7,8-TCDD", res, sdl, rl, "pg/L",
                        "EPA 1613B", "Ceres Analytical Laboratory",
                        "monitoring results, not applications", sf, pg])
    if src:
        with open(os.path.join(out, "north-tahoe-pud-file-manifest.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["file","archive","sha256","size_bytes","pages","role","committed"])
            for rel, arch, role in MANIFEST:
                pth = os.path.join(src, rel)
                w.writerow([os.path.basename(rel), arch, sha(pth), os.path.getsize(pth), pages(pth), role, "no (raw file)"])
    from collections import Counter
    print(len(pest), "pesticide/herbicide rows;", sum(d["is_detect"]=="true" for d in pest), "detects")
    print(Counter((d["site"], d["sample_date"]) for d in pest))
    print(len(DIOXIN), "dioxin rows")

if __name__ == "__main__":
    main()
