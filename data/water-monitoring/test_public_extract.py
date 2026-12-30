#!/usr/bin/env python3
"""Checks for the public water-test extract. Does not touch the database."""

from __future__ import annotations

import json
import re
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
        cls.summary = json.loads((HERE / "public_extract_summary.json").read_text(encoding="utf-8"))
        cls.files = {
            state: extract.unpack_results(json.loads((OUT / f"{state.lower()}.geojson").read_text(encoding="utf-8")))
            for state in extract.STATE_BOUNDS
        }
        cls.rows = extract.load_all_rows()
        cls.replicates = extract.usgs_replicate_lines(HERE / "iowa_usgs_field_replicate_lines.json")

    def test_loader_row_count_and_classification_match_readme(self):
        self.assertEqual(len(self.rows), 50988 + 149345 + 61898 + 27480)
        counts = {"sample": 0, "qc": 0, "surrogate": 0, "non_pesticide": 0}
        for row in self.rows:
            counts[extract.classify(row, self.replicates)] += 1
        self.assertEqual(counts["sample"], 45113 + 149345 + 61898 + 27480)
        self.assertEqual(counts["qc"], 3771)
        self.assertEqual(counts["surrogate"], 1590)
        self.assertEqual(counts["non_pesticide"], 514)
        self.assertEqual(self.summary["classification"]["pesticide_sample_results"], 45113 + 149345 + 61898 + 27480)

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
                self.assertNotIn("sierra", (feature["properties"].get("name") or "").lower().replace("sierra madre", ""))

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
        self.assertNotIn("water_monitoring_results", blob)
        for load in ingest.get("loads", []):
            if load.get("kind") != "water_tests":
                continue
            raw = load.get("state")
            states = raw if isinstance(raw, list) else ([raw] if raw else ["CA"])
            self.assertTrue(states, load)
            self.assertTrue(all(str(s).upper() != "CA" for s in states), load)

    def test_non_pesticides_negatives_and_one_site_per_system(self):
        banned = (
            "pcb", "aroclor", "phthalate", "adipate", "caffeine", "tcdd",
            "dinitrotoluene", "anthracene", "chrysene", "pyrene", "fluoranthene",
            "acenaphthylene", "naphthalene", "biphenyl", "sulfadimethoxine",
        )
        for data in self.files.values():
            for feature in data["features"]:
                for row in feature["properties"]["results"]:
                    name = str(row[1]).lower()
                    self.assertFalse(any(token in name for token in banned), name)
                    if row[3] not in (None, ""):
                        self.assertGreaterEqual(float(row[3]), 0)
        ca = self.files["CA"]["features"]
        pws = [f for f in ca if f["properties"].get("pwsid") == "CA3110010"]
        self.assertEqual(len(pws), 1)
        self.assertEqual(pws[0]["properties"]["n"], 5)
        nid = [f for f in ca if f["properties"].get("station_id") == "10472"]
        self.assertEqual(len(nid), 1)
        self.assertIn("2020 report", nid[0]["properties"]["location_note"])
        self.assertIn("Coordinates as reported", nid[0]["properties"]["location_note"])
        agencies = {f["properties"]["agency"] for f in ca}
        self.assertNotIn("PER", agencies)
        self.assertNotIn("CLERC", agencies)
        self.assertNotIn("PNSSNS", agencies)
        names = {f["properties"]["name"] for f in ca}
        self.assertIn("North Canyon Creek", names)
        self.assertNotIn("NRTCN", names)
        public_blob = json.dumps(self.files).lower() + (OUT / "README.md").read_text(encoding="utf-8").lower()
        self.assertNotIn("staging.water_monitoring_results", public_blob)
        self.assertNotIn("sierra valley", public_blob)

    def test_script_accepts_relative_paths(self):
        self.assertTrue((ROOT / "data/water-monitoring/build_public_extract.py").exists())
        summary = extract.build(
            ROOT / "data" / "water_tests",
            HERE / "iowa_usgs_field_replicate_lines.json",
            ROOT / "data/incoming/2026-12/cvrwqcb-pra279-wy2526/cvrwqcb-pra279-wy2526-stations.csv",
        )
        self.assertEqual(summary["shown"]["IA"]["results"], 37494 + 16640)
        self.assertGreater(summary["left_off"].get("non_pesticide_analyte_on_map", 0), 66)
        self.assertEqual(summary["negative_values_excluded"], 1)
        self.assertFalse((OUT / "summary.json").exists())
        preview = json.loads((OUT / "preview.json").read_text(encoding="utf-8"))
        self.assertEqual(preview["label"], "Water test results, not spraying")
        self.assertEqual(preview["record_type"], "water_pesticide_sample_preview_not_applications")

    def test_preview_matches_public_extract_and_omits_sample_rows(self):
        preview = json.loads((OUT / "preview.json").read_text(encoding="utf-8"))
        self.assertEqual(preview["label"], "Water test results, not spraying")
        self.assertEqual(set(preview["states"]), set(self.files))
        for state, data in self.files.items():
            info = preview["states"][state]
            features = data["features"]
            self.assertEqual(info["sites"], len(features))
            self.assertEqual(info["results"], sum(f["properties"]["n"] for f in features))
            self.assertEqual(len(info["points"]), len(features))
            expected = []
            lats = []
            lons = []
            for feature in features:
                lon, lat = feature["geometry"]["coordinates"][:2]
                expected.append([
                    round(float(lon), 5),
                    round(float(lat), 5),
                    1 if int(feature["properties"].get("n_detected") or 0) > 0 else 0,
                ])
                lats.append(round(float(lat), 5))
                lons.append(round(float(lon), 5))
            self.assertEqual(sorted(info["points"]), sorted(expected))
            self.assertEqual(info["bounds"], [min(lats), max(lats), min(lons), max(lons)])
            blob = json.dumps(info)
            self.assertNotIn("n_detected", blob)
            self.assertNotIn("station_id", blob)

    def test_followup_rows_are_scrubbed_and_keyed(self):
        rows = [r for r in self.rows if r.get("followup")]
        self.assertEqual(len({r["result_key"] for r in rows}), len(rows))
        for r in rows:
            self.assertRegex(r["source_path"], r"^(wqp|wqx3|ceden|surf|sdwis):[0-9a-f]{20}$")
            if r["detect_status"] in ("detect", "estimated_detect"):
                self.assertTrue(r["unit"])
            site_type = (r["sample_type"] or "").lower()
            if "well" in site_type or "test hole" in site_type:
                if r["station_name"].startswith("Monitoring well "):
                    self.assertEqual(r["state"], "MN")
                    continue
                self.assertEqual(r["station_name"], "Groundwater well")
                self.assertRegex(r["station_id"], r"^groundwater-well-[a-z]{2}-\d{3}$")
                self.assertTrue(r["sample_id"].startswith(r["station_id"]))
                self.assertEqual(round(float(r["latitude"]), 2), float(r["latitude"]))
                self.assertEqual(round(float(r["longitude"]), 2), float(r["longitude"]))
        names = " ".join({r["station_name"] or "" for r in rows}).lower()
        for word in ("adolf", "tawney", "preston mn 55965", "allotment"):
            self.assertIsNone(re.search(r"\b" + re.escape(word) + r"\b", names), word)
        self.assertFalse((HERE / "sites_privacy.csv").exists())

    def test_followup_media_and_held_rows(self):
        left = self.summary["left_off"]
        self.assertEqual(left["suspected_miscoded_nondetect"], 1286 + 55)
        self.assertEqual(left["wastewater_or_septic"], 458)
        self.assertEqual(left["unknown_medium"], 97)
        self.assertEqual(left["lab_extract_medium"], 14)
        self.assertEqual(left["unit_mixup"], 1 + 5)
        self.assertEqual(left["implausible_magnitude"], 1 + 28)
        media = set()
        for state in ("MN", "TX", "AL", "KS", "TN"):
            for f in self.files[state]["features"]:
                for row in f["properties"]["results"]:
                    media.add(row[5])
                    if row[5] == "Water":
                        self.assertNotIn("/kg", row[4].lower())
        self.assertEqual(media, {"Water", "Well water", "Spring water", "Rainwater", "Sediment", "Tissue"})
        ca_names = {f["properties"]["name"] for f in self.files["CA"]["features"]}
        self.assertNotIn("Watsonville Influent", ca_names)
        self.assertNotIn("Scotts Valley Effluent", ca_names)

    def test_iowa_sites_merge_and_files_stay_small(self):
        ids = [f["properties"]["station_id"] for f in self.files["IA"]["features"]]
        self.assertEqual(len(ids), len(set(ids)))
        palo = next(f for f in self.files["IA"]["features"] if f["properties"]["station_id"] == "USGS-05464420")
        self.assertEqual(palo["properties"]["agency"], "USGS Iowa")
        self.assertGreater(palo["properties"]["last"], "2026-01-01")
        for state in extract.STATE_BOUNDS:
            self.assertLess((OUT / f"{state.lower()}.geojson").stat().st_size, 4_000_000)

    def test_california_coast_sets(self):
        left = self.summary["left_off"]
        self.assertEqual(left["unclear_sample_type"], 301)
        self.assertEqual(left["placeholder_coordinates"], 209)
        rows = extract.load_followup_rows(extract.CA_COAST_PATH)
        self.assertEqual(len(rows), 61898)
        datasets = {r["dataset"] for r in rows}
        shown = [f for f in self.files["CA"]["features"] if f["properties"]["dataset"] in datasets]
        self.assertEqual(sum(f["properties"]["n"] for f in shown), 61898 - 570)
        for f in shown:
            for row in f["properties"]["results"]:
                self.assertNotEqual(row[2], "reported_zero")
                if row[2] in ("detect", "estimated_detect") and row[3] is not None:
                    self.assertGreater(float(row[3]), 0)
        systems = [f["properties"] for f in shown if f["properties"]["dataset"] == extract.SDWIS_DATASET]
        self.assertEqual(len(systems), 571)
        for p in systems:
            self.assertEqual(p["pwsid"], p["station_id"])
            self.assertIn("center of this water system's service area", p["location_note"])
            self.assertIn("January 2025", p["summary_note"])
            self.assertIn("untreated source water", p["summary_note"])
            analytes = [r[1] for r in p["results"]]
            self.assertEqual(len(analytes), len(set(analytes)))
            for r in p["results"]:
                self.assertEqual(r[4], "ug/L")
                self.assertGreaterEqual(r[0], "2025-01-01")
                self.assertGreaterEqual(r[6], 1)
        meta = self.files["CA"]["metadata"]
        self.assertIn("California Department of Pesticide Regulation", meta["attribution"])
        self.assertIn("State Water Resources Control Board", meta["attribution"])
        self.assertTrue(meta["coverage"])

    def test_border_rule(self):
        ks = {f["properties"]["station_id"] for f in self.files["KS"]["features"]}
        self.assertNotIn("MDNR-226/2.6", ks)
        self.assertIn("21NEB001_WQX-SLB1LBLUE000", ks)
        self.assertEqual(self.summary["left_off"]["neighbor_state_agency_on_border"], 11)
        tn = {f["properties"]["station_id"]: f["properties"] for f in self.files["TN"]["features"]}
        self.assertIn("state line with Virginia", tn["TDECWR_WQX-TNW000005596"]["location_note"])

    def test_indiana_set(self):
        rows = extract.load_followup_rows(extract.INDIANA_PATH)
        self.assertEqual(len(rows), 27480)
        self.assertEqual({r["state"] for r in rows}, {"IN"})
        left = self.summary["left_off"]
        self.assertEqual(left["suspected_spiked_sample"], 26)
        self.assertEqual(left["field_blank_contamination"], 19)
        shown = self.files["IN"]["features"]
        self.assertEqual(len(shown), 38)
        self.assertEqual(left["indiana_second_result_same_sample"], 1365)
        self.assertEqual(sum(f["properties"]["n"] for f in shown), 27480 - 73 - 1365)
        sites = {f["properties"]["station_id"]: f["properties"] for f in shown}
        self.assertIn("state line with Illinois", sites["INSTOR_WQX-15201"]["location_note"])
        self.assertIn("state line with Ohio", sites["INSTOR_WQX-9941"]["location_note"])
        self.assertIn("below the quantification limit", self.files["IN"]["metadata"]["coverage"])
        zionsville = [r for r in sites["INSTOR_WQX-2376"]["results"] if r[0] == "2026-04-14" and r[1] == "Atrazine"]
        self.assertEqual([(r[2], r[3], r[4]) for r in zionsville], [("detect", "44", "ng/L")])
        fallback = [r for r in sites["INSTOR_WQX-15201"]["results"] if r[0] == "2024-11-21" and r[1] == "Atrazine"]
        self.assertEqual([(r[3], r[4]) for r in fallback], [("0.54", "ug/L")])
        detected = [r for r in sites["INSTOR_WQX-1987"]["results"] if r[0] == "2024-05-02" and r[1] == "Atrazine"]
        self.assertEqual([(r[2], r[3], r[4]) for r in detected], [("detect", "1.2", "ug/L")])
        for p in sites.values():
            self.assertEqual(p["agency"], "Indiana Department of Environmental Management")
            seen = [(r[0], r[1]) for r in p["results"]]
            self.assertEqual(len(seen), len(set(seen)))
            for r in p["results"]:
                self.assertIn(r[2], ("detect", "estimated", "non_detect"))
                self.assertIn(r[4], ("ug/L", "ng/L"))
                self.assertGreaterEqual(r[0], "2024-01-01")
                if r[3] is not None:
                    self.assertGreater(float(r[3]), 0)
                    if r[4] == "ng/L":
                        self.assertLess(float(r[3]), 5000)


if __name__ == "__main__":
    unittest.main()
