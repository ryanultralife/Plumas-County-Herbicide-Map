#!/usr/bin/env python3
"""Stanislaus County Public Works, PRA 2026-0059: 84-page scanned (image-only) release.

The release is one scanned PDF with no text layer:
  p.1      2025 pre-emergent spray road list (15 roads, 181 acres)
  pp.2-3   county pond and drainage easement location lists (addresses withheld, see README)
  pp.4-54  printed non-agricultural monthly summary pesticide use reports, Jan 2020 - Mar 2024
           (p.23 is a duplicate scan of p.22; pp.14 and 49 are reports with no product lines)
  pp.55-84 CalAgPermits monthly summary screens, Apr 2024 - Nov 2026

Because the source is a scan, the rows below are a reviewed transcription: every page was rendered,
table cells were cropped and read with tesseract, and every number was checked against the page image
(contact sheets of the cropped cells) and, for Jan 2020 - Dec 2025, against CDPR PUR rows for permit
5005528. The script verifies the source PDF's sha256 against the committed manifest, then writes the
outputs deterministically (no OCR at run time), so reruns are byte-identical.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_stanislaus_pw.py <path to "Responsive Records - PRA 2026-0059.pdf">
"""
import csv, hashlib, io, json, os, sys
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stanislaus-pw")
MANIFEST = os.path.join(OUT, "stanislaus-pw-file-manifest.csv")
SRC_NAME = "Responsive Records - PRA 2026-0059.pdf"
OPERATOR = "STANISLAUS CO. PUBLIC WORKS"
PERMIT = "5005528"
NOT_LOADED = "not loaded"

REG = {
    "R-11 SPREADER-ACTIVATOR": "2935-50142-AA",
    "IN-PLACE": "2935-50169-AA",
    "GARLON 4ULTRA": "62719-527-AA",
    "CLEANTRAXX": "62719-702-AA",
    "ACCORD XRT": "62719-517-ZC",
    "ESPLANADE 200 SC": "432-1516-ZA",
    "MILESTONE VM PLUS": "62719-572-AA",
    "ROUNDUP PROMAX HERBICIDE": "524-579-ZA",
    "RAINIER-EA": "2935-50200-AA",
    "VAQUERO": "2935-559-AA",
    "ROUNDUP CUSTOM FOR AQUATIC & TERRESTRIAL USE": "524-343-ZI",
    "RODENT BAIT DIPHACINONE TREATED GRAIN (0.005%)": "10965-50001-ZA",
}

# Printed monthly summary reports, pp.4-54.
# (page, month, year, total_applications or None, [(line, product, n_appl, qty, unit), ...], note)
PRINTED = [
    (4, 1, 2020, 11, [(1,"R-11 SPREADER-ACTIVATOR",2,5,"GA"),(2,"IN-PLACE",2,5,"GA"),(3,"GARLON 4ULTRA",1,2.5,"GA"),(4,"CLEANTRAXX",2,5,"GA"),(5,"ACCORD XRT",3,95,"GA"),(6,"ESPLANADE 200 SC",1,2.5,"GA")], ""),
    (5, 2, 2020, 14, [(1,"ACCORD XRT",7,192.5,"GA"),(2,"R-11 SPREADER-ACTIVATOR",1,2.5,"GA"),(3,"IN-PLACE",1,2.5,"GA"),(4,"GARLON 4ULTRA",2,5,"GA"),(5,"MILESTONE VM PLUS",3,7.5,"GA")], ""),
    (6, 3, 2020, 7, [(1,"ACCORD XRT",4,205,"GA"),(2,"GARLON 4ULTRA",2,5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (7, 4, 2020, 8, [(1,"ACCORD XRT",6,173.5,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (8, 5, 2020, 12, [(1,"ACCORD XRT",5,123,"GA"),(2,"IN-PLACE",2,72,"OZ"),(3,"GARLON 4ULTRA",4,5.375,"GA"),(4,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (9, 6, 2020, 5, [(1,"ACCORD XRT",4,142.5,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA")], ""),
    (10, 7, 2020, 4, [(1,"ACCORD XRT",4,110,"GA")], ""),
    (11, 8, 2020, 4, [(1,"ACCORD XRT",2,10,"GA"),(2,"GARLON 4ULTRA",2,2.5,"GA")], ""),
    (12, 9, 2020, 3, [(1,"ACCORD XRT",3,5,"GA")], ""),
    (13, 10, 2020, 2, [(1,"ACCORD XRT",2,5,"GA")], ""),
    (14, 11, 2020, None, [], "report table has no product lines and Total Applications is blank"),
    (15, 12, 2020, 5, [(1,"IN-PLACE",2,2.5,"GA"),(2,"CLEANTRAXX",1,5,"GA"),(3,"ESPLANADE 200 SC",1,2.5,"GA"),(4,"R-11 SPREADER-ACTIVATOR",1,2.5,"GA")], ""),
    (16, 1, 2021, 10, [(1,"ACCORD XRT",2,15,"GA"),(2,"IN-PLACE",2,2.5,"GA"),(3,"GARLON 4ULTRA",1,2.5,"GA"),(4,"CLEANTRAXX",3,5,"GA"),(5,"MILESTONE VM PLUS",2,5,"GA")], ""),
    (17, 2, 2021, 2, [(1,"GARLON 4ULTRA",1,2.5,"GA"),(2,"ACCORD XRT",1,10,"GA")], ""),
    (18, 3, 2021, 19, [(1,"ACCORD XRT",7,144.5,"GA"),(2,"GARLON 4ULTRA",3,7.5,"GA"),(3,"MILESTONE VM PLUS",2,5.2,"GA"),(4,"IN-PLACE",7,10,"GA")], ""),
    (19, 4, 2021, 10, [(1,"ACCORD XRT",5,127.5,"GA"),(2,"GARLON 4ULTRA",3,7.5,"GA"),(3,"MILESTONE VM PLUS",2,5,"GA")], ""),
    (20, 5, 2021, 6, [(1,"ACCORD XRT",3,57.5,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA"),(3,"MILESTONE VM PLUS",2,5,"GA")], ""),
    (21, 6, 2021, 6, [(1,"ACCORD XRT",2,20,"GA"),(2,"GARLON 4ULTRA",3,7.5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (22, 7, 2021, 8, [(1,"ACCORD XRT",5,25,"GA"),(2,"GARLON 4ULTRA",2,5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (23, 7, 2021, 8, [(1,"ACCORD XRT",5,25,"GA"),(2,"GARLON 4ULTRA",2,5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], "duplicate scan of p.22 (same document number and report timestamp); excluded from the combined monthly file"),
    (24, 8, 2021, 2, [(1,"GARLON 4ULTRA",2,2.5,"GA")], ""),
    (25, 9, 2021, 1, [(1,"ACCORD XRT",1,2.5,"GA")], ""),
    (26, 10, 2021, 4, [(1,"ACCORD XRT",2,42.5,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (27, 11, 2021, 6, [(1,"ACCORD XRT",3,17.5,"GA"),(2,"CLEANTRAXX",2,5,"GA"),(3,"ESPLANADE 200 SC",1,2.5,"GA")], ""),
    (28, 12, 2021, 12, [(1,"ACCORD XRT",7,65,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA"),(3,"CLEANTRAXX",2,5,"GA"),(4,"MILESTONE VM PLUS",2,2.5,"GA")], ""),
    (29, 1, 2022, 17, [(1,"ACCORD XRT",13,105,"GA"),(2,"CLEANTRAXX",3,7.5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (30, 2, 2022, 10, [(1,"ACCORD XRT",6,127.5,"GA"),(2,"GARLON 4ULTRA",2,10,"GA"),(3,"MILESTONE VM PLUS",2,5,"GA")], ""),
    (31, 3, 2022, 9, [(1,"ACCORD XRT",6,90,"GA"),(2,"GARLON 4ULTRA",2,5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (32, 4, 2022, 12, [(1,"ACCORD XRT",6,40,"GA"),(2,"GARLON 4ULTRA",4,10,"GA"),(3,"MILESTONE VM PLUS",1,5,"GA"),(4,"RAINIER-EA",1,2.5,"GA")], ""),
    (33, 5, 2022, 3, [(1,"ACCORD XRT",5,37.5,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA")], "line application counts sum to 6, header Total Applications is 3 (as printed)"),
    (34, 6, 2022, 10, [(1,"ACCORD XRT",8,60,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (35, 7, 2022, 14, [(1,"ACCORD XRT",11,72.5,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA"),(3,"MILESTONE VM PLUS",2,5,"GA")], ""),
    (36, 8, 2022, 8, [(1,"ACCORD XRT",7,22.5,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA")], ""),
    (37, 9, 2022, 10, [(1,"ACCORD XRT",5,25,"GA"),(2,"IN-PLACE",5,2.5,"GA")], ""),
    (38, 10, 2022, 7, [(1,"ACCORD XRT",6,15,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA")], ""),
    (39, 11, 2022, 1, [(1,"ACCORD XRT",1,15,"GA")], ""),
    (40, 12, 2022, 7, [(1,"ACCORD XRT",5,15,"GA"),(2,"CLEANTRAXX",1,2.5,"GA"),(3,"ESPLANADE 200 SC",1,2.5,"GA")], ""),
    (41, 2, 2023, 9, [(1,"ACCORD XRT",5,60,"GA"),(2,"GARLON 4ULTRA",2,5,"GA"),(3,"CLEANTRAXX",1,2.5,"GA"),(4,"MILESTONE VM PLUS",1,2.5,"GA")], "no January 2023 report in the release"),
    (42, 3, 2023, 1, [(1,"ACCORD XRT",1,5,"GA")], ""),
    (43, 4, 2023, 13, [(1,"ACCORD XRT",10,242.5,"GA"),(2,"GARLON 4ULTRA",2,5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (44, 5, 2023, 8, [(1,"ACCORD XRT",5,20,"GA"),(2,"IN-PLACE",1,2.5,"GA"),(3,"GARLON 4ULTRA",1,2.5,"GA"),(4,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (45, 6, 2023, 5, [(1,"ACCORD XRT",5,120,"GA")], ""),
    (46, 7, 2023, 7, [(1,"ACCORD XRT",5,10,"GA"),(2,"IN-PLACE",1,2.5,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (47, 8, 2023, 17, [(1,"ACCORD XRT",14,35,"GA"),(2,"GARLON 4ULTRA",2,10,"GA"),(3,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (48, 9, 2023, 11, [(1,"ACCORD XRT",8,20,"GA"),(2,"IN-PLACE",1,2.5,"GA"),(3,"GARLON 4ULTRA",1,1,"GA"),(4,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (49, 10, 2023, None, [], "report table has no product lines and Total Applications is blank"),
    (50, 11, 2023, 13, [(1,"ACCORD XRT",10,160.5,"GA"),(2,"GARLON 4ULTRA",1,1.5,"GA"),(3,"CLEANTRAXX",1,2.5,"GA"),(4,"MILESTONE VM PLUS",1,2.5,"GA")], ""),
    (51, 12, 2023, 5, [(1,"ACCORD XRT",5,156,"GA")], ""),
    (52, 1, 2024, 21, [(1,"ROUNDUP PROMAX HERBICIDE",15,98,"GA"),(2,"GARLON 4ULTRA",1,2.5,"GA"),(3,"CLEANTRAXX",3,10,"GA"),(4,"ESPLANADE 200 SC",2,2.5,"GA")], ""),
    (53, 2, 2024, 22, [(1,"ROUNDUP PROMAX HERBICIDE",13,138,"GA"),(2,"IN-PLACE",2,5,"GA"),(3,"GARLON 4ULTRA",1,2.5,"GA"),(4,"CLEANTRAXX",3,7.5,"GA"),(5,"MILESTONE VM PLUS",1,2.5,"GA"),(6,"RAINIER-EA",2,12.5,"GA")], ""),
    (54, 3, 2024, 18, [(1,"ROUNDUP PROMAX HERBICIDE",8,67.5,"GA"),(2,"IN-PLACE",2,7.5,"GA"),(3,"GARLON 4ULTRA",3,7.5,"GA"),(4,"CLEANTRAXX",2,10,"GA"),(5,"ESPLANADE 200 SC",1,2.5,"GA"),(6,"MILESTONE VM PLUS",1,2.5,"GA"),(7,"RAINIER-EA",1,2.5,"GA")], ""),
]

# CalAgPermits monthly summary screens, pp.55-84.
# (page, month, year, total_applications, [(row order on screen, product, n_appl, qty, unit), ...])
G = "Gallon"; LB = "Pounds"
RB = "RODENT BAIT DIPHACINONE TREATED GRAIN (0.005%)"
RC = "ROUNDUP CUSTOM FOR AQUATIC & TERRESTRIAL USE"
RP = "ROUNDUP PROMAX HERBICIDE"
CALAG = [
    (55, 4, 2024, 14, [(1,"MILESTONE VM PLUS",2,5,G),(2,RP,9,30,G),(3,"ACCORD XRT",3,95,G)]),
    (56, 5, 2024, 22, [(1,"RAINIER-EA",9,17.5,G),(2,"VAQUERO",2,12.5,G),(3,"MILESTONE VM PLUS",1,2.5,G),(4,"GARLON 4ULTRA",1,2.5,G),(5,RP,9,163.5,G)]),
    (57, 7, 2024, 11, [(1,"MILESTONE VM PLUS",1,2.5,G),(2,"GARLON 4ULTRA",1,2.5,G),(3,RP,9,70,G)]),
    (58, 8, 2024, 13, [(1,"MILESTONE VM PLUS",1,2.5,G),(2,RP,6,15,G),(3,"IN-PLACE",6,2.5,G)]),
    (59, 10, 2024, 40, [(1,"MILESTONE VM PLUS",2,2.5,G),(2,"GARLON 4ULTRA",2,5,G),(3,RP,18,141.5,G),(4,"IN-PLACE",18,2.5,G)]),
    (60, 11, 2024, 16, [(1,"CLEANTRAXX",2,5,G),(2,"MILESTONE VM PLUS",1,2.5,G),(3,"GARLON 4ULTRA",1,2.5,G),(4,RP,10,32.5,G),(5,"IN-PLACE",2,5,G)]),
    (61, 12, 2024, 30, [(1,"MILESTONE VM PLUS",1,2.5,G),(2,"ESPLANADE 200 SC",1,2.5,G),(3,"CLEANTRAXX",3,7.5,G),(4,"GARLON 4ULTRA",1,2.5,G),(5,RP,12,28,G),(6,"IN-PLACE",12,7.5,G)]),
    (62, 1, 2025, 24, [(1,"RAINIER-EA",1,7.5,G),(2,"ESPLANADE 200 SC",1,2.5,G),(3,"CLEANTRAXX",5,12.5,G),(4,RP,15,50,G),(5,"IN-PLACE",2,5,G)]),
    (63, 2, 2025, 15, [(1,"RAINIER-EA",3,2.5,G),(2,"ESPLANADE 200 SC",3,2.5,G),(3,"CLEANTRAXX",3,5,G),(4,RP,3,15,G),(5,"IN-PLACE",3,2.5,G)]),
    (64, 3, 2025, 44, [(1,"RAINIER-EA",11,2.5,G),(2,"GARLON 4ULTRA",11,2.5,G),(3,RP,11,93.5,G),(4,"IN-PLACE",11,2.5,G)]),
    (65, 4, 2025, 35, [(1,"RAINIER-EA",7,2.5,G),(2,"MILESTONE VM PLUS",7,2.5,G),(3,"ESPLANADE 200 SC",7,2.5,G),(4,"IN-PLACE",7,2.5,G),(5,RP,7,107.5,G)]),
    (66, 5, 2025, 24, [(1,"GARLON 4ULTRA",8,2.5,G),(2,"IN-PLACE",8,2.5,G),(3,RP,8,20,G)]),
    (67, 6, 2025, 10, [(1,"IN-PLACE",5,2.5,G),(2,RP,5,12.5,G)]),
    (68, 7, 2025, 110, [(1,"GARLON 4ULTRA",22,12.5,G),(2,"RAINIER-EA",22,10,G),(3,"MILESTONE VM PLUS",22,7.5,G),(4,"IN-PLACE",22,10,G),(5,RP,22,124.5,G)]),
    (69, 8, 2025, 16, [(1,"IN-PLACE",7,2.5,G),(2,"GARLON 4ULTRA",1,2.5,G),(3,"RAINIER-EA",1,2.5,G),(4,RP,7,22.5,G)]),
    (70, 9, 2025, 37, [(1,RC,1,2.5,G),(2,"MILESTONE VM PLUS",9,2.5,G),(3,"GARLON 4ULTRA",9,2.5,G),(4,"IN-PLACE",9,2.5,G),(5,RP,9,40,G)]),
    (71, 10, 2025, 102, [(1,"RAINIER-EA",17,5,G),(2,"MILESTONE VM PLUS",17,5,G),(3,"CLEANTRAXX",17,2.5,G),(4,"GARLON 4ULTRA",17,2.5,G),(5,"IN-PLACE",17,5,G),(6,RP,17,143,G)]),
    (72, 11, 2025, 43, [(1,"RAINIER-EA",8,15,G),(2,"ESPLANADE 200 SC",8,15,G),(3,"CLEANTRAXX",8,30,G),(4,"GARLON 4ULTRA",2,5,G),(5,"IN-PLACE",8,7.5,G),(6,RP,8,55,G),(7,RB,1,40,LB)]),
    (73, 12, 2025, 66, [(1,"RAINIER-EA",11,7.5,G),(2,"MILESTONE VM PLUS",11,2.5,G),(3,"CLEANTRAXX",11,7.5,G),(4,"GARLON 4ULTRA",11,2.5,G),(5,"IN-PLACE",11,5,G),(6,RP,11,47.5,G)]),
    (74, 1, 2026, 67, [(1,RB,1,7,LB),(2,"MILESTONE VM PLUS",11,2.5,G),(3,"ESPLANADE 200 SC",11,2.5,G),(4,"CLEANTRAXX",11,5,G),(5,"GARLON 4ULTRA",11,5,G),(6,"IN-PLACE",11,5,G),(7,RP,11,65,G)]),
    (75, 2, 2026, 26, [(1,RB,1,10,LB),(2,"MILESTONE VM PLUS",5,2.5,G),(3,"RAINIER-EA",5,2.5,G),(4,"GARLON 4ULTRA",5,2.5,G),(5,"IN-PLACE",5,2.5,G),(6,RP,5,17.5,G)]),
    (76, 3, 2026, 25, [(1,RB,1,2,LB),(2,"MILESTONE VM PLUS",8,2.5,G),(3,"GARLON 4ULTRA",8,5,G),(4,RP,8,97.5,G)]),
    (77, 4, 2026, 52, [(1,"MILESTONE VM PLUS",13,2.5,G),(2,"RAINIER-EA",13,5,G),(3,"IN-PLACE",13,5,G),(4,RP,13,32.5,G)]),
    (78, 5, 2026, 52, [(1,"RAINIER-EA",13,2.5,G),(2,"GARLON 4ULTRA",13,5,G),(3,"IN-PLACE",13,2.5,G),(4,RP,13,116,G)]),
    (79, 6, 2026, 25, [(1,RB,1,10,LB),(2,"RAINIER-EA",8,2.5,G),(3,"IN-PLACE",8,2.5,G),(4,RP,8,55,G)]),
    (80, 7, 2026, 47, [(1,"MILESTONE VM PLUS",2,5,G),(2,"RAINIER-EA",3,7.5,G),(3,"GARLON 4ULTRA",4,10,G),(4,"IN-PLACE",19,7.5,G),(5,RP,19,172.5,G)]),
    (81, 8, 2026, 56, [(1,"MILESTONE VM PLUS",11,5,G),(2,RC,1,2.5,G),(3,"RAINIER-EA",11,5,G),(4,"GARLON 4ULTRA",11,5,G),(5,"IN-PLACE",11,5,G),(6,RP,11,40,G)]),
    (82, 9, 2026, 55, [(1,"MILESTONE VM PLUS",11,2.5,G),(2,"RAINIER-EA",11,2.5,G),(3,"GARLON 4ULTRA",11,5,G),(4,"IN-PLACE",11,2.5,G),(5,RP,11,49.5,G)]),
    (83, 10, 2026, 36, [(1,"MILESTONE VM PLUS",9,2.5,G),(2,"RAINIER-EA",9,5,G),(3,"IN-PLACE",9,5,G),(4,RP,9,25,G)]),
    (84, 11, 2026, 20, [(1,"MILESTONE VM PLUS",4,2.5,G),(2,"RAINIER-EA",4,2.5,G),(3,"GARLON 4ULTRA",4,2.5,G),(4,"IN-PLACE",4,2.5,G),(5,RP,4,17.5,G)]),
]

# p.1: 2025 pre-emergent spray road list. (item, road as written, acres)
ROADS = [
    (1, "Del Puerto Canyon", 20), (2, "Diablo", 13), (3, "Oak Flat", 5), (4, "26 Mile", 16),
    (5, "Milton", 18), (6, "Sonora", 20), (7, "Santa Fe w/s", 12), (8, "J 59", 14),
    (9, "Crabtree", 14), (10, "Wilms", 14), (11, "Warnerville", 7), (12, "Westmain", 10),
    (13, "Claribel", 10), (14, "Golden state", 5), (15, "Paulson rd", 3),
]

# pp.2-3 pond and drainage easement lists. Street addresses (house numbers and address-bearing
# location descriptions) are withheld. Kept: community, pond id, road names, cross street,
# assessor parcel number(s), CSA#, pump, zone, and the list section.
# (page, community, section, pond_id, road_as_written_without_house_number, cross_street, parcel, csa, pump, zone, withheld)
PONDS = [
    (2,"Ceres","ponds","C-1","Pecos Ct","Pecos Ave","38017040","","Y",""),
    (2,"Ceres","ponds","C-2","Solar Ave","Orbit Ln","39035041","","N",""),
    (2,"Ceres","ponds","C-3","Orlando Dr","Wesley Dr","3935024","","N",""),
    (2,"Denair","ponds","D-1","Corona Way","Mill St","24021034","","N","2"),
    (2,"Denair","ponds","D-2","Chalmer Way","Katella Dr","24020015","","N","2"),
    (2,"Denair","ponds","D-3","Brandi Way","N Gratton Rd","24016027","","N","2"),
    (2,"Denair","ponds","D-4","Arden Ct","Greenview Dr","24014031","","N","2"),
    (2,"Denair","ponds","D-5","Windgate Dr","N. Sperry Rd","24014066","","N","2"),
    (2,"Denair","ponds","D-6","Merced Ave","Hawthorne St","24028036","","N","2"),
    (2,"Denair","ponds","D-7","Romie Way","Walton St","24055043","","N","2"),
    (2,"Denair","ponds","","McCauly Ave","Salluce Dr","24058072","19","Y","2"),
    (2,"Denair","ponds","","John Michael Ln","Jeffery Ct","24036017","19","Y","2"),
    (2,"Denair","drainage easements","","Little Bob Ct","","","","",""),
    (2,"Denair","drainage easements","","Kristi Drive","","","","",""),
    (2,"Del Rio","ponds","M-6","Hillcrest Dr","Avenida Del Rio","4088004","","N",""),
    (2,"Del Rio","ponds","M-7","Sherry Ct","Sherry Ln","4085049","","N",""),
    (2,"Del Rio","ponds","M-8","Country Club Dr","Avenida Del Rio","4007029","","N",""),
    (2,"Del Rio","ponds","M-5","Hartley Dr","Walnut Woods Dr","4004058","","N",""),
    (2,"Del Rio","ponds","M-11","Hartley Dr","Grove Pointe Way","4087012","","N",""),
    (2,"Empire","ponds","E-1","Cameron Way","Estates Dr","9039001","","N",""),
    (2,"Empire","ponds","E-2","Ravenna Way","Estates Dr","9037025","","N",""),
    (2,"Empire","ponds","E-3","Estates Dr","Church St","9041049","","N",""),
    (2,"Empire","ponds","E-4","Mary Lou Dr","Frona Dr","9041049","8","N",""),
    (2,"Empire","ponds","","South Ave","S. Abbie St","9021015","","Y",""),
    (2,"Grayson","ponds","G-1","Stakes St","Hito Dr","16041001","","Y",""),
    (2,"Keyes","ponds","K-1","Starlite Dr","Rhode Rd","41062008","5","N",""),
    (2,"Keyes","ponds","K-3","Sunset Terrace","Greendale Dr","45064043","27","N",""),
    (2,"Keyes","ponds","","10th St","Lucinda Ave","45021037","27","Y",""),
    (2,"Keyes","ponds","","Anna St","10th St","45021038","27","Y",""),
    (2,"Keyes","ponds","","Cora Way","No Name Yet","45076004","27","N",""),
    (2,"Keyes","ponds","","Washington Rd","Nunes Rd","","","",""),
    (2,"Keyes","drainage easements","","Keyes Rd at Jessup","","","","",""),
    (2,"Keyes","drainage easements","","Tenth St at N Oora","","","","",""),
    (2,"Modesto","ponds","M-1","Souza Ave","Montague Ave","38011055","9","N",""),
    (2,"Modesto","ponds","M-2","Auto Center Ct","McHenry Ave","82009026","7","Y",""),
    (2,"Modesto","ponds","M-3","Farrar Ave","Mariposa Rd","36008025","","N",""),
    (2,"Modesto","ponds","M-4","Parklawn Ave","Pearson Ave","86008001","","N",""),
    (2,"Modesto","ponds","M-9","Galaxy Way","Stratos Way","46011011","","N",""),
    (3,"Modesto","ponds","M-10","Wells Ave","McHenry Ave","46009001","","Y",""),
    (3,"Modesto","ponds","M-12","Pentacost Dr","Charity Way","4065030","","N",""),
    (3,"Modesto","ponds","M-13","North Star Way","Spyres Way","46004041","20","N",""),
    (3,"Modesto","drainage easements","","Morgan Rd/Hatch Rd","","","","",""),
    (3,"Modesto","drainage easements","","Emerald Rd Woodland Rd","","","","",""),
    (3,"Modesto","drainage easements","","Woodland Ave Devon","","","","",""),
    (3,"Oakdale","ponds","O-1","Mountain Oak Rd","Orange Blossom Rd","010034029 & 010034028","","N",""),
    (3,"Oakdale","ponds","O-2","St Andrews Dr","Atlas Rd","010046013 & 010064003","","N",""),
    (3,"Oakdale","ponds","O-3","Rio Casa Dr","Rio Sombra","10044015","","N",""),
    (3,"Oakdale","ponds","O-4","Rio Sombra Dr","Morris Hunter Dr","10050017","","N",""),
    (3,"Oakdale","ponds","O-5","Ranchwood Ct","Wild Oak Dr","10055007","","N",""),
    (3,"Oakdale","ponds","O-6","Country Oak Ct","Orange Blossom Rd","10063001","","N",""),
    (3,"Oakdale","ponds","O-7","Wild Oak Dr","Demegasso Dr","100680071","16","Y",""),
    (3,"Oakdale","ponds","O-8","Atlas Rd","HWY 108/120","10032085","18","N",""),
    (3,"Oakdale","ponds","O-9","Sommer Pl","Rio Sombra","010033042 & 010033026","","N",""),
    (3,"Oakdale","ponds","O-10","Hidden Glen Ct","Wamble Rd","10066006","","N",""),
    (3,"Oakdale","drainage easements","","North Hills Ct","E/Oak View Dr","006-081-061","","",""),
    (3,"Oakdale","drainage easements","","Stanislaus River Dr","N/Lancaster","","","",""),
    (3,"Oakdale","drainage easements","","Gilbert Rd","E/28 Mile Rd","","","",""),
    (3,"Oakdale","drainage easements","","Richardson Rd","Peach Blossom Estates","","","",""),
    (3,"Salida","ponds","S-1","Greenleaf Ct","Sisk Rd","135030008","4","N",""),
    (3,"Salida","ponds","S-2","Durley Dr","Wessex Ln","136020030","4","N",""),
    (3,"Salida","ponds","S-3","Alyssa Ave","Creekpaum Dr","135003027-28-29","4","N",""),
    (3,"Salida","ponds","S-4","Zinfandel Dr","Escamillia","135004021","4","N",""),
    (3,"Salida","ponds","S-5","Zinfandel Dr","Parks Ave","135005023","4","N",""),
    (3,"Salida","ponds","S-6","Stillwater Dr","Capewood Dr","135008065-66-67","4","N",""),
    (3,"Salida","ponds","S-7","Danielle Ct","Danielle Pl","135010049-50-51","4","N",""),
    (3,"Salida","ponds","S-8","Killgrew Dr","Almsbury Dr","135021018","4","N",""),
    (3,"Salida","ponds","S-9","Kiernan Ct","Kiernan Ave","136019039","4","N",""),
    (3,"Salida","ponds","S-10","Stoddard Dr","Technology Dr","135043021","4","Y",""),
    (3,"Salida","ponds","S-11","Wincanton Rd","Dunster Dr","135028001","4","N",""),
    (3,"Salida","ponds","S-12","Toomes Rd","Whitestone Way","136003001","4","N",""),
    (3,"Salida","ponds","S-13","Ciccarelli Rd","Toomes Rd","136001014","4","N",""),
    (3,"Turlock","ponds","T-1","Evelle Ln","S. Johnson Rd","43052002","","N",""),
]

UNIT_NAME = {"GA": "Gallon", "OZ": "Ounce", "Gallon": "Gallon", "Pounds": "Pounds"}


def num(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def write_csv(name, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    with open(os.path.join(OUT, name), "w", newline="") as f:
        f.write(buf.getvalue())
    return len(rows)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    with open(MANIFEST, newline="") as f:
        man = [r for r in csv.DictReader(f) if r["file"] == SRC_NAME]
    if not man:
        sys.exit("manifest has no row for the source PDF")
    got = sha256(src)
    if got != man[0]["sha256"]:
        sys.exit(f"sha256 mismatch: {got} != manifest {man[0]['sha256']}")
    os.makedirs(OUT, exist_ok=True)
    counts = OrderedDict()
    checks = OrderedDict()

    # p.1 road list
    rows = [(1, i, road, acres, "road name only (no segment limits given)", "high", NOT_LOADED) for i, road, acres in ROADS]
    counts["stanislaus-pw-2025-preemergent-roads.csv"] = write_csv(
        "stanislaus-pw-2025-preemergent-roads.csv",
        ["source_page", "item_no", "road_as_written", "acres", "location_precision", "confidence", "load_status"], rows)
    checks["road_list_acres_sum"] = sum(a for _, _, a in ROADS)

    # pp.2-3 pond / drainage easement lists (addresses withheld)
    rows = []
    for n, (pg, com, sec, pid, road, cross, parcel, csa, pump, zone) in enumerate(PONDS, 1):
        rows.append((pg, n, com, sec, pid, road, cross, parcel, csa, pump, zone,
                     "road / cross-street level; street address withheld", "high", NOT_LOADED))
    counts["stanislaus-pw-pond-drainage-locations.csv"] = write_csv(
        "stanislaus-pw-pond-drainage-locations.csv",
        ["source_page", "row_no", "community", "list_section", "pond_id", "road_name", "cross_street",
         "parcel_no", "csa_no", "pump", "zone", "location_precision", "confidence", "load_status"], rows)

    # monthly summary product lines, both formats
    hdr = ["source_page", "source_format", "report_month", "permit_no", "operator", "county", "line_no",
           "product_name", "epa_reg_no", "num_applications", "quantity_used", "quantity_units",
           "quantity_units_normalized", "commodity", "report_total_applications", "duplicate_of_page",
           "flags", "confidence", "pur_crosscheck", "load_status"]
    printed_rows, calag_rows, combined = [], [], []
    mismatch = []
    for pg, m, y, tot, lines, note in PRINTED:
        dup = "22" if pg == 23 else ""
        s = sum(l[2] for l in lines)
        flags = []
        if note:
            flags.append(note)
        if lines and tot is not None and s != tot:
            mismatch.append(pg)
        for (ln, prod, n, q, u) in lines:
            pur = "matches CDPR PUR" if y <= 2024 else ""
            r = [pg, "printed monthly summary report", f"{y}-{m:02d}", PERMIT, OPERATOR, "50 Stanislaus", ln,
                 prod, REG[prod], n, num(q), u, UNIT_NAME[u], "40 RIGHTS OF WAY", num(tot), dup,
                 "; ".join(flags), "high", pur, NOT_LOADED]
            printed_rows.append(r)
            if not dup:
                combined.append(r)
        if not lines:
            printed_rows.append([pg, "printed monthly summary report", f"{y}-{m:02d}", PERMIT, OPERATOR, "50 Stanislaus",
                                 "", "", "", "", "", "", "", "", "", "", "; ".join(flags), "high",
                                 "no CDPR PUR rows for this month", NOT_LOADED])
    for pg, m, y, tot, lines in CALAG:
        s = sum(l[2] for l in lines)
        if s != tot:
            mismatch.append(pg)
        for (ln, prod, n, q, u) in lines:
            if y <= 2024:
                pur = "matches CDPR PUR 2024"
            elif y == 2025:
                pur = "matches CDPR PUR 2025 extract"
            else:
                pur = "no PUR reference available for 2026"
            calag_rows.append([pg, "CalAgPermits monthly summary screen", f"{y}-{m:02d}", PERMIT, OPERATOR, "50 Stanislaus", ln,
                               prod, REG[prod], n, num(q), u, UNIT_NAME[u], "40-0: RIGHTS OF WAY", num(tot), "",
                               "", "high", pur, NOT_LOADED])
    combined += calag_rows
    counts["stanislaus-pw-monthly-summary-printed-2020-2024.csv"] = write_csv(
        "stanislaus-pw-monthly-summary-printed-2020-2024.csv", hdr, printed_rows)
    counts["stanislaus-pw-monthly-summary-calagpermits-2024-2026.csv"] = write_csv(
        "stanislaus-pw-monthly-summary-calagpermits-2024-2026.csv", hdr, calag_rows)
    counts["stanislaus-pw-monthly-summary-combined-2020-2026.csv"] = write_csv(
        "stanislaus-pw-monthly-summary-combined-2020-2026.csv", hdr, combined)
    checks["pages_where_line_counts_do_not_sum_to_header_total"] = mismatch

    # page inventory
    inv = [(1, "2025 pre-emergent spray road list", "15 roads, 181 acres", 15)]
    inv += [(2, "pond and drainage easement location lists", "Ceres through Modesto (part)", sum(1 for p in PONDS if p[0] == 2)),
            (3, "pond and drainage easement location lists", "Modesto (rest) through Turlock", sum(1 for p in PONDS if p[0] == 3))]
    for pg, m, y, tot, lines, note in PRINTED:
        inv.append((pg, "printed non-ag monthly summary pesticide use report",
                    f"{m}/{y}" + (f"; {note}" if note else ""), len(lines)))
    for pg, m, y, tot, lines in CALAG:
        inv.append((pg, "CalAgPermits monthly summary screen", f"{m}/{y}", len(lines)))
    counts["stanislaus-pw-page-inventory.csv"] = write_csv(
        "stanislaus-pw-page-inventory.csv",
        ["source_page", "page_type", "content", "data_rows", "load_status"],
        [list(r) + [NOT_LOADED] for r in inv])

    blank_cells = 0  # no cell was illegible after review
    summary = OrderedDict([
        ("source", OrderedDict([("file", SRC_NAME), ("sha256", got), ("sha256_matches_manifest", True),
                                ("pages", 84), ("pages_with_text_layer", 0)])),
        ("status", NOT_LOADED),
        ("page_layout_verified", OrderedDict([
            ("1", "2025 pre-emergent spray road list"),
            ("2-3", "pond and drainage easement location lists"),
            ("4-54", "printed non-agricultural monthly summary pesticide use reports, Jan 2020 - Mar 2024"),
            ("55-84", "CalAgPermits monthly summary screens, Apr 2024 - Nov 2026"),
            ("intake_note_difference", "intake listed printed reports as pp.4-55; p.55 is the first CalAgPermits screen (Apr 2024)"),
        ])),
        ("outputs", counts),
        ("checks", checks),
        ("illegible_or_blank_values", blank_cells),
        ("flagged", OrderedDict([
            ("duplicate_page", "p.23 duplicates p.22 (July 2021); kept in the printed file, excluded from the combined file"),
            ("empty_reports", "pp.14 (Nov 2020) and 49 (Oct 2023) have no product lines and a blank total"),
            ("header_total_mismatch", "p.33 line counts sum to 6 vs header 3 (kept as printed)"),
            ("missing_months", "Jan 2023 has no printed report; Jun 2024 and Sep 2024 have no CalAgPermits screen"),
        ])),
        ("overlap", OrderedDict([
            ("printed_2020_2024", "every product line matches CDPR PUR rows for permit 5005528 (product, quantity, application count, month); already in statewide PUR 2020-2024"),
            ("calagpermits_2024_2025", "every product line matches CDPR PUR 2024 / the CDPR PUR 2025 extract for permit 5005528"),
            ("calagpermits_2026", "no PUR or county open-data rows found for permit 5005528 in 2026; new months but monthly-summary grain"),
            ("printed_vs_calagpermits", "no shared months: printed ends Mar 2024, screens start Apr 2024"),
            ("stanislaus_county_open_data_2025_2026", "no rows for permit 5005528 found"),
        ])),
        ("load_recommendation", "not loadable as applications (monthly summaries, no date, site, road or location); usable as a monthly summary reference only; 2020-2025 duplicates PUR already held, so do not add to applications"),
        ("withheld", "street addresses and address-bearing location descriptions on pp.2-3; report preparer name on CalAgPermits screens; agency street address and phone printed on report headers"),
    ])
    with open(os.path.join(OUT, "normalize_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
        f.write("\n")
    print(json.dumps({"outputs": counts, "checks": checks}, indent=1))


if __name__ == "__main__":
    main()
