#!/usr/bin/env python3
"""Check spray-log totals against the Metrolink README and summary."""
import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "spray-logs"
README = ROOT / "data" / "incoming" / "2026-12" / "metrolink-2026-12-29" / "README.md"
SUMMARY = ROOT / "data" / "incoming" / "2026-12" / "metrolink-2026-12-29" / "normalize_summary.json"
METROLINK_ID = "metrolink-row-2022-2026"
MARCH_NOTE = (
    "A separate contractor record for this campaign gives product amounts, "
    "which are kept in SprayMap's records. The gallons and acres here are not added to them."
)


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


def source_by_id(items, source_id):
    for item in items:
        if item.get("id") == source_id:
            return item
    raise AssertionError(f"missing source {source_id}")


def test_second_source():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        data = root / "data" / "spray-logs"
        data.mkdir(parents=True)
        (root / "logs.csv").write_text(
            "day,road,acres,gallons\n"
            "2024-05-01,North,10,400\n"
            "2024-05-02,South,2.5,100\n"
            "2024-05-02,North,10,400\n",
            encoding="utf-8",
        )
        (data / "sources.json").write_text(json.dumps({
            "about": "temporary second source",
            "sources": [{
                "id": "county-roads-2024",
                "title": "County roadside spray logs, 2024",
                "agency": "Example County",
                "source_note": "Example county spray logs.",
                "input": "logs.csv",
                "line_label": "Road",
                "columns": {
                    "date": "day",
                    "line": "road",
                    "acres": "acres",
                    "mix_gallons": "gallons",
                },
            }],
        }), encoding="utf-8")
        subprocess.check_call(
            [sys.executable, str(ROOT / "build" / "gen_spray_logs.py"), "--root", str(root)],
            cwd=ROOT,
        )
        summary = json.loads((data / "summary.json").read_text(encoding="utf-8"))
        source = source_by_id(summary["sources"], "county-roads-2024")
        assert source["line_label"] == "Road"
        assert source["totals"]["entries"] == 3
        assert source["totals"]["acres"] == 22.5
        assert source["totals"]["mix_gallons"] == 900
        assert len(source["campaigns"]) == 1
        assert source["campaigns"][0]["id"] == "county-roads-2024"
        assert {row["line"] for row in source["lines"]} == {"North", "South"}
        page = (root / "spray-logs" / "index.html").read_text(encoding="utf-8")
        assert "By road" in page
        assert "By line" not in page
        with (data / "entries.csv").open(encoding="utf-8", newline="") as f:
            entries = list(csv.DictReader(f))
        assert len(entries) == 3
        assert all(row["source_id"] == "county-roads-2024" for row in entries)
        assert all(row["campaign_id"] == "county-roads-2024" for row in entries)


def main():
    subprocess.check_call([sys.executable, str(ROOT / "build" / "gen_spray_logs.py")], cwd=ROOT)
    subprocess.check_call([sys.executable, str(ROOT / "build" / "gen_search_files.py")], cwd=ROOT)
    catalog = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    source = source_by_id(summary["sources"], METROLINK_ID)
    catalog_source = source_by_id(catalog["sources"], METROLINK_ID)
    totals = source["totals"]
    readme_rows = parse_readme_campaigns(README.read_text(encoding="utf-8"))
    norm = json.loads(SUMMARY.read_text(encoding="utf-8"))["spray_logs"]

    assert catalog_source["id"] == METROLINK_ID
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
        entries = [row for row in csv.DictReader(f) if row["source_id"] == METROLINK_ID]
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
    assert "Acre totals add up every entry, so ground treated more than once is counted each time." in page
    assert "March 2026 pre-emergent" in page
    assert MARCH_NOTE in page
    assert "This release is partial." in page
    assert page.count("December 29, 2026") == 1
    assert "Mileposts are not mapped" not in page
    assert "counted in the site spray totals" not in page
    assert "start_mp" not in page
    assert not re.search(r"\bMP\s*\d", page)
    test_second_source()
    print("spray log totals match the README")


if __name__ == "__main__":
    main()
