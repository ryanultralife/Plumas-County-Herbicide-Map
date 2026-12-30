#!/usr/bin/env python3
"""Check spray-log totals against the Metrolink README and summary."""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "spray-logs"
README = ROOT / "data" / "incoming" / "2026-12" / "metrolink-2026-12-29" / "README.md"
SUMMARY = ROOT / "data" / "incoming" / "2026-12" / "metrolink-2026-12-29" / "normalize_summary.json"


def parse_readme_campaigns(text):
    rows = []
    in_table = False
    for line in text.splitlines():
        if line.startswith("| Campaign |"):
            in_table = True
            continue
        if in_table and line.startswith("|---"):
            continue
        if in_table and not line.startswith("|"):
            break
        if not in_table or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        dates = cells[1]
        first, last = [p.strip() for p in dates.split(" to ")]
        rows.append({
            "label": cells[0],
            "first": first,
            "last": last,
            "entries": int(cells[2].replace(",", "")),
            "mix_gallons": float(cells[3].replace(",", "")),
            "acres": float(cells[4].replace(",", "")),
        })
    return rows


def main():
    subprocess.check_call([sys.executable, str(ROOT / "build" / "gen_spray_logs.py")], cwd=ROOT)
    subprocess.check_call([sys.executable, str(ROOT / "build" / "gen_search_files.py")], cwd=ROOT)
    catalog = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    source = summary["sources"][0]
    totals = source["totals"]
    readme_rows = parse_readme_campaigns(README.read_text(encoding="utf-8"))
    norm = json.loads(SUMMARY.read_text(encoding="utf-8"))["spray_logs"]

    assert catalog["sources"][0]["id"] == "metrolink-row-2022-2026"
    assert totals["entries"] == 517, totals
    assert totals["mix_gallons"] == 551815, totals
    assert round(sum(r["entries"] for r in readme_rows), 2) == 517
    assert round(sum(r["mix_gallons"] for r in readme_rows), 2) == 551815
    assert round(sum(r["acres"] for r in readme_rows), 2) == totals["acres"]

    by_id = {row["id"]: row for row in source["campaigns"]}
    readme_to_id = {
        "2022 post-emergent": "2022-post",
        "2023 pre-emergent": "2023-pre",
        "2023 post-emergent": "2023-post",
        "2024 pre-emergent": "2024-pre",
        "2025 pre-emergent": "2025-pre",
        "Fall 2025 tracker": "2025-fall",
        "2026 pre-emergent": "2026-pre",
        "2026 off-track (WD214)": "2026-offtrack",
        "2026 post-emergent": "2026-post",
    }
    assert len(readme_rows) == 9
    for readme in readme_rows:
        match = readme_to_id[readme["label"]]
        got = by_id[match]
        expect = norm[match]
        assert got["entries"] == readme["entries"] == expect["logs"], (match, got, readme, expect)
        assert got["mix_gallons"] == readme["mix_gallons"] == expect["mix_gallons"], match
        assert got["acres"] == readme["acres"] == expect["acres"], match
        assert got["first"] == readme["first"] == expect["first"], match
        assert got["last"] == readme["last"] == expect["last"], match

    line_entries = sum(row["entries"] for row in source["lines"])
    line_gallons = round(sum(row["mix_gallons"] for row in source["lines"]), 2)
    line_acres = round(sum(row["acres"] for row in source["lines"]), 2)
    assert line_entries == totals["entries"]
    assert line_gallons == totals["mix_gallons"]
    assert line_acres == totals["acres"]

    with (DATA / "entries.csv").open(encoding="utf-8", newline="") as f:
        entries = list(csv.DictReader(f))
    assert len(entries) == 517
    assert list(entries[0]) == ["source_id", "campaign_id", "campaign", "date", "line", "acres", "mix_gallons"]
    assert "start_mp" not in entries[0] and "end_mp" not in entries[0]
    gallons = round(sum(float(r["mix_gallons"]) for r in entries), 2)
    acres = round(sum(float(r["acres"]) for r in entries), 2)
    assert gallons == 551815
    assert acres == totals["acres"]

    page = (ROOT / "spray-logs" / "index.html").read_text(encoding="utf-8")
    assert "551,815" in page
    assert "517" in page
    assert "diluted spray" in page
    assert "not part of the spray totals" in page
    assert "March 2026 pre-emergent" in page
    assert "Product amounts for this campaign are counted in the site spray totals" in page
    assert "start_mp" not in page and "milepost" in page.lower()
    assert not re.search(r"\bMP\s*\d", page)
    print("spray log totals match the README")


if __name__ == "__main__":
    main()
