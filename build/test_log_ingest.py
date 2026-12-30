#!/usr/bin/env python3
"""Checks for build/log_ingest.py and California filtering of data/ingest_log.json."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "build" / "log_ingest.py"
LOG = ROOT / "data" / "ingest_log.json"
sys.path.insert(0, str(ROOT / "build"))
import log_ingest  # noqa: E402


class LogIngestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.path = self.tmp / "ingest_log.json"
        shutil.copy(LOG, self.path)
        self.env = os.environ.copy()
        self.env["INGEST_LOG_PATH"] = str(self.path)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_log(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=ROOT,
            env=self.env,
            capture_output=True,
            text=True,
        )

    def load(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def test_california_cli_still_requires_county_and_appends(self):
        before = len(self.load()["loads"])
        missing = self.run_log(
            "--kind", "applications", "--source", "Test", "--summary", "Test row."
        )
        self.assertNotEqual(missing.returncode, 0)
        ok = self.run_log(
            "--county", "Placer", "--county", "Nevada", "--kind", "applications",
            "--source", "CLI compatibility check", "--rows", "25062",
            "--summary", "25,062 Placer and Nevada 2022 application rows.",
            "--date", "2026-09-19",
        )
        self.assertEqual(ok.returncode, 0, ok.stderr)
        log = self.load()
        self.assertEqual(len(log["loads"]), before + 1)
        row = next(r for r in log["loads"] if r["source"] == "CLI compatibility check")
        self.assertEqual(row["counties"], ["Placer", "Nevada"])
        self.assertNotIn("state", row)

    def test_out_of_state_county_optional_and_idempotent(self):
        args = [
            "--state", "OR", "--kind", "other",
            "--source", "Oregon Department of Forestry FERNS forestry notifications, 2014-2019",
            "--rows", "14521", "--unit", "notifications",
            "--summary", "14,521 distinct forestry notifications of planned operations.",
            "--link", "/states/oregon/", "--staging-source-id", "9001",
            "--date", "2026-12-23",
        ]
        first = self.run_log(*args)
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.run_log(*args)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("already logged", second.stdout)
        matches = [r for r in self.load()["loads"] if r.get("staging_source_id") == 9001]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["state"], "OR")
        self.assertEqual(matches[0]["counties"], [])
        self.assertEqual(matches[0]["link"], "/states/oregon/")

    def test_multi_state_and_multiple_staging_ids(self):
        ok = self.run_log(
            "--state", "ND", "--state", "MN", "--kind", "applications",
            "--source", "Cass County Vector Control mosquito applications, 2022-2026",
            "--rows", "20779", "--unit", "applications",
            "--summary", "20,779 mosquito applications in North Dakota and Minnesota.",
            "--link", "/states/north-dakota/",
            "--staging-source-id", "9175",
            "--date", "2026-12-28",
        )
        self.assertEqual(ok.returncode, 0, ok.stderr)
        row = next(r for r in self.load()["loads"] if r.get("staging_source_id") == 9175)
        self.assertEqual(row["state"], ["ND", "MN"])
        multi = self.run_log(
            "--state", "NC", "--kind", "applications",
            "--source", "Great Smoky Mountains National Park treatments, North Carolina side",
            "--rows", "8377", "--unit", "treated trees",
            "--summary", "8,377 treated tree points on the North Carolina side.",
            "--link", "/states/north-carolina/",
            "--staging-source-id", "9172", "--staging-source-id", "9173", "--staging-source-id", "9174",
            "--date", "2026-12-28",
        )
        self.assertEqual(multi.returncode, 0, multi.stderr)
        row = next(r for r in self.load()["loads"] if r.get("staging_source_id") == [9172, 9173, 9174])
        self.assertEqual(row["staging_source_id"], [9172, 9173, 9174])
        again = self.run_log(
            "--state", "NC", "--kind", "applications",
            "--source", "repeat", "--summary", "repeat",
            "--staging-source-id", "9173", "--date", "2026-12-28",
        )
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("already logged", again.stdout)

    def test_existing_california_entries_have_no_state_or_are_california(self):
        log = json.loads(LOG.read_text(encoding="utf-8"))
        for row in log["loads"]:
            if "state" not in row:
                self.assertTrue(row.get("counties"), row)
                self.assertTrue(log_ingest.is_california_load(row))
            elif log_ingest.is_california_load(row):
                self.assertTrue(row.get("counties"), row)

    def test_out_of_state_backfill_is_public_and_classified(self):
        log = json.loads(LOG.read_text(encoding="utf-8"))
        outside = [r for r in log["loads"] if not log_ingest.is_california_load(r)]
        self.assertGreaterEqual(len(outside), 60)
        kinds = {}
        blob = json.dumps(outside)
        self.assertNotRegex(blob, r"#\d{3}")
        self.assertNotIn("PR ", blob)
        for row in outside:
            kinds[row["kind"]] = kinds.get(row["kind"], 0) + 1
            self.assertIn(row["kind"], log["kinds"])
            self.assertTrue(row.get("source"))
            self.assertTrue(row.get("summary"))
            self.assertNotIn("(", row.get("unit") or "")
            if row["kind"] != "applications":
                self.assertFalse(row["kind"] == "applications")
        self.assertIn("water_tests", kinds)
        self.assertIn("state_figures", kinds)
        self.assertIn("other", kinds)
        other_sources = " ".join(r["source"] for r in outside if r["kind"] == "other")
        self.assertIn("FERNS", other_sources)
        self.assertIn("permit", other_sources.lower())
        figures = [r for r in outside if r["kind"] == "state_figures"]
        self.assertTrue(figures)
        self.assertTrue(all(r.get("unit") == "chemicals" for r in figures))
        apps = [r for r in outside if r["kind"] == "applications"]
        self.assertTrue(all("permit" not in r["source"].lower() for r in apps))
        self.assertTrue(all("notification" not in r["source"].lower() for r in apps))
        self.assertTrue(all("planned" not in r["source"].lower() for r in apps))
        self.assertTrue(all("designated" not in r["source"].lower() for r in apps))


if __name__ == "__main__":
    unittest.main()
