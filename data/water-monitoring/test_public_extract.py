#!/usr/bin/env python3
"""Checks for the public water-test extract. Does not touch the database."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import build_public_extract as extract  # noqa: E402
import load_water_monitoring as loader  # noqa: E402

OUT = ROOT / "data" / "water_tests"


class PublicExtractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
        cls.files = {
            state: json.loads((OUT / f"{state.lower()}.geojson").read_text(encoding="utf-8"))
            for state in ("CA", "IA", "RI")
        }
        cls.rows = extract.load_all_rows()
        cls.replicates = extract.usgs_replicate_lines(HERE / "iowa_usgs_field_replicate_lines.json")

    def test_loader_row_count_and_classification_match_readme(self):
        self.assertEqual(len(self.rows), 50988)
        counts = {"sample": 0, "qc": 0, "surrogate": 0, "non_pesticide": 0}
        for row in self.rows:
            counts[extract.classify(row, self.replicates)] += 1
        self.assertEqual(counts["sample"], 45113)
        self.assertEqual(counts["qc"], 3771)
        self.assertEqual(counts["surrogate"], 1590)
        self.assertEqual(counts["non_pesticide"], 514)
        self.assertEqual(self.summary["classification"]["pesticide_sample_results"], 45113)

    def test_shown_counts_match_summary_and_exclude_qc(self):
        for state, data in self.files.items():
            results = sum(f["properties"]["n"] for f in data["features"])
            self.assertEqual(len(data["features"]), self.summary["shown"][state]["sites"])
            self.assertEqual(results, self.summary["shown"][state]["results"])
            self.assertEqual(data["metadata"]["label"], "Water test results, not spraying")
            for feature in data["features"]:
                for row in feature["properties"]["results"]:
                    self.assertNotEqual(row[2], "percent_reported")
                    if row[2] == "non_detect":
                        self.assertIsNone(row[3])
                        self.assertNotEqual(row[3], 0)
                        self.assertNotEqual(row[3], "0")

    def test_nid_impossible_latitude_is_never_plotted(self):
        ca = self.files["CA"]
        for feature in ca["features"]:
            lat = feature["geometry"]["coordinates"][1]
            self.assertLess(lat, 42.5)
            self.assertGreater(lat, 32.0)
            self.assertNotAlmostEqual(lat, 54.945833, places=3)
        sailors = [
            f for f in ca["features"]
            if f["properties"]["dataset"] == "nid_aquatic_pesticide"
            and "sailor" in f["properties"]["name"].lower()
        ]
        self.assertTrue(sailors)
        for feature in sailors:
            if feature["properties"]["location_method"] == "nid_2020_same_site":
                self.assertAlmostEqual(feature["geometry"]["coordinates"][1], 38.936944, places=5)
        self.assertEqual(self.summary["nid_placed_from_2020_report"], 82)
        self.assertEqual(self.summary["left_off"]["nid_impossible_latitude_held"], 2)

    def test_ceden_plumas_results_already_on_the_map_are_not_repeated(self):
        datasets = {f["properties"]["dataset"] for f in self.files["CA"]["features"]}
        self.assertNotIn("ceden_plumas_pesticides", datasets)
        self.assertEqual(self.summary["already_shown_ceden_plumas"], 6)

    def test_sierra_valley_gmd_is_absent(self):
        blob = json.dumps(self.files).lower()
        self.assertNotIn("sierra valley", blob)
        self.assertNotIn("sierra_valley", blob)
        datasets = {row["dataset"] for row in self.rows}
        self.assertFalse(any("sierra" in d for d in datasets))
        for data in self.files.values():
            for feature in data["features"]:
                self.assertNotIn("sierra", (feature["properties"].get("agency") or "").lower())
                self.assertNotIn("sierra", (feature["properties"].get("name") or "").lower())

    def test_public_drinking_water_systems_use_the_plumas_placement_method(self):
        datasets = {f["properties"]["dataset"] for f in self.files["CA"]["features"]}
        for placed in (
            "stpud_well_soc",
            "pcwa_pesticide_herbicide",
            "eid_triennial_soc",
            "tcpud_glyphosate",
            "north_tahoe_pud_source_water",
        ):
            self.assertIn(placed, datasets)
        for already in ("plumas_sdwis_pesticides", "chester_pud_pesticides"):
            self.assertNotIn(already, datasets)
        systems = [
            f for f in self.files["CA"]["features"]
            if f["properties"]["location_method"] in {"service_area_centroid", "town_centroid_approx"}
        ]
        self.assertTrue(systems)
        for feature in systems:
            self.assertIn("Approximate system location", feature["properties"]["location_note"])
            self.assertTrue(feature["properties"]["pwsid"].startswith("CA"))
        self.assertEqual(self.summary["left_off"]["no_coordinates"], 52)
        self.assertEqual(self.summary["left_off_by_source"]["napa_ncfcwcd_receiving_water"], 42)
        self.assertEqual(self.summary["left_off_by_source"]["cvrwqcb_pra279_passive"], 10)

    def test_extract_is_not_an_application_total(self):
        self.assertIn("data/ingest_log.json", self.summary["not_written_to"])
        self.assertIn("public.applications", self.summary["not_written_to"])
        ingest = json.loads((ROOT / "data" / "ingest_log.json").read_text(encoding="utf-8"))
        blob = json.dumps(ingest)
        self.assertNotIn("water_tests", blob)
        self.assertNotIn("water_monitoring_results", blob)

    def test_script_accepts_relative_paths(self):
        self.assertTrue((ROOT / "data/water-monitoring/build_public_extract.py").exists())
        summary = extract.build(
            ROOT / "data" / "water_tests",
            HERE / "iowa_usgs_field_replicate_lines.json",
            ROOT / "data/incoming/2026-12/cvrwqcb-pra279-wy2526/cvrwqcb-pra279-wy2526-stations.csv",
        )
        self.assertEqual(summary["shown"]["IA"]["results"], 38005)
        self.assertGreater(summary["left_off"].get("non_pesticide_analyte_on_map", 0), 0)


if __name__ == "__main__":
    unittest.main()
