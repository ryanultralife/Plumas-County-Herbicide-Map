#!/usr/bin/env python3
"""Normalize the Caltrain public-records release, NextRequest #26-255 (received 2026-12-23).

Seven files:
  six safety data sheets (SDS): Alligare Promenade SC (EPA 81927-78), Credit 5.4 Extra (71368-126),
      Esplanade 200SC (432-1516), Milestone, Novita MSO XTRA (adjuvant), Oust XP (432-1552)
  Weed sprayer FY 27 FY 28 fixed.docx
      one table, "OFF ROAD ACCESS LOCATIONS FOR WEED SPRAYER", image only (an EMF picture), with the note
      "shaded areas can be sprayed from hyrail truck using long spray pattern". Columns: Milepost, Tracks,
      short description, Map Page, Aprox Acres. 45 rows. No dates, products or rates.

The table is transcribed by eye from a 300 dpi rendering of the docx (the rows are listed below). It is a
list of planned/accessible spray locations for FY27-FY28, not a record of applications. Mileposts are
kept as printed; no coordinates are derived. Caltrain said application logs are held by its contract
operator Transit America Services, Inc. (TASI).

Writes under the output folder (default data/incoming/2026-12/caltrain):
  caltrain-weed-sprayer-off-road-access-locations.csv
  caltrain-release-documents.csv
  normalize_summary.json

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_caltrain.py <folder with the release files> [--out DIR]
"""
import argparse, csv, hashlib, json, os, zipfile

# (milepost, tracks, description, map page, approx acres, shaded)
ROWS = [
    ("0.0 to 0.3", "All", "Tracks 1-12 and all Yard Tracks", "0A", "12", False),
    ("3.65 to 3.75", "MT1", "Carroll Street lead/derail all the way to entrance gate", "3A", "0.26", False),
    ("8.1 to 9.6", "YARD", "South City Yard tracks 1, 3 and 5-Hyrail as much as possible", "8A to 9A", "3.5", True),
    ("8.6 to 9.6", "YARD", "South City Yard tracks 4 and 6-Hyrail as much as possible", "8A to 9A", "3.5", True),
    ("9.5 to 9.7", "YARD", "South City Yard-from the colma creek bridge to behind La Quinta Hotel", "9A", "1.25", True),
    ("9.8 to 9.9", "MT1", "Behind businesses from San Bruno Canal going south(from track)", "9A", "0.25", True),
    ("10.2 to 10.8", "MT2", "Long spray from track to fence-additional square footage", "10A", "0.75", True),
    ("14.1 to 14.4", "MT2", "From Signal House heading south-off road", "14A", "0.35", False),
    ("14.5 to 14.9", "MT1", "Long Spray from track to fence-additional square footage", "14A", "0.75", True),
    ("15.6 to 16.2", "MT1", "From Burlingame Station to Ped x-ing-off road", "15A", "0.8", False),
    ("16.7 to 17.15", "BOTH", "From Pennisula to South of Bellwood-long Spray from track)", "16A to 17A", "1", True),
    ("18.4 to 18.7", "MT1", "North of Hayward Park Station and up to 9th Ave", "18A", "2.5", False),
    ("18.7 to 19.0", "MT2", "From 17th Street to Hwy 92 overpass and behind Hayward Par Station (off road)", "18A", "1.2", False),
    ("19.52", "MT2", "Spray inside fences both north and south side 25th Ave", "19A", "1", False),
    ("21.83", "Station", "Spray fenced area MT2 side of Belmont Station", "21A", "0.5", False),
    ("22.4 to 22.75", "MT2", "Alongside MT2 elevated track through \"F\" Street (off road)", "22A", "0.4", False),
    ("25.37 to 25.47", "MT1", "Fenced area south of Redwood City Station by signal house", "25A", "0.25", False),
    ("26.2 to 26.4", "YARD", "ALL the Redwood Storage Yards including the South Leg of WYE, New switch station", "26A", "3", False),
    ("28.24 to 28.45", "MT2", "Encinal to Genwood either off road or long spray from hyrail truck", "28A", "0.3", True),
    ("31.7 to 32.1", "MT2", "From Cal Ave Station south to Cal Ave set-out track (off road)", "32A", "1.25", False),
    ("32.15 to 32.86", "MT2", "From Matadero Creek to East Meadows long spray from hyrail truck", "32A", "0.5", True),
    ("32.86 to 33.42", "MT1", "From East Meadows to Adobe Creek long spray if possible from hyrail truck", "33A", "0.5", True),
    ("33.6 to 33.7", "MT2", "From South limits CP Mayfield to vehicle gate at 33.7 long spray from truck", "33A", "0.5", True),
    ("35.6 to 36.0", "MT2", "From Shorline Overpass to Castro Ave-off road", "35A to 36A", "0.5", True),
    ("34.9 to 35.1", "MT1", "Off road from Rengstorff to Permanente Creek", "34A to 35A", "0.25", False),
    ("35.18 to 35.8", "MT1", "Along the spur track at Mt. View, access road behind green fence", "35A", "4.25", False),
    ("37.1 to 37.8", "MT1", "Off road- Enter from Central Expressway at Bernardo north to 37.1 south to Mary Ave", "37A", "2", True),
    ("38.1 to 38.8", "MT1", "Off road-Behind Sunnyvale Station platform. Long spray the rest to Mary Ave", "38A", "2.2", True),
    ("40.8 to 41.25", "MT4", "From Calstone Spur heading south to Calabaza Creek-long spray from hyrail truck", "40A to 41A", "2.75", True),
    ("41.3 to 41.9", "MT3", "From Butterhouse Lead to south of Bowers Overpass (off road)", "41A", "2.75", True),
    ("41.3 to 41.55", "MT4", "Field side of MT4 to Bowers Ave", "41A", "3.4", True),
    ("41.5 to 42.21", "MT2", "Bowers Ave to San Tomas Aquino Creek (off road)", "41A to 42A", "3", True),
    ("42.24 to 43.5", "MT2", "From San Tomas Aquino Creek south to Layfayette Overpass", "42A to 43A", "4.1", True),
    ("43.6 to 44.1", "MT2/MT3", "From Layfayette Overpass to Santa Clara station", "43A to 44A", "2.3", True),
    ("44.4 to 44.9", "Drill Track", "From Santa Clara Drill track to end of Set-out track along fence/block wall (off road)", "44A to 45A", "2.3", True),
    ("45.18 to 45.5", "Drill Track", "From College Park Station to 880 Overpass along fence (off road)", "45A", "1.3", False),
    ("45.24", "TPS-2", "Spray Traction Power Substation area", "45A", "0.5", False),
    ("45.65", "MT1", "Gate to get into CP Stockton MT1 side", "45A", "0.2", False),
    ("47.84 to 47.85", "MT2", "North of San Carlos overpass", "47A", "0.5", False),
    ("48.0 to 48.1", "MT1", "Just north of Auzerais Ave", "48A", "0.5", False),
    ("48.2 to 48.26", "MT2", "Just south of Virginia Ave road x-ing", "48A", "0.5", False),
    ("48.75 to 49.18", "MT1", "From Alma Ave to Ace Track vehicle gate", "48A", "0.5", False),
    ("48.99", "PS7", "Spray paralleling station 7", "48A", "0.5", False),
    ("48.9 to 49.18", "ACE track 4", "During hyrail trip on MT2-spray field side of Ace Track 4", "48A to 49A", "0.5", True),
    ("49.8 to 50.94", "MT2", "Curtner Overpass to end of line-long spray from hyrail truck", "50A", "1.72", False),
]

DOCS = [
    ("Alligare Promenade SC Herbicide_SDS-v1.0(191002).pdf", "Safety data sheet", "Promenade SC Herbicide (Alligare), EPA Reg. No. 81927-78"),
    ("Credit 5.4 Extra_SDS(190219).pdf", "Safety data sheet", "Credit 5.4 Extra Non-Selective Herbicide (Nufarm), EPA Reg. No. 71368-126, glyphosate"),
    ("Esplanade 200SC_SDS-v 3.0(200504).pdf", "Safety data sheet", "Esplanade 200 SC (Bayer), EPA Reg. No. 432-1516"),
    ("Milestone_SDS(190829).pdf", "Safety data sheet", "Milestone Herbicide (Dow AgroSciences), aminopyralid"),
    ("Novita MSO XTRA SDS(171102).pdf", "Safety data sheet", "Novita MSO XTRA, methylated seed oil / surfactant adjuvant"),
    ("Oust XP Herbicide_SDS-v2.1(180220).pdf", "Safety data sheet", "Oust XP Herbicide (Bayer), EPA Reg. No. 432-1552, sulfometuron-methyl"),
    ("Weed sprayer FY 27 FY 28 fixed.docx", "Off-road access locations table for the weed sprayer, FY27-FY28", "45 rows, image-only table"),
]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--out", default=os.path.join(root, "data", "incoming", "2026-12", "caltrain"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    # check the docx really holds only a picture
    dx = os.path.join(a.raw, "Weed sprayer FY 27 FY 28 fixed.docx")
    with zipfile.ZipFile(dx) as z:
        media = [n for n in z.namelist() if n.startswith("word/media/")]
    out = []
    for i, (mp, tr, desc, pg, ac, sh) in enumerate(ROWS, 1):
        parts = mp.split(" to ")
        out.append(dict(row=i, milepost_start=parts[0], milepost_end=parts[-1], tracks=tr, description=desc,
                        map_page=pg, approx_acres=ac, shaded_hyrail_long_spray="yes" if sh else "no",
                        record_type="planned/accessible spray location (not an application record)", lat="", lon=""))
    with open(os.path.join(a.out, "caltrain-weed-sprayer-off-road-access-locations.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(out)
    docs = []
    for fn, role, detail in DOCS:
        p = os.path.join(a.raw, fn)
        docs.append(dict(file=fn, role=role, detail=detail, sha256=sha(p) if os.path.exists(p) else "", committed="no (raw file held outside git)"))
    with open(os.path.join(a.out, "caltrain-release-documents.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(docs[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(docs)
    summ = dict(files=len(DOCS), sds=6, location_rows=len(out), shaded_rows=sum(1 for r in out if r["shaded_hyrail_long_spray"] == "yes"),
                approx_acres_sum=round(sum(float(r["approx_acres"]) for r in out), 2),
                docx_media=media, loaded_rows=0)
    json.dump(summ, open(os.path.join(a.out, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))

if __name__ == "__main__":
    main()
