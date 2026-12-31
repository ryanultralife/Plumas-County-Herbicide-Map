import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import daily_map_rebuild as dmr


class DailyMapRebuildTests(unittest.TestCase):
    def test_holds_config_valid_and_public(self):
        cfg = dmr.load_config()
        self.assertEqual(cfg["schema_version"], 1)
        excluded = {e["source"] for e in cfg["exclude_sources"]}
        frozen = {e["source"] for e in cfg["frozen_staged_sources"]}
        self.assertIn("cpra-madera-ag", excluded)
        self.assertIn("cpra-mariposa-ag-pur", excluded)
        self.assertIn("pur", frozen)
        self.assertIn("cpra-nevada-ag", frozen)
        self.assertNotIn("cpra-sonoma-ag", excluded)
        self.assertNotIn("cpra-sonoma-ag", frozen)

        # Verify Northern Sierra 2023 staged cell deltas sum exactly and contain no private fields
        deltas = cfg["staged_cell_deltas"]
        self.assertEqual(len(deltas), 1)
        ns = deltas[0]
        self.assertEqual(ns["id"], "ns-2023-extract-duplicates-20261231")
        self.assertEqual(len(ns["cells"]), 55)
        self.assertEqual(sum(c["n"] for c in ns["cells"]), 646)
        self.assertAlmostEqual(sum(c["lbs"] for c in ns["cells"]), 18515.8, places=1)
        for cell in ns["cells"]:
            for forbidden_key in ("owner", "owners", "app_id", "product"):
                self.assertNotIn(forbidden_key, cell)
        raw = json.dumps(cfg)
        self.assertIsNone(re.search(r"/(?:var|workspace|home)/|@", raw))

    def test_dry_run_sql_generation(self):
        cfg = dmr.load_config()
        sql = dmr.build_dry_run_sql(cfg, held_table_exists=False, applied_delta_ids=set())
        self.assertIn("cpra-madera-ag", sql)
        self.assertIn("cpra-mariposa-ag-pur", sql)
        self.assertIn("cpra-nevada-ag", sql)
        self.assertIn("frozen_adjusted", sql)
        self.assertIn("staged_deltas", sql)
        self.assertNotIn("CREATE TABLE", sql)
        self.assertNotIn("DROP MATERIALIZED VIEW", sql)

    def test_apply_sql_generation_and_idempotency(self):
        cfg = dmr.load_config()
        sql_first = dmr.build_apply_sql(cfg, held_table_exists=True, applied_delta_ids=set())
        self.assertIn("staging.map_held_app_ids", sql_first)
        self.assertIn("ns-2023-extract-duplicates-20261231", sql_first)
        self.assertIn("GRANT SELECT ON public.map_agg TO anon", sql_first)

        sql_second = dmr.build_apply_sql(
            cfg,
            held_table_exists=False,
            applied_delta_ids={"ns-2023-extract-duplicates-20261231"},
        )
        self.assertNotIn("ns-2023-extract-duplicates-20261231", sql_second)
        self.assertIn("WHERE false", sql_second)

    def test_full_rebuild_mode_when_no_frozen_sources(self):
        cfg = dmr.load_config()
        cfg["frozen_staged_sources"] = []
        cfg["staged_cell_deltas"] = []
        sql = dmr.build_dry_run_sql(cfg)
        self.assertNotIn("frozen_adjusted", sql)
        self.assertIn("SELECT * FROM live_stage", sql)

    def test_cli_print_sql_dry_run(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "daily_map_rebuild.py"), "--print-sql", "--dry-run"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("next_stage", r.stdout)


if __name__ == "__main__":
    unittest.main()
