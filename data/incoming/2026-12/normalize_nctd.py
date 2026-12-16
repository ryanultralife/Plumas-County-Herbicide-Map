#!/usr/bin/env python3
"""North County Transit District (NCTD) PRR 2026-3267: contractor pesticide/herbicide use at NCTD sites, 2022-2026.

Input: the released folder, which holds
  * "NCTD_PESTICIDE REPORTS - CONTRACT 22053-OS_2022-2026.pdf" (141 pages). It is a contractor's
    monthly chemical usage logs for several customers. Only the rows for NCTD sites are taken:
      - typed monthly usage logs: one "Santa Fe NTCD Station" (contract code C-634, later C-681) line
        per month, read from the PDF text layer;
      - handwritten "Record of Pesticide Use" sheets for NCTD (Oct 2023, Nov 2023, Jan 2024);
      - handwritten DPR monthly summary pesticide use reports (DPR-PML-060) whose site column lists
        NCTD stations and transit centers (Jun 2023 - Nov 2026).
    The scanned sheets have no text layer, so their values are transcribed in this file and each row
    keeps its PDF page number.
  * "4. Contracts/": contract 24006 appendices.
      - Appendix G: no-spray and limited-spray zones on the Coaster corridor, by mile post;
      - Appendix H: weed spray estimated acreage by mile-post segment.
    The other contract files (the contract, amendments, option letter, appendices A-E and Appendix F,
    the approved pesticides, herbicides and adjuvants list) are not read. Appendix F is a 2015
    preliminary draft whose table cells wrap over several lines; it could not be extracted cleanly
    and is left out rather than published with mixed cells.

Outputs (data/incoming/2026-12/nctd/):
  nctd-station-use-lines-2023-2026.csv   one row per NCTD site line on the handwritten sheets and DPR reports
  nctd-santa-fe-station-log-2022-2026.csv one row per product on each Santa Fe station line of the typed logs
  nctd-appendix-g-spray-zones.csv
  nctd-appendix-h-estimated-acreage.csv
  normalize_summary.json

Units: amounts are fluid ounces of product as written (the DPR sheets circle "OZ"). Pounds of active
ingredient are not derived. Areas on the NCTD sheets are square feet although the column is headed
"Acres Treated".

Privacy: applicator names, the "report prepared by" signatures, license numbers, phone numbers and
the contractor's address are not read into any output. Document metadata is not read.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_nctd.py <raw folder>
"""
import os, sys, csv, json, re, hashlib, zipfile, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'nctd')

PDF = 'NCTD_PESTICIDE REPORTS - CONTRACT 22053-OS_2022-2026.pdf'
APPF = '4. Contracts/24006-32636-02-05-Contract EXHIBIT 1-Appendix F-NCTD Approved Pesticides, Herbicides, and Adjuvants List.pdf'
APPG = '4. Contracts/24006-32636-02-05-Contract EXHIBIT 1-Appendix G-NCTD No-Limited Spray Zones.docx'
APPH = '4. Contracts/24006-32636-02-05-Contract EXHIBIT 1-Appendix H-Weed Spray Estimated Acreage.xlsx'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ------------------------------------------------------------------ site names
# Normalized only where the alias is unambiguous; otherwise the name is kept as written.
SITE = {
    'oceanside transit center': 'Oceanside Transit Center', 'oceanside transit': 'Oceanside Transit Center',
    'oceanside transit station': 'Oceanside Transit Center', 'o.t.c.': 'Oceanside Transit Center',
    'oceanside transit / freight center': 'Oceanside Transit Center',
    'escondido transit center': 'Escondido Transit Center', 'escondido transit': 'Escondido Transit Center',
    'carlsbad village station': 'Carlsbad Village Station',
    'encinitas station': 'Encinitas Station',
    'rancho del oro station': 'Rancho del Oro Station',
    'vista civic center': 'Vista Civic Center', 'civic center vista': 'Vista Civic Center',
    'vista transit center': 'Vista Transit Center', 'vista transit': 'Vista Transit Center',
    'nordahl station': 'Nordahl Station', 'nordahl road station': 'Nordahl Station',
    'crouch station': 'Crouch Street Station', 'crouch street station': 'Crouch Street Station',
    'crouch street': 'Crouch Street Station', 'crouch st station': 'Crouch Street Station',
    'buena creek station': 'Buena Creek Station',
    'sorrento valley station': 'Sorrento Valley Station', 'sorrento valley': 'Sorrento Valley Station',
    'sorrento station': 'Sorrento Valley Station',
    'el camino station': 'El Camino Real Station', 'el camino real station': 'El Camino Real Station',
    'el camino real': 'El Camino Real Station',
    'san luis rey transit center': 'San Luis Rey Transit Center', 'san luis rey transit': 'San Luis Rey Transit Center',
    'san luis rey': 'San Luis Rey Transit Center',
    'breeze operation west': 'Breeze Operation West', 'breeze operation east': 'Breeze Operation East',
    'melrose station': 'Melrose Station',
    'solana station': 'Solana Beach Station', 'solana beach station': 'Solana Beach Station',
    'poinsettia station': 'Poinsettia Station',
    'palomar college station': 'Palomar College Station',
    'san marcos civic center': 'San Marcos Civic Center', 'cal state san marcos': 'Cal State San Marcos',
    'santa fe nctd station': 'Santa Fe Depot (NCTD)',
}


def norm_site(s):
    return SITE.get(' '.join(s.lower().split()), '')


# ------------------------------------------------------------------ handwritten NCTD sheets
# page: (year, month, total_oz_written or None, total_sqft_written or None,
#        [(site_as_written, oz, sqft, target_as_written)])
HAND = {
    26: (2023, 10, 104, 52000, [
        ('Escondido Transit', 24, 12000, 'Weeds parking lot'),
        ('Nordahl Station', 16, 8000, 'Weeds parking lot'),
        ('Vista Transit', 24, 12000, 'Weeds parking lot'),
        ('Oceanside Transit', 24, 12000, 'Weeds parking lot'),
        ('Cal State San Marcos', 8, 4000, 'Parking lot'),
        ('Administration Building', 8, 4000, 'Parking lot')]),
    29: (2023, 11, 80, 40000, [
        ('Oceanside Transit', 24, 12000, 'Weeds control'),
        ('Breeze Operation West', 16, 8000, 'Weeds control'),
        ('Administration Building', 16, 8000, 'Weeds control'),
        ('Escondido Transit', 24, 12000, 'Weeds control')]),
    34: (2024, 1, None, None, [
        ('O.T.C.', 24, 12000, 'Planters'),
        ('Vista Transit Center', 12, 6000, 'Planters'),
        ('Buena Creek Station', 8, 4000, 'Planters'),
        ('Nordahl Station', 8, 4000, 'Planters'),
        ('Civic Center Vista', 16, 8000, 'Planters')]),
}

# ------------------------------------------------------------------ handwritten DPR-PML-060 monthly summary reports
# page: (year, month, header_total_applications, [(site_as_written, oz, applications, site_treated_as_written, sqft)])
# Column B of these sheets holds the site, where the form expects the registration number.
DPR = {
    16: (2023, 6, 14, [('Oceanside transit center', 24, 3, 'Parking lot and planters', 12000),
                       ('Carlsbad Village station', 16, 2, 'Parking lot and planters', 8000),
                       ('Encinitas station', 16, 2, 'Parking lot and planters', 8000),
                       ('Rancho del Oro station', 16, 2, 'Parking lot and planters', 8000),
                       ('Vista civic center', 24, 3, 'Parking lot and planters', 12000),
                       ('Vista transit center', 16, 2, 'Parking lot and planters', 8000)]),
    19: (2023, 7, 8, [('Oceanside transit', 24, 4, 'Weeds', 16000),
                      ('Nordahl station', 8, 1, 'Weeds', 4000),
                      ('Escondido transit', 8, 2, 'Weeds', 8000),
                      ('Encinitas station', 8, 1, 'Weeds', 4000)]),
    37: (2024, 2, 14, [('O.T.C.', 32, 4, 'Weed control/landscape areas', 16000),
                       ('O.T.C.', 24, 3, 'Weed control/landscape areas', 12000),
                       ('Crouch station', 16, 2, 'Weed control/landscape areas', 8000),
                       ('Vista transit center', 24, 3, 'Weed control/landscape areas', 12000),
                       ('Buena creek station', 16, 2, 'Weed control/landscape areas', 8000)]),
    40: (2024, 3, 15, [('Oceanside transit center', 32, 4, 'Weeds control', 16000),
                       ('Crouch street station', 16, 2, 'Weeds control', 8000),
                       ('Berry creek station', 16, 2, 'Weeds control', 8000),
                       ('Carlsbad Village station', 24, 3, 'Weeds control', 12000),
                       ('Sorrento Valley station', 16, 2, 'Weeds control', 8000),
                       ('Civic Center Vista', 16, 2, 'Weeds control', 8000)]),
    43: (2024, 4, 14, [('Vista transit center', 24, 3, 'Weeds', 12000),
                       ('Carlsbad Village station', 16, 2, 'Weeds', 8000),
                       ('Nordahl station', 16, 2, 'Weeds', 8000),
                       ('Escondido transit center', 24, 3, 'Weeds', 11000),
                       ('Sorrento Valley station', 16, 2, 'Weeds', 8000),
                       ('Encinitas station', 16, 2, 'Weeds', 8000),
                       ('El Camino station', 16, 2, 'Weeds', 8000)]),
    46: (2024, 5, 17, [('Escondido transit center', 32, 4, 'Weeds control', 16000),
                       ('Carlsbad Village station', 24, 3, 'Weeds control', 12000),
                       ('Nordahl station', 24, 3, 'Weeds control', 12000),
                       ('Encinitas station', 24, 3, 'Weeds control', 12000),
                       ('Rancho del Oro station', 16, 2, 'Weeds control', 8000),
                       ('San Luis Rey transit center', 16, 2, 'Weeds control', 8000)]),
    49: (2024, 6, 17, [('Escondido transit center', 32, 4, 'Mix weeds', 16000),
                       ('Oceanside transit center', 32, 4, 'Mix weeds', 16000),
                       ('Nordahl station', 24, 3, 'Mix weeds', 12000),
                       ('Crouch street station', 16, 2, 'Mix weeds', 8000),
                       ('Buena creek station', 16, 2, 'Mix weeds', 8000),
                       ('Rancho del Oro station', 16, 2, 'Mix weeds', 8000)]),
    52: (2024, 7, 19, [('Oceanside transit station', 32, 4, 'Weeds control', 16000),
                       ('Vista transit center', 24, 3, 'Weeds control', 12000),
                       ('Nordahl road station', 24, 3, 'Weeds control', 12000),
                       ('Escondido transit center', 32, 4, 'Weeds control', 16000),
                       ('Carlsbad Village station', 24, 3, 'Weeds control', 12000),
                       ('Buena creek station', 16, 2, 'Weeds control', 8000)]),
    55: (2024, 8, 19, [('Escondido transit center', 32, 4, 'Weeds on parking lot', 16000),
                       ('Vista transit center', 24, 3, 'Weeds on the planter', 12000),
                       ('Oceanside transit center', 40, 5, 'Weeds on parking lot', 20000),
                       ('Buena creek station', 16, 2, 'Weeds on planters', 8000),
                       ('Carlsbad Village station', 24, 3, 'Weeds on the planter', 12000),
                       ('Sorrento Valley', 16, 2, 'Weeds on the planter', 8000)]),
    58: (2024, 9, 20, [('Escondido transit center', 40, 5, 'Weeds control', 20000),
                       ('Carlsbad Village station', 32, 4, 'Weeds control', 16000),
                       ('Breeze operation west', 32, 4, 'Weeds control', 16000),
                       ('Buena creek station', 16, 2, 'Weeds control', 8000),
                       ('Sorrento Valley station', 16, 2, 'Weeds control', 8000),
                       ('El Camino Real station', 24, 3, 'Weeds control', 12000)]),
    61: (2024, 10, 13, [('Escondido transit center', 24, 3, 'Weeds control', 12000),
                        ('Rancho del Oro station', 16, 2, 'Weeds control', 8000),
                        ('Crouch street station', 16, 2, 'Weeds control', 8000),
                        ('San Luis Rey transit', 16, 2, 'Weeds control', 8000),
                        ('Sorrento Valley station', 16, 2, 'Weeds control', 8000),
                        ('Vista transit center', 16, 2, 'Weeds control', 8000)]),
    65: (2024, 11, 15, [('Escondido transit center', 32, 4, 'Weeds control', 16000),
                        ('Oceanside transit center', 24, 3, 'Weeds control', 12000),
                        ('Encinitas station', 16, 2, 'Weeds control', 8000),
                        ('Buena creek station', 16, 2, 'Weeds control', 8000),
                        ('Nordahl station', 16, 2, 'Weeds control', 8000),
                        ('El Camino Real station', 16, 2, 'Weeds control', 8000)]),
    68: (2024, 12, 14, [('Escondido transit center', 32, 4, 'Weeds control', 16000),
                        ('Crouch street station', 16, 2, 'Weeds control', 8000),
                        ('Solana station', 24, 3, 'Weeds control', 12000),
                        ('Encinitas station', 24, 3, 'Weeds control', 12000),
                        ('Poinsettia station', 16, 2, 'Weeds control', 8000),
                        ('San Luis Rey transit', 16, 2, 'Weeds control', 8000)]),
    71: (2025, 3, 50, [('Escondido transit center', 128, 16, 'Weeds control', 64000),
                       ('Oceanside transit', 112, 14, 'Weeds control', 56000),
                       ('Nordahl station', 64, 8, 'Weeds control', 32000),
                       ('Crouch street', 32, 4, 'Weeds control', 16000),
                       ('Melrose station', 32, 4, 'Weeds control', 16000),
                       ('College station', 32, 4, 'Weeds control', 16000)]),
    77: (2025, 5, 30, [('Escondido transit center', 64, 8, 'Weeds control', 32000),
                       ('Oceanside transit', 48, 6, 'Weeds control', 24000),
                       ('Nordahl station', 48, 6, 'Weeds control', 24000),
                       ('Breeze operation west', 32, 4, 'Weeds control', 16000),
                       ('Breeze operation east', 16, 2, 'Weeds control', 8000),
                       ('Crouch street station', 32, 4, 'Weeds control', 16000)]),
    81: (2025, 6, 19, [('Nordahl station', 24, 3, 'Weeds control', 12000),
                       ('Escondido transit center', 40, 5, 'Weeds control parking lot', 20000),
                       ('Oceanside transit center', 40, 5, 'Weeds/parking lot', 20000),
                       ('Vista transit center', 24, 3, 'Weeds control', 12000),
                       ('Melrose station', 8, 1, 'Weeds control', 4000),
                       ('El Camino Real station', 16, 2, 'Weeds control', 8000)]),
    85: (2025, 7, 16, [('Escondido transit center', 32, 4, 'Weeds on the planters parking lot', 16000),
                       ('San Luis Rey', 16, 2, 'Weeds control', 8000),
                       ('Sprinter operations', 24, 3, 'Weeds control', 12000),
                       ('Vista transit', 24, 3, 'Weeds control', 12000),
                       ('Rancho del Oro station', 24, 2, 'Weeds control', 8000),
                       ('Melrose station', 16, 2, 'Control weeds', 8000)]),
    88: (2025, 8, 18, [('Escondido transit center', 40, 5, 'Weeds control', 20000),
                       ('Oceanside transit', 40, 5, 'Weeds control', 20000),
                       ('Sprinter station', 16, 2, 'Weeds control', 8000),
                       ('Crouch street station', 8, 1, 'Weeds control', 4000),
                       ('El Camino Real station', 16, 2, 'Weeds control', 8000),
                       ('Melrose station', 24, 3, 'Weeds control', 12000)]),
    91: (2025, 9, 17, [('Escondido transit', 32, 4, 'Weeds planters', 16000),
                       ('Oceanside transit', 32, 4, 'Planters weeds', 16000),
                       ('Carlsbad Village station', 24, 3, 'Weeds planters', 12000),
                       ('Melrose station', 16, 2, 'Weeds planters', 8000),
                       ('El Camino Real station', 16, 2, 'Weeds planters', 8000),
                       ('Sorrento station', 16, 2, 'Weeds planters', 8000)]),
    94: (2025, 10, 18, [('Escondido transit center', 32, 4, 'Weeds control', 16000),
                        ('Carlsbad Village station', 24, 3, 'Weeds control', 12000),
                        ('Oceanside transit center', 32, 4, 'Weeds control', 16000),
                        ('Crouch street station', 24, 3, 'Weeds control', 12000),
                        ('El Camino Real station', 16, 2, 'Weeds control', 8000),
                        ('Sorrento Valley station', 16, 2, 'Weeds control', 8000)]),
    97: (2025, 11, 17, [('Oceanside transit center', 32, 4, 'Weeds control', 16000),
                        ('Escondido transit center', 32, 4, 'Weeds control', 16000),
                        ('Sprinter operation', 16, 2, 'Weeds control', 8000),
                        ('Breeze operation east', 16, 2, 'Weeds control', 8000),
                        ('Crouch street station', 24, 3, 'Weeds control', 12000),
                        ('El Camino Real station', 16, 2, 'Weeds control', 8000)]),
    100: (2025, 12, 20, [('Oceanside transit center', 32, 4, 'Weeds control', 16000),
                         ('Escondido transit center', 40, 5, 'Weeds control', 20000),
                         ('Sprinter operation', 16, 2, 'Weeds control', 8000),
                         ('Vista transit', 24, 3, 'Weeds control', 12000),
                         ('Nordahl station', 24, 3, 'Weeds control', 12000),
                         ('Carlsbad Village station', 24, 3, 'Weeds control', 12000)]),
    103: (2026, 1, 18, [('Escondido transit center', 32, 4, 'Weeds control', 16000),
                        ('Oceanside transit center', 32, 4, 'Weeds control', 16000),
                        ('Nordahl station', 24, 3, 'Weeds control', 12000),
                        ('El Camino Real station', 16, 2, 'Weeds control', 8000),
                        ('Crouch street station', 24, 3, 'Weeds control', 12000),
                        ('Sprinter operation', 16, 2, 'Weeds control', 8000)]),
    106: (2026, 2, 17, [('Escondido transit center', 32, 4, 'Weeds control/planters', 16000),
                        ('Oceanside transit center', 32, 4, 'Weeds control/planters', 16000),
                        ('Coast Highway', 16, 2, 'Weeds control', 8000),
                        ('Solana Beach station', 16, 2, 'Weeds control', 8000),
                        ('Sorrento Valley station', 24, 3, 'Weeds control/planters', 12000),
                        ('El Camino Real', 16, 2, 'Weeds planters', 8000)]),
    109: (2026, 3, 19, [('Escondido transit center', 40, 5, 'Weeds control', 20000),
                        ('Oceanside transit center', 40, 5, 'Weeds control', 20000),
                        ('Nordahl station', 24, 3, 'Weeds control', 12000),
                        ('Palomar College station', 16, 2, 'Weeds control', 8000),
                        ('Crouch st station', 16, 2, 'Weeds control', 8000),
                        ('El Camino Real station', 16, 2, 'Weeds control', 8000)]),
    112: (2026, 4, 15, [('Oceanside transit center', 32, 4, 'Weeds control', 16000),
                        ('Escondido transit center', 32, 4, 'Weeds control', 16000),
                        ('Nordahl station', 16, 2, 'Weeds control', 8000),
                        ('Buena creek station', 8, 1, 'Weeds control', 4000),
                        ('Rancho del Oro station', 16, 2, 'Weeds control', 8000),
                        ('Melrose station', 16, 2, 'Weeds control', 8000)]),
    115: (2026, 5, 17, [('Oceanside transit / freight center', 32, 4, 'Weeds control', 16000),
                        ('Escondido transit center', 32, 4, 'Weeds control', 16000),
                        ('Carlsbad Village station', 24, 3, 'Weeds control', 12000),
                        ('Sprinter operation Bonsall', 16, 2, 'Weeds control', 8000),
                        ('Palomar college station', 16, 2, 'Weeds control', 8000),
                        ('Breeze operation east', 16, 2, 'Weeds control', 8000)]),
    118: (2026, 6, 17, [('Escondido transit center', 32, 4, 'Weeds control', 16000),
                        ('Oceanside transit center', 32, 4, 'Weeds control', 16000),
                        ('Breeze operation east', 16, 2, 'Weeds control', 8000),
                        ('Carlsbad Village station', 24, 3, 'Weeds control', 12000),
                        ('Crouch street station', 16, 2, 'Weeds control', 8000),
                        ('Vista transit center', 16, 2, 'Weeds control', 8000)]),
    119: (2026, 7, 16, [('Oceanside transit', 32, 4, 'Weeds on the planters', 16000),
                        ('Escondido transit center', 32, 4, 'Weeds on the planters', 16000),
                        ('Buena creek station', 16, 2, 'Weeds control', 8000),
                        ('San Marcos civic center', 16, 2, 'Weeds control', 8000),
                        ('Vista transit center', 16, 2, 'Weeds control', 8000),
                        ('Crouch street station', 16, 2, 'Weeds control', 8000)]),
    123: (2026, 8, 18, [('Oceanside transit center', 32, 4, 'Weeds on the planters', 16000),
                        ('Escondido transit center', 32, 4, 'Weeds on the planters', 16000),
                        ('Vista transit', 24, 3, 'Weeds control', 12000),
                        ('El Camino Real station', 16, 2, 'Weeds control', 8000),
                        ('Nordahl station', 24, 3, 'Weeds control', 12000),
                        ('Encinitas station', 16, 2, 'Weeds control', 8000)]),
    127: (2026, 9, 15, [('Escondido transit center', 24, 3, 'Weeds planters', 12000),
                        ('Escondido transit center', 24, 3, 'Weeds planters', 12000),
                        ('Crouch street station', 16, 2, 'Weeds planters', 8000),
                        ('Carlsbad Village station', 16, 2, 'Weeds planters', 8000),
                        ('Nordahl Road station', 24, 3, 'Planters weeds', 12000),
                        ('El Camino Real station', 16, 2, 'Weeds planters', 8000)]),
    131: (2026, 10, 16, [('Oceanside transit center', 32, 4, 'Weeds control', 16000),
                         ('Escondido transit center', 32, 4, 'Weeds control', 16000),
                         ('Breeze operation east', 16, 2, 'Weeds planters', 8000),
                         ('Crouch street station', 16, 2, 'Weeds planters', 8000),
                         ('Encinitas station', 16, 2, 'Weeds planters', 8000),
                         ('Poinsettia station', 16, 2, 'Weeds planters', 8000)]),
    139: (2026, 11, 17, [('Escondido transit', 32, 4, 'Weeds control', 16000),
                         ('Oceanside transit', 32, 4, 'Weeds control', 16000),
                         ('Crouch street', 16, 2, 'Weeds control', 8000),
                         ('Nordahl station', 24, 3, 'Weeds control', 12000),
                         ('El Camino Real', 16, 2, 'Weeds control', 8000),
                         ('Melrose station', 16, 2, 'Weeds control', 8000)]),
}

LINE_COLS = ['source_form', 'pdf_page', 'year', 'month', 'period', 'date_precision', 'product',
             'site_as_written', 'site_normalized', 'amount_oz_product', 'applications',
             'area_sqft', 'site_treated_as_written', 'report_total_applications',
             'report_applications_sum', 'flags', 'confidence']


def station_lines():
    rows, checks = [], []
    for p, (y, m, tot_oz, tot_sqft, lines) in sorted(HAND.items()):
        s_oz = sum(l[1] for l in lines)
        s_sq = sum(l[2] for l in lines)
        flags = []
        if tot_oz is not None and tot_oz != s_oz:
            flags.append('sheet total oz differs from line sum')
        if tot_sqft is not None and tot_sqft != s_sq:
            flags.append('sheet total sqft differs from line sum')
        checks.append({'page': p, 'form': 'handwritten NCTD record of pesticide use', 'period': f'{y}-{m:02d}',
                       'lines': len(lines), 'sum_oz': s_oz, 'written_total_oz': tot_oz,
                       'sum_sqft': s_sq, 'written_total_sqft': tot_sqft})
        for site, oz, sq, tgt in lines:
            rows.append({'source_form': 'handwritten NCTD record of pesticide use', 'pdf_page': p,
                         'year': y, 'month': m, 'period': f'{y}-{m:02d}', 'date_precision': 'month',
                         'product': 'Ranger Pro', 'site_as_written': site, 'site_normalized': norm_site(site),
                         'amount_oz_product': oz, 'applications': '', 'area_sqft': sq,
                         'site_treated_as_written': tgt, 'report_total_applications': '',
                         'report_applications_sum': '', 'flags': '; '.join(flags),
                         'confidence': 'medium (handwritten scan, transcribed)'})
    for p, (y, m, tot, lines) in sorted(DPR.items()):
        s_app = sum(l[2] for l in lines)
        base = []
        if s_app != tot:
            base.append(f'header total applications {tot} differs from line sum {s_app}')
        checks.append({'page': p, 'form': 'DPR-PML-060 monthly summary', 'period': f'{y}-{m:02d}',
                       'lines': len(lines), 'sum_applications': s_app, 'header_total_applications': tot,
                       'sum_oz': sum(l[1] for l in lines), 'sum_sqft': sum(l[4] for l in lines)})
        seen = collections.Counter(l[0].lower() for l in lines)
        for site, oz, apps, tgt, sq in lines:
            flags = list(base)
            if apps and oz != 8 * apps:
                flags.append('oz is not 8 per application')
            if sq != 4000 * apps:
                flags.append('sqft is not 4000 per application')
            if oz and sq and abs(sq / oz - 500) > 1:
                flags.append('sqft/oz differs from 500')
            if seen[site.lower()] > 1:
                flags.append('site listed twice on this report')
            rows.append({'source_form': 'DPR-PML-060 monthly summary (handwritten)', 'pdf_page': p,
                         'year': y, 'month': m, 'period': f'{y}-{m:02d}', 'date_precision': 'month',
                         'product': 'Ranger Pro', 'site_as_written': site, 'site_normalized': norm_site(site),
                         'amount_oz_product': oz, 'applications': apps, 'area_sqft': sq,
                         'site_treated_as_written': tgt, 'report_total_applications': tot,
                         'report_applications_sum': s_app, 'flags': '; '.join(flags),
                         'confidence': 'medium (handwritten scan, transcribed)'})
    rows.sort(key=lambda r: (r['period'], r['pdf_page']))
    return rows, checks


# ------------------------------------------------------------------ typed Santa Fe station log
# Transcribed from the text layer of the typed monthly usage logs and checked against the page images.
# One entry per Santa Fe station line: (pdf_page, report_month, report_date, site_code,
#     [(date or None, product, oz)], area_sqft, note)
# A line that lists two dates carries one amount per date, in written order; it is split by date.
SF_SITE = 'Santa Fe Depot (NCTD); listed as Santa Fe NTCD Station'
SANTA_FE = [
    (2, '2022-09', '9/30/2022', 'C-634', [('2022-09-21', 'Roundup Quick Pro', 8)], 60000, ''),
    (3, '2022-10', '10/31/2022', 'C-634', [(None, '', 0)], 60000, 'listed with 0 and no product or date (no use reported)'),
    (4, '2022-11', '11/30/2022', 'C-634', [(None, '', 0)], 60000, 'listed with 0 and no product or date (no use reported)'),
    (5, '2022-12', '12/30/2022', 'C-634', [('2022-12-21', 'Roundup Quick Pro', 2)], 60000, ''),
    (7, '2023-01', '1/31/2023', 'C-634', [('2023-01-11', 'Roundup Quick Pro', 8)], 60000, ''),
    (9, '2023-02', '2/28/2023', 'C-634', [(None, 'Roundup Quick Pro', 0)], 60000, 'listed with 0 oz and no date (no use reported)'),
    (11, '2023-03', '3/31/2023', 'C-634', [('2023-03-01', 'Roundup Quick Pro', 8)], 60000, ''),
    (13, '2023-04', '4/30/2023', 'C-634', [('2023-04-19', 'Roundup Quick Pro', 8)], 60000, ''),
    (15, '2023-05', '5/31/2023', 'C-634', [('2023-05-17', 'Roundup Quick Pro', 16)], 60000, ''),
    (18, '2023-06', '6/30/2023', 'C-634', [('2023-06-07', 'Roundup Quick Pro', 4)], 60000, ''),
    (21, '2023-07', '6/30/2023', 'C-634', [('2023-07-05', 'Roundup Quick Pro', 6)], 60000,
     'report header is dated 6/30/2023 but the lines carry July dates; report month taken from the dates'),
    (23, '2023-08', '8/31/2023', 'C-634', [('2023-08-16', 'Roundup Quick Pro', 12)], 60000, ''),
    (25, '2023-09', '9/30/2023', 'C-634', [('2023-09-20', 'Roundup Quick Pro', 8)], 60000, ''),
    (28, '2023-10', '10/31/2023', 'C-634', [('2023-10-18', 'Roundup Quick Pro', 6)], 60000, ''),
    (31, '2023-11', '11/30/2023', 'C-634', [('2023-11-29', 'Roundup Quick Pro', 4)], 60000, ''),
    (33, '2023-12', '12/31/2023', 'C-634', [('2023-12-20', 'Roundup Quick Pro', 4)], 60000, ''),
    (36, '2024-01', '1/31/2024', 'C-634', [('2024-01-17', 'Roundup Quick Pro', 4)], 60000, ''),
    (39, '2024-02', '2/29/2024', 'C-634', [('2024-02-14', 'Roundup Quick Pro', 12), ('2024-02-21', 'Roundup Quick Pro', 16),
                                         ('2024-02-14', 'SureGuard SC', 2), ('2024-02-21', 'SureGuard SC', 2)], 60000,
     'row lists two dates; amounts split in written order'),
    (42, '2024-03', '3/31/2024', 'C-634', [('2024-03-06', 'Roundup Quick Pro', 24), ('2024-03-20', 'Roundup Quick Pro', 16),
                                         ('2024-03-06', 'SureGuard SC', 4), ('2024-03-20', 'SureGuard SC', 2)], 60000,
     'row lists two dates; amounts split in written order'),
    (45, '2024-04', '4/30/2024', 'C-634', [('2024-04-10', 'Roundup Quick Pro', 64), ('2024-04-24', 'Roundup Quick Pro', 64)], 60000,
     'row lists two dates; amounts split in written order'),
    (48, '2024-05', '5/31/2024', 'C-634', [('2024-05-15', 'Roundup Quick Pro', 12), ('2024-05-29', 'Roundup Quick Pro', 6)], 60000,
     'row lists two dates; amounts split in written order'),
    (51, '2024-06', '6/30/2024', 'C-634', [('2024-06-12', 'Roundup Quick Pro', 8), ('2024-06-26', 'Roundup Quick Pro', 8)], 60000,
     'row lists two dates; amounts split in written order'),
    (54, '2024-07', '7/31/2024', 'C-681', [('2024-07-18', 'Roundup Quick Pro', 8)], 60000, ''),
    (57, '2024-08', '8/31/2024', 'C-681', [('2024-08-21', 'Roundup Quick Pro', 6)], 60000, ''),
    (60, '2024-09', '9/30/2024', 'C-681', [('2024-09-18', 'Roundup Quick Pro', 8)], 60000, ''),
    (64, '2024-10', '10/30/2024', 'C-681', [('2024-10-15', 'Roundup Quick Pro', 4)], 60000, ''),
    (67, '2024-11', '11/30/2024', 'C-681', [(None, 'Roundup Quick Pro', 0)], 60000, 'listed with 0 oz, date "n/a" (no use reported)'),
    (70, '2024-12', '12/24/2024', 'C-681', [('2024-12-18', 'Roundup Quick Pro', 8)], 60000, ''),
    (73, '2025-03', '3/31/2025', 'C-681', [('2025-03-26', 'Roundup Quick Pro', 24)], 60000, ''),
    (76, '2025-04', '4/30/2025', 'C-681', [('2025-04-09', 'Roundup Quick Pro', 12)], 60000, ''),
    (80, '2025-05', '5/30/2025', 'C-681', [('2025-05-14', 'Roundup Quick Pro', 6)], 60000, ''),
    (84, '2025-06', '6/30/2025', 'C-681', [('2025-06-18', 'Ranger Pro', 16)], 60000, ''),
    (87, '2025-07', '7/31/2025', 'C-681', [('2025-07-16', 'Ranger Pro', 18)], 60000, ''),
    (90, '2025-08', '8/31/2025', 'C-681', [('2025-08-20', 'Ranger Pro', 12)], 60000, ''),
    (93, '2025-09', '9/30/2025', 'C-681', [('2025-09-17', 'Ranger Pro', 8)], 60000, ''),
    (96, '2025-10', '10/31/2025', 'C-681', [('2025-10-22', 'Ranger Pro', 24)], 60000, ''),
    (99, '2025-11', '11/30/2025', 'C-681', [('2025-11-19', 'Ranger Pro', 16)], 60000, ''),
    (102, '2025-12', '12/31/2025', 'C-681', [('2025-12-17', 'Ranger Pro', 8)], 60000, ''),
    (105, '2026-01', '1/31/2026', 'C-681', [('2026-01-14', 'Ranger Pro', 8)], 60000, ''),
    (108, '2026-02', '2/28/2026', 'C-681', [('2026-02-25', 'Ranger Pro', 8)], 60000, ''),
    (111, '2026-03', '3/30/2026', 'C-681', [('2026-03-18', 'Ranger Pro', 16)], 60000, ''),
    (114, '2026-04', '4/30/2026', 'C-681', [('2026-03-21', 'Ranger Pro', 24)], 60000,
     'April 2026 report lists date 3/21 (March); kept as written'),
    (117, '2026-05', '5/31/2026', 'C-681', [('2026-05-20', 'Ranger Pro', 12)], 60000, ''),
    (122, '2026-07', '7/31/2026', 'C-681', [('2026-07-15', 'Ranger Pro', 8)], 60000, 'amount written without "oz"; ounces from the column header "Qty.OZ"'),
    (126, '2026-08', '8/31/2026', 'C-681', [('2026-08-16', 'Ranger Pro', 8)], 60000, 'amount written without "oz"; ounces from the column header "Qty.OZ"'),
    (130, '2026-09', '9/30/2026', 'C-681', [('2026-08-16', 'Ranger Pro', 8)], 60000,
     'September 2026 report lists date 8/16 with the same amount as the August 2026 line; possible repeat, kept'),
    (133, '2026-10', '10/30/2026', 'C-681', [('2026-10-14', 'Ranger Pro', 4)], 60000, 'amount written without "oz"; ounces from the column header "Qty.OZ"'),
    (141, '2026-11', '11/30/2026', 'C-681', [('2026-11-18', 'Ranger Pro', 6)], 60000, 'amount written without "oz"; ounces from the column header "Qty.OZ"'),
]
SANTA_FE_EXCLUDED = [
    {'pdf_page': 137, 'reason': 'second copy of the October 2026 log (pages 134-138 repeat pages 132-133); same Santa Fe line as page 133'},
]

LOG_COLS = ['pdf_page', 'report_month', 'report_date', 'date', 'date_precision', 'site_code', 'site',
            'product', 'amount_oz_product', 'area_sqft', 'flags', 'confidence']


def santa_fe_records():
    recs = []
    for p, rm, rd, code, items, sqft, note in SANTA_FE:
        for date, prod, oz in items:
            recs.append({'pdf_page': p, 'report_month': rm, 'report_date': rd, 'date': date or '',
                         'date_precision': 'day' if date else 'month', 'site_code': code, 'site': SF_SITE,
                         'product': prod, 'amount_oz_product': oz, 'area_sqft': sqft, 'flags': note,
                         'confidence': 'high (typed log, text layer)'})
    return recs, list(SANTA_FE_EXCLUDED)


# ------------------------------------------------------------------ appendices
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def appendix_g(path):
    root = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml'))
    rows = []
    for tr in root.iter(W + 'tr'):
        cells = []
        for tc in tr.findall(W + 'tc'):
            cells.append(' '.join(''.join(t.text or '' for t in p.iter(W + 't')) for p in tc.findall(W + 'p')).strip())
        rows.append(cells)
    hdr = rows[0]
    out = []
    for c in rows[1:]:
        if len(c) < 4 or not c[0]:
            continue
        note = c[3]
        nl = note.lower()
        if nl.startswith('no spray zone-') or nl.startswith('no spray zone -'):
            kind = 'no spray zone, spot treatment of walkway allowed'
        elif nl.startswith('no spray'):
            kind = 'no spray zone'
        elif nl.startswith('free to spray'):
            kind = 'removed from limited spray list'
        elif nl.startswith('spray to outside edge'):
            kind = 'limited spray'
        else:
            kind = ''
        out.append({'site': c[0], 'start_mile_post': c[1], 'end_mile_post': c[2], 'notes': note, 'zone_type': kind,
                    'corridor': 'Coaster rail corridor'})
    return ['corridor', 'site', 'start_mile_post', 'end_mile_post', 'zone_type', 'notes'], out


def appendix_h(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.worksheets[0]
    grid = {}
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None:
                grid[(c.row, c.column)] = c.value
    out = []

    def block(col, start_row, track, area, subdivision):
        r = start_row
        while (r, col) in grid and isinstance(grid[(r, col)], (int, float)):
            a, b = grid[(r, col)], grid[(r, col + 1)]
            dist = grid.get((r, col + 2))
            out.append({'area': area, 'subdivision': subdivision, 'track': track, 'segment': '',
                        'mp_start': a, 'mp_end': b, 'distance_miles': round(b - a, 3),
                        'sheet_distance_miles': round(dist, 3) if isinstance(dist, (int, float)) else ''})
            r += 1

    # locate headers
    labels = {v: k for k, v in grid.items() if isinstance(v, str)}
    def find(text, col=None):
        return sorted(k for k, v in grid.items() if isinstance(v, str) and v.strip() == text and (col is None or k[1] == col))
    on_col = find('On Track Areas')[0][1]
    off_col = find('Off Track Areas')[0][1]
    # on-track blocks
    for (rr, cc), v in sorted(grid.items()):
        if cc != on_col or not isinstance(v, str):
            continue
        t = v.strip()
        if t in ('Sprinter', 'Coaster'):
            sub = t
        elif t in ('SM',):
            track = 'single track (SM)'
        elif t == 'Double Track':
            track = 'double track'
        elif t == 'MP' and grid.get((rr, cc + 1)) == 'MP':
            block(cc, rr + 1, track, 'on track', sub)
    # off-track blocks
    sub = None
    for (rr, cc), v in sorted(grid.items()):
        if cc != off_col or not isinstance(v, str):
            continue
        t = v.strip()
        if t in ('Sprinter', 'Coaster'):
            sub = t
        elif t == 'MP' and grid.get((rr, cc + 1)) == 'MP':
            block(cc, rr + 1, '', 'off track', sub)
        elif t.endswith('Yard'):
            out.append({'area': 'off track', 'subdivision': sub, 'track': '', 'segment': t,
                        'mp_start': '', 'mp_end': '', 'distance_miles': '',
                        'sheet_distance_miles': grid.get((rr, cc + 2), '')})
    # totals written on the sheet
    totals = []
    for (rr, cc), v in sorted(grid.items()):
        if isinstance(v, str) and v.strip().lower().startswith('total'):
            val = grid.get((rr, cc + 1))
            if val is None:
                val = grid.get((rr, cc + 2))
            totals.append({'label': ' '.join(v.split()), 'value': round(val, 3) if isinstance(val, float) else val,
                           'cell_row': rr})
    return ['area', 'subdivision', 'track', 'segment', 'mp_start', 'mp_end', 'distance_miles', 'sheet_distance_miles'], out, totals


def write_csv(path, cols, rows):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)


def main():
    raw = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    pdf = os.path.join(raw, PDF)
    lines, checks = station_lines()
    write_csv(os.path.join(OUT, 'nctd-station-use-lines-2023-2026.csv'), LINE_COLS, lines)
    log, excl = santa_fe_records()
    write_csv(os.path.join(OUT, 'nctd-santa-fe-station-log-2022-2026.csv'), LOG_COLS, log)
    gc, gr = appendix_g(os.path.join(raw, APPG))
    write_csv(os.path.join(OUT, 'nctd-appendix-g-spray-zones.csv'), gc, gr)
    hc, hr, ht = appendix_h(os.path.join(raw, APPH))
    write_csv(os.path.join(OUT, 'nctd-appendix-h-estimated-acreage.csv'), hc, hr)

    dpr = [r for r in lines if r['source_form'].startswith('DPR')]
    hand = [r for r in lines if not r['source_form'].startswith('DPR')]
    summ = {
        'source_sha256': {os.path.basename(x): sha(os.path.join(raw, x)) for x in (PDF, APPG, APPH)},
        'station_use_lines': {
            'rows': len(lines), 'dpr_rows': len(dpr), 'handwritten_rows': len(hand),
            'dpr_reports': len(DPR), 'handwritten_sheets': len(HAND),
            'dpr_applications': sum(int(r['applications']) for r in dpr),
            'oz_product': sum(r['amount_oz_product'] for r in lines),
            'period': [min(r['period'] for r in lines), max(r['period'] for r in lines)],
            'rows_site_normalized': sum(1 for r in lines if r['site_normalized']),
            'sites_not_normalized': sorted(set(r['site_as_written'] for r in lines if not r['site_normalized'])),
            'report_checks': checks,
        },
        'santa_fe_station_log': {
            'rows': len(log), 'excluded': excl,
            'rows_zero_use': sum(1 for r in log if r['amount_oz_product'] == 0),
            'oz_product': sum(r['amount_oz_product'] for r in log),
            'report_months': sorted(set(r['report_month'] for r in log)),
        },
        'appendix_g_zones': len(gr),
        'appendix_h_segments': len(hr), 'appendix_h_totals_as_written': ht,
        'loaded': False,
    }
    with open(os.path.join(OUT, 'normalize_summary.json'), 'w') as f:
        json.dump(summ, f, indent=2)
    print(json.dumps({k: v for k, v in summ.items() if k != 'source_sha256'}, indent=1)[:6000])


if __name__ == '__main__':
    main()
