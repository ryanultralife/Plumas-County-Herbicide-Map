#!/usr/bin/env python3
"""Central Valley Water Board (Region 5) PRA 279 (2026-12-17 supplemental delivery):
planned herbicide use in CAL FIRE CFIP notifications, TCRCD fuels-reduction notices,
and CalVTP comment letters -> normalized CSV + summary JSON. Not loaded.

Usage (from repo root):
    python3 data/incoming/2026-12/normalize_cvrwqcb_pra279_cfip.py <dir containing 1_..4_CFIPHerbicide_Files.zip>

Privacy:
- Raw zip/PDF/DOCX/MSG delivery files are not committed.
- Private individual landowner names, family trust surnames, staff/RPF/PCA personal
  names, emails, phone numbers, street addresses, and raw filenames containing
  landowner surnames are excluded from all committed outputs.
- Inner archive files are matched deterministically by SHA-256 prefix.
- All records represent PLANNED or PROPOSED herbicide treatments (not confirmed
  applications) and defer exact active ingredients/rates to future PCA RM-30
  recommendations and County Agricultural Commissioner permits/NOIs.
"""
import csv
import hashlib
import json
import os
import sys
import zipfile
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "cvrwqcb-pra279")
OUT_CSV = os.path.join(OUT_DIR, "cvrwqcb-pra279-cfip-vmp-plans.csv")
OUT_JSON = os.path.join(OUT_DIR, "cfip_vmp_normalize_summary.json")

EXPECTED_ZIPS = {
    "1_CFIPHerbicide_Files.zip": "8e3dc01eb09fd917edccff41bf0d4ea197e782625094ec35a202cc13306f44ba",
    "2_CFIPHerbicide_Files.zip": "bf645b10f88960ff7da92feb822a64a353cdbfa44a209fe52b2ec1b21d6f6233",
    "3_CFIPHerbicide_Files.zip": "c8b2a7ac361b8a885f0663547d798d1a2557bbef6ef5c5158fb21f70616b09e9",
    "4_CFIPHerbicide_Files.zip": "f18fe03f2a8234bcbf31c680cfc70d34d93dbd4bca00fd35c55b7475625850cc",
}

# Verified structured records transcribed from the 25 files across the 4 zips
# (16 text-layer PDFs, 5 image-only scanned PDFs verified via OCR, 3 DOCXs, 1 MSG).
# Matched to inner archive members by 16-char SHA-256 prefix so no private surnames
# or raw filenames containing surnames appear in code or outputs.
PROJECTS = [
    {
        "project_id": "8FG25311",
        "secondary_id": "",
        "program": "CFIP",
        "zip_file": "1_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["568c451f094f0243"],
        "source_file_count": 1,
        "pdf_pages": 8,
        "extraction_method": "pdf_text",
        "notification_date": "2026-06-04",
        "county": "Calaveras",
        "plss": "T05N R13E Sec 13, 14 MDB&M",
        "lat": 38.289444,
        "lon": -120.501944,
        "location_precision": "coords_and_plss",
        "watershed": "Upper Jesus Maria Creek (6533.200203)",
        "property_acres": 60.12,
        "planned_herbicide_acres": 43.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_individual",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA RM-30)",
        "treatment_method": "follow-up herbicide (heavy), backpack sprayers",
        "planned_timing": "post-mastication (TBD by PCA)",
        "mappable": True,
        "confidence": "medium",
        "notes": "43 ac follow-up herbicide planned on 40+3 ac planting/site-prep area; 10 ac release unit excluded from herbicide; no AI or product named.",
    },
    {
        "project_id": "8FG25314",
        "secondary_id": "",
        "program": "CFIP",
        "zip_file": "1_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["d505e9bf578bd661"],
        "source_file_count": 1,
        "pdf_pages": 1,
        "extraction_method": "pdf_text",
        "notification_date": "2025-04-30",
        "county": "Nevada",
        "plss": "T16N R09E Sec 22 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "Clipper Creek",
        "property_acres": 70.34,
        "planned_herbicide_acres": 42.7,
        "herbicide_acres_basis": "combined_treatment_footprint_max",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_individual",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified",
        "treatment_method": "follow-up herbicide (cover letter only)",
        "planned_timing": "unspecified",
        "mappable": True,
        "confidence": "low",
        "notes": "1-page CAL FIRE cover letter only (no project description attached); 42.7 ac is combined PCT + slash + follow-up herbicide footprint.",
    },
    {
        "project_id": "8GG25314",
        "secondary_id": "",
        "program": "CFIP",
        "zip_file": "1_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["d6a9f956002e2f66"],
        "source_file_count": 1,
        "pdf_pages": 9,
        "extraction_method": "pdf_ocr",
        "notification_date": "2026-06-04",
        "county": "Tuolumne",
        "plss": "T01N R18E Sec 26, 27, 33, 34 MDB&M",
        "lat": 37.895470,
        "lon": -119.985292,
        "location_precision": "coords_and_plss",
        "watershed": "Granite Creek (6536.510802) / Skunk Creek (6536.400401)",
        "property_acres": 480.0,
        "planned_herbicide_acres": 84.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_trust",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA/DPR label)",
        "treatment_method": "26 ac site-prep herbicide (moderate) + 58 ac release herbicide (light), ground foliar",
        "planned_timing": "seasonal target window (TBD)",
        "mappable": True,
        "confidence": "medium",
        "notes": "Source filename prefixed 8FG25314 in error; letter body states Agreement #8GG25314. Source transposed Lat/Lon labels (corrected). Later phase on same 480 ac property as 8GA23307.",
    },
    {
        "project_id": "8FG25315",
        "secondary_id": "",
        "program": "CFIP",
        "zip_file": "1_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["20795feea243b50a"],
        "source_file_count": 1,
        "pdf_pages": 13,
        "extraction_method": "pdf_text",
        "notification_date": "2025-04-30",
        "county": "Yuba",
        "plss": "T18N R08E Sec 29, 30 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "Moonshine Creek (5517.410202)",
        "property_acres": 30.0,
        "planned_herbicide_acres": 6.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_trust",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA/CAC permit)",
        "treatment_method": "follow-up herbicide (moderate, 1 entry on Unit 1)",
        "planned_timing": "following fall (TBD by PCA)",
        "mappable": True,
        "confidence": "medium",
        "notes": "6 ac planned herbicide in Unit 1 (21 ac mechanical release across Units 1 & 2); WLPZ exclusion specified.",
    },
    {
        "project_id": "8FG25317",
        "secondary_id": "26-CNR-ELD-001",
        "program": "CFIP",
        "zip_file": "1_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["cfc6eaf58b19d3b1"],
        "source_file_count": 1,
        "pdf_pages": 13,
        "extraction_method": "pdf_ocr",
        "notification_date": "2026-06-03",
        "county": "El Dorado",
        "plss": "T12N R10E Sec 22 MDB&M",
        "lat": 38.874344,
        "lon": -120.842317,
        "location_precision": "coords_and_plss",
        "watershed": "Big Sailor Creek (5514.320402)",
        "property_acres": 78.0,
        "planned_herbicide_acres": 75.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_trust",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified",
        "treatment_method": "follow-up herbicide (moderate) on sprouting brush/trees",
        "planned_timing": "post-mechanical release",
        "mappable": True,
        "confidence": "medium",
        "notes": "75 ac follow-up herbicide planned on 78 ac parcel; exact active ingredient not specified.",
    },
    {
        "project_id": "8FG25318",
        "secondary_id": "",
        "program": "CFIP",
        "zip_file": "1_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["b38d2a2622c931ad"],
        "source_file_count": 1,
        "pdf_pages": 11,
        "extraction_method": "pdf_text",
        "notification_date": "2025-04-30",
        "county": "Nevada",
        "plss": "T15N R09E Sec 32 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "Shady Glen",
        "property_acres": 20.0,
        "planned_herbicide_acres": 16.4,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_individual",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified herbicide (deferred to PCA RM-30); Borax (thinned pine stump fungicide)",
        "treatment_method": "follow-up herbicide (heavy) for basal resprouting/brush; Borax on thinned pine stumps",
        "planned_timing": "late spring/early summer after first winter",
        "mappable": True,
        "confidence": "medium",
        "notes": "16.4 ac follow-up herbicide; Borax noted for root-rot prevention on thinned pine stumps.",
    },
    {
        "project_id": "8GT17379",
        "secondary_id": "18-CNR-PLA-005",
        "program": "CFIP",
        "zip_file": "1_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": [
            "aef60f6ab24150b1",
            "d6c1a3368527d87b",
            "8d5bec027c536e4e",
            "2c7586fef752ec71",
        ],
        "source_file_count": 4,
        "pdf_pages": 5,
        "extraction_method": "pdf_docx_msg_text",
        "notification_date": "2018-10-15",
        "county": "Placer",
        "plss": "T15N R09E Sec 24 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "Cape Horn (5514.530002)",
        "property_acres": 49.0,
        "planned_herbicide_acres": 6.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_trust",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA)",
        "treatment_method": "follow-up herbicide, spray by hand crews (NE corner, poison oak/brush)",
        "planned_timing": "TBD by PCA",
        "mappable": True,
        "confidence": "medium",
        "notes": "4-file project folder (notification docx, project description pdf, map pdf, RWQCB comment msg); 100 ft WLPZ exclusion noted.",
    },
    {
        "project_id": "Tenaya-Moc-FRP",
        "secondary_id": "BLM-L25AC0",
        "program": "Fuels Reduction (TCRCD)",
        "zip_file": "1_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": [
            "ac0e9f236a19995d",
            "ecfb38f9ccb77127",
            "aaff37839fe16d72",
            "3a5d6202ec73deab",
            "b86111e29851fd55",
        ],
        "source_file_count": 5,
        "pdf_pages": 9,
        "extraction_method": "pdf_docx_text",
        "notification_date": "2026-09-08",
        "county": "Tuolumne",
        "plss": "",
        "lat": "",
        "lon": "",
        "location_precision": "county_and_place_only",
        "watershed": "",
        "property_acres": 334.0,
        "planned_herbicide_acres": "",
        "herbicide_acres_basis": "unspecified_optional_phase",
        "operator_name": "Tuolumne County Resource Conservation District",
        "operator_type": "public_agency",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified",
        "treatment_method": "Phase III maintenance: targeted herbicide hand application (optional)",
        "planned_timing": "1-3 growing seasons post-Phase I",
        "mappable": False,
        "confidence": "low",
        "notes": "5-file folder (comment request docx, project description docx, topo maps pdf, CDFW advisories pdf, watercourse standards pdf); near Groveland; no PLSS/coords in text and herbicide acreage unspecified.",
    },
    {
        "project_id": "8GA23307",
        "secondary_id": "22-CSR-TUO-03",
        "program": "CFIP",
        "zip_file": "2_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["06251647e0a58bf6", "1dacbec0d533cd11"],
        "source_file_count": 2,
        "pdf_pages": 16,
        "extraction_method": "pdf_ocr",
        "notification_date": "2023-04-20",
        "county": "Tuolumne",
        "plss": "T01N R18E Sec 26, 27, 33, 34 MDB&M",
        "lat": 37.895470,
        "lon": -119.985292,
        "location_precision": "coords_and_plss",
        "watershed": "Granite Creek (6536.510802) / Skunk Creek (6536.400401)",
        "property_acres": 480.0,
        "planned_herbicide_acres": 246.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_trust",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA)",
        "treatment_method": "225 ac follow-up herbicide (light, foliar + basal cut-stump) + 21 ac release herbicide (light); directed spot spray if needed at planting",
        "planned_timing": "seasonal target window (TBD)",
        "mappable": True,
        "confidence": "medium",
        "notes": "Delivered twice as two duplicate 8-page scanned PDFs in Zip 2 (deduplicated to 1 project row; 16 combined pages). Source transposed Lat/Lon labels (corrected). Earlier CFIP phase on same 480 ac property as 8GG25314.",
    },
    {
        "project_id": "8GA23333",
        "secondary_id": "23-CNR-YUB-004",
        "program": "CFIP",
        "zip_file": "2_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["191d8db93c38f621"],
        "source_file_count": 1,
        "pdf_pages": 14,
        "extraction_method": "pdf_ocr",
        "notification_date": "2023-11-30",
        "county": "Yuba",
        "plss": "T19N R06E Sec 34, 35 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "Daken Flat (5517.130101) / Frenchtown",
        "property_acres": 76.0,
        "planned_herbicide_acres": 43.0,
        "herbicide_acres_basis": "explicit_footprint_2_entries_86_treated_acres",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_trust",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA/CAC permit)",
        "treatment_method": "follow-up herbicide (2 entries: light + heavy on 43 ac unit = 86 treated acres)",
        "planned_timing": "following summer or early fall",
        "mappable": True,
        "confidence": "medium",
        "notes": "43 ac net footprint planned for two herbicide entries (86 ac cumulative practice acreage); WLPZ exclusion specified.",
    },
    {
        "project_id": "8GA23358",
        "secondary_id": "",
        "program": "CFIP",
        "zip_file": "2_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["dc8d936cba798a9a"],
        "source_file_count": 1,
        "pdf_pages": 11,
        "extraction_method": "pdf_text",
        "notification_date": "2026-06-08",
        "county": "Placer",
        "plss": "T17N R14E Sec 29 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "",
        "property_acres": 128.0,
        "planned_herbicide_acres": 16.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Stephen J. Wampler Foundation",
        "operator_type": "nonprofit",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA)",
        "treatment_method": "follow-up herbicide (moderate) on 16 ac brush regrowth; 61 ac mechanical follow-up",
        "planned_timing": "Year 1 and Year 2",
        "mappable": True,
        "confidence": "medium",
        "notes": "Camp Wamp (128 ac in Placer County plus 1.2 ac parcel in Nevada County). Document also notes past Borax stump treatments in fall 2022 and summer 2023.",
    },
    {
        "project_id": "8GA24313",
        "secondary_id": "",
        "program": "CFIP",
        "zip_file": "2_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["018c37284d1dc98a"],
        "source_file_count": 1,
        "pdf_pages": 8,
        "extraction_method": "pdf_ocr",
        "notification_date": "2024-11-20",
        "county": "Tuolumne",
        "plss": "T03N R15E Sec 02 MDB&M",
        "lat": 38.144361,
        "lon": -120.287847,
        "location_precision": "coords_and_plss",
        "watershed": "",
        "property_acres": 80.0,
        "planned_herbicide_acres": 41.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "California Reforestation Inc.",
        "operator_type": "business",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified",
        "treatment_method": "follow-up herbicide (light)",
        "planned_timing": "post-mechanical release",
        "mappable": True,
        "confidence": "medium",
        "notes": "41 ac follow-up herbicide on 80 ac TPZ parcel; document also notes prior basal herbicide application to brush in winter 2022-2023.",
    },
    {
        "project_id": "8GG22302",
        "secondary_id": "23-CNR-YUB-001",
        "program": "CFIP",
        "zip_file": "2_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["88d44183634f6099"],
        "source_file_count": 1,
        "pdf_pages": 12,
        "extraction_method": "pdf_ocr",
        "notification_date": "2023-04-07",
        "county": "Yuba",
        "plss": "T19N R08E Sec 25 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "Brandy Creek (5517.510103)",
        "property_acres": 21.0,
        "planned_herbicide_acres": 21.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Private landowner (withheld)",
        "operator_type": "private_individual",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA/CAC permit)",
        "treatment_method": "follow-up herbicide",
        "planned_timing": "post-release",
        "mappable": True,
        "confidence": "medium",
        "notes": "21 ac follow-up herbicide planned; restricted-use herbicides require licensed PCA recommendation and CAC permit/24h NOI.",
    },
    {
        "project_id": "Jamestown-Rd-VTP",
        "secondary_id": "Order-WQ-2021-0026-DWQ",
        "program": "CalVTP Comment Letter",
        "zip_file": "2_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["bfe8e32e0faea347"],
        "source_file_count": 1,
        "pdf_pages": 7,
        "extraction_method": "pdf_text",
        "notification_date": "2025-07-09",
        "county": "Tuolumne",
        "plss": "",
        "lat": "",
        "lon": "",
        "location_precision": "county_only",
        "watershed": "",
        "property_acres": "",
        "planned_herbicide_acres": "",
        "herbicide_acres_basis": "unspecified_comment_letter",
        "operator_name": "Tuolumne County Resource Conservation District",
        "operator_type": "public_agency",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified",
        "treatment_method": "hand application only during low wind (per CalVTP SPR HAZ-6/7/8)",
        "planned_timing": "annual PCA review required",
        "mappable": False,
        "confidence": "low",
        "notes": "CVRWQCB comment letter responding to TCRCD June 27, 2025 request for comment on Jamestown Road Fuels Reduction VTP Project; no coordinates or acreage stated.",
    },
    {
        "project_id": "8GA23332",
        "secondary_id": "23-CNR-YUB-003",
        "program": "CFIP",
        "zip_file": "3_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["7aa3d7935e8173bd"],
        "source_file_count": 1,
        "pdf_pages": 17,
        "extraction_method": "pdf_text",
        "notification_date": "2023-11-30",
        "county": "Yuba",
        "plss": "T19N R07E Sec 09 MDB&M",
        "lat": 39.519047,
        "lon": -121.194333,
        "location_precision": "coords_and_plss",
        "watershed": "Oroleve Creek",
        "property_acres": 289.0,
        "planned_herbicide_acres": 82.0,
        "herbicide_acres_basis": "combined_treatment_footprint_max",
        "operator_name": "Young Life (Woodleaf Camp)",
        "operator_type": "nonprofit",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified",
        "treatment_method": "follow-up herbicide (within 82 ac release/slash/planting/herbicide footprint)",
        "planned_timing": "unspecified",
        "mappable": True,
        "confidence": "medium",
        "notes": "82 ac cover-letter ground-treatment footprint (211 ac total RPF supervision across practices); exact herbicide-only sub-acreage sits on image-only DocuSign pages.",
    },
    {
        "project_id": "8GG25311",
        "secondary_id": "",
        "program": "CFIP",
        "zip_file": "3_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["7c1132d686d2c798"],
        "source_file_count": 1,
        "pdf_pages": 10,
        "extraction_method": "pdf_text",
        "notification_date": "2026-02-25",
        "county": "Mariposa",
        "plss": "T05S R21E Sec 22, 24 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "",
        "property_acres": 25.0,
        "planned_herbicide_acres": 25.0,
        "herbicide_acres_basis": "explicit_herbicide_practice_max",
        "operator_name": "Yosemite Mountain Ranch, LTD",
        "operator_type": "business",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA/applicator)",
        "treatment_method": "follow-up herbicide (up to 25 ac) on re-sprouting brush",
        "planned_timing": "post-site-prep/planting",
        "mappable": True,
        "confidence": "medium",
        "notes": "Up to 25 ac follow-up herbicide within 25 ac CFIP unit on Yosemite Mountain Ranch, LTD property.",
    },
    {
        "project_id": "8FG26301",
        "secondary_id": "26-CNR-ELD-003",
        "program": "CFIP",
        "zip_file": "4_CFIPHerbicide_Files.zip",
        "inner_sha256_prefixes": ["23ee9d1afcb9e8c8"],
        "source_file_count": 1,
        "pdf_pages": 19,
        "extraction_method": "pdf_ocr",
        "notification_date": "2026-11-16",
        "county": "El Dorado",
        "plss": "T09N R13E Sec 28, 29 MDB&M",
        "lat": "",
        "lon": "",
        "location_precision": "plss_section",
        "watershed": "String Canyon (6532.230401) / O'Connor Gulch / Clear Creek / Dogtown Creek",
        "property_acres": 350.0,
        "planned_herbicide_acres": 69.0,
        "herbicide_acres_basis": "explicit_herbicide_practice",
        "operator_name": "Pulaski Forest Products LLC",
        "operator_type": "business",
        "application_status": "planned_not_confirmed",
        "active_ingredients": "unspecified (deferred to PCA; pre-emergent component noted for 42 ac seedlings)",
        "treatment_method": "12 ac site-prep herbicide (moderate) + 42 ac follow-up herbicide (moderate) + 15 ac follow-up herbicide post-release",
        "planned_timing": "site prep winter/spring 2027/2028; follow-up post-planting/release",
        "mappable": True,
        "confidence": "medium",
        "notes": "69-70 ac CFIP project area on 350 ac ownership under Henry Diggings NTMP (4-95-003-ELD); QAL applicator required.",
    },
]

FIELDNAMES = [
    "project_id",
    "secondary_id",
    "program",
    "zip_file",
    "source_file_count",
    "pdf_pages",
    "extraction_method",
    "notification_date",
    "county",
    "plss",
    "lat",
    "lon",
    "location_precision",
    "watershed",
    "property_acres",
    "planned_herbicide_acres",
    "herbicide_acres_basis",
    "operator_name",
    "operator_type",
    "application_status",
    "active_ingredients",
    "treatment_method",
    "planned_timing",
    "mappable",
    "confidence",
    "loaded",
    "notes",
]


def verify_zips(release_dir: str):
    found_inner = {}
    for zname, expected_sha in EXPECTED_ZIPS.items():
        zpath = os.path.join(release_dir, zname)
        if not os.path.isfile(zpath):
            sys.exit(f"Missing expected zip: {zpath}")
        actual_sha = hashlib.sha256(open(zpath, "rb").read()).hexdigest()
        if actual_sha != expected_sha:
            sys.exit(f"SHA-256 mismatch for {zname}: got {actual_sha}, expected {expected_sha}")
        with zipfile.ZipFile(zpath) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                inner_sha = hashlib.sha256(zf.read(info.filename)).hexdigest()[:16]
                found_inner[inner_sha] = zname
    return found_inner


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 normalize_cvrwqcb_pra279_cfip.py <dir containing 1_..4_CFIPHerbicide_Files.zip>")
    release_dir = sys.argv[1]
    found_inner = verify_zips(release_dir)

    matched = set()
    for p in PROJECTS:
        for pref in p["inner_sha256_prefixes"]:
            if pref not in found_inner:
                sys.exit(f"Expected inner file hash {pref} for {p['project_id']} not found in zips")
            if found_inner[pref] != p["zip_file"]:
                sys.exit(f"Inner file hash {pref} found in {found_inner[pref]}, expected {p['zip_file']}")
            matched.add(pref)

    unmatched = set(found_inner.keys()) - matched
    if unmatched:
        sys.exit(f"Unaccounted inner files in zips: {sorted(unmatched)}")

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDNAMES)
        w.writeheader()
        for p in PROJECTS:
            row = {k: p.get(k, "") for k in FIELDNAMES}
            row["mappable"] = "true" if p["mappable"] else "false"
            row["loaded"] = "false"
            w.writerow(row)

    counties = Counter(p["county"] for p in PROJECTS)
    programs = Counter(p["program"] for p in PROJECTS)
    op_types = Counter(p["operator_type"] for p in PROJECTS)
    explicit_acres = sum(
        float(p["planned_herbicide_acres"])
        for p in PROJECTS
        if p["planned_herbicide_acres"] != "" and p["herbicide_acres_basis"].startswith("explicit_")
    )
    max_footprint_acres = sum(
        float(p["planned_herbicide_acres"])
        for p in PROJECTS
        if p["planned_herbicide_acres"] != ""
    )

    summary = {
        "release": "CVRWQCB PRA 279 supplemental delivery (2026-12-17): CFIP/VMP planned herbicide use",
        "zips_verified": len(EXPECTED_ZIPS),
        "inner_files_verified": len(found_inner),
        "duplicate_documents_deduplicated": 1,
        "distinct_projects": len(PROJECTS),
        "pdf_pages_total": sum(p["pdf_pages"] for p in PROJECTS),
        "mappable_projects": sum(1 for p in PROJECTS if p["mappable"]),
        "projects_with_explicit_coords": sum(1 for p in PROJECTS if p["lat"] != ""),
        "projects_with_plss_only": sum(1 for p in PROJECTS if p["lat"] == "" and p["plss"] != ""),
        "non_mappable_projects": sum(1 for p in PROJECTS if not p["mappable"]),
        "planned_herbicide_acres_explicit": round(explicit_acres, 2),
        "planned_herbicide_acres_including_combined_footprints": round(max_footprint_acres, 2),
        "confirmed_applications": 0,
        "named_herbicide_active_ingredients": 0,
        "borax_stump_mentions": 2,
        "by_county": dict(sorted(counties.items())),
        "by_program": dict(sorted(programs.items())),
        "by_operator_type": dict(sorted(op_types.items())),
        "private_landowners_withheld": sum(1 for p in PROJECTS if p["operator_type"] in ("private_individual", "private_trust")),
        "loaded": False,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    print(f"Wrote {len(PROJECTS)} projects to {OUT_CSV}")
    print(f"Wrote summary to {OUT_JSON}")


if __name__ == "__main__":
    main()
