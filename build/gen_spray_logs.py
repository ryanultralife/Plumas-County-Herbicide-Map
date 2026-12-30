#!/usr/bin/env python3
"""Build the public spray-log table from data/spray-logs/sources.json.

Each source is a CSV of log entries with acres and gallons of spray mix, and
no product amounts. The generator writes a public entry list, a summary, and
spray-logs/index.html. These figures stay out of application and spray totals.

    python3 build/gen_spray_logs.py
    python3 build/gen_search_files.py
"""
from __future__ import annotations

import argparse
import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "spray-logs"
PAGE = ROOT / "spray-logs" / "index.html"
SITE = "https://www.spraymapca.org"
REQUIRED = ("date", "line", "acres", "mix_gallons")


def esc(value):
    return html.escape(str(value), quote=False)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(value):
    if value is None or str(value).strip() == "":
        raise ValueError("missing number")
    return round(float(value), 2)


def fmt_num(value):
    n = round(float(value), 2)
    if abs(n - round(n)) < 1e-9:
        return f"{int(round(n)):,}"
    text = f"{n:,.2f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def fmt_day(iso):
    year, month, day = iso.split("-")
    months = "January February March April May June July August September October November December".split()
    return f"{months[int(month) - 1]} {int(day)}, {year}"


def fmt_span(first, last):
    if not first:
        return "Date not recorded"
    if first == last:
        return fmt_day(first)
    return f"{fmt_day(first)} to {fmt_day(last)}"


def campaign_meta(source, campaign_id):
    meta = (source.get("campaigns") or {}).get(campaign_id) or {}
    label = meta.get("label") or campaign_id or source["title"]
    return label, meta.get("note") or ""


def load_source(source, root=ROOT):
    path = root / source["input"]
    columns = source["columns"]
    for field in REQUIRED:
        if field not in columns:
            raise ValueError(f"{source['id']}: missing column map for {field}")
    rows = []
    for raw in read_csv(path):
        campaign_id = (raw.get(columns["campaign"]) or "").strip() if "campaign" in columns else ""
        if not campaign_id:
            campaign_id = source["id"]
        date = (raw.get(columns["date"]) or "").strip()
        line = (raw.get(columns["line"]) or "").strip()
        if not date or not line:
            raise ValueError(f"{source['id']}: entry missing date or line")
        label, note = campaign_meta(source, campaign_id)
        rows.append({
            "source_id": source["id"],
            "campaign_id": campaign_id,
            "campaign": label,
            "campaign_note": note,
            "date": date,
            "line": line,
            "acres": num(raw.get(columns["acres"])),
            "mix_gallons": num(raw.get(columns["mix_gallons"])),
        })
    if not rows:
        raise ValueError(f"{source['id']}: no log entries")
    return rows


def add_row(bucket, row):
    bucket["entries"] += 1
    bucket["acres"] = round(bucket["acres"] + row["acres"], 2)
    bucket["mix_gallons"] = round(bucket["mix_gallons"] + row["mix_gallons"], 2)
    if not bucket["first"] or row["date"] < bucket["first"]:
        bucket["first"] = row["date"]
    if not bucket["last"] or row["date"] > bucket["last"]:
        bucket["last"] = row["date"]


def empty_bucket():
    return {"entries": 0, "acres": 0.0, "mix_gallons": 0.0, "first": "", "last": ""}


def summarize(source, rows):
    totals = empty_bucket()
    campaigns = {}
    lines = {}
    notes = {}
    for row in rows:
        add_row(totals, row)
        camp = campaigns.setdefault(row["campaign_id"], empty_bucket())
        add_row(camp, row)
        camp["id"] = row["campaign_id"]
        camp["label"] = row["campaign"]
        if row["campaign_note"]:
            notes[row["campaign_id"]] = row["campaign_note"]
            camp["note"] = row["campaign_note"]
        line = lines.setdefault(row["line"], empty_bucket())
        add_row(line, row)
        line["line"] = row["line"]
    campaign_rows = sorted(campaigns.values(), key=lambda r: (r["first"], r["label"]))
    line_rows = sorted(lines.values(), key=lambda r: r["line"].lower())
    return {
        "id": source["id"],
        "title": source["title"],
        "agency": source["agency"],
        "place": source.get("place") or "",
        "released": source.get("released") or "",
        "source_note": source.get("source_note") or "",
        "line_label": source.get("line_label") or "Line",
        "totals": totals,
        "campaigns": campaign_rows,
        "lines": line_rows,
    }


def write_entries(rows, data=DATA):
    path = data / "entries.csv"
    fields = ["source_id", "campaign_id", "campaign", "date", "line", "acres", "mix_gallons"]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in fields})
    return path


def table(headers, body_rows, total_row):
    head = "".join(f"<th scope=\"col\">{esc(h)}</th>" for h in headers)
    body = []
    for cells, note in body_rows:
        tds = "".join(
            f"<th scope=\"row\">{esc(cells[0])}</th>" if i == 0 else f"<td>{esc(c)}</td>"
            for i, c in enumerate(cells)
        )
        body.append(f"<tr>{tds}</tr>")
        if note:
            body.append(
                f"<tr class=\"note-row\"><td colspan=\"{len(headers)}\">{esc(note)}</td></tr>"
            )
    tot = "".join(
        f"<th scope=\"row\">{esc(total_row[0])}</th>" if i == 0 else f"<td>{esc(c)}</td>"
        for i, c in enumerate(total_row)
    )
    return (
        "<div class=\"tablewrap\"><table><thead><tr>"
        + head
        + "</tr></thead><tbody>"
        + "".join(body)
        + f"<tr class=\"tot\">{tot}</tr></tbody></table></div>"
    )


def source_html(summary):
    totals = summary["totals"]
    line_label = summary["line_label"]
    campaign_table = table(
        ["Campaign", "Dates", "Entries", "Acres", "Gallons of mix"],
        [
            (
                [
                    row["label"],
                    fmt_span(row["first"], row["last"]),
                    fmt_num(row["entries"]),
                    fmt_num(row["acres"]),
                    fmt_num(row["mix_gallons"]),
                ],
                row.get("note") or "",
            )
            for row in summary["campaigns"]
        ],
        [
            "All campaigns",
            fmt_span(totals["first"], totals["last"]),
            fmt_num(totals["entries"]),
            fmt_num(totals["acres"]),
            fmt_num(totals["mix_gallons"]),
        ],
    )
    line_table = table(
        [line_label, "Dates", "Entries", "Acres", "Gallons of mix"],
        [
            (
                [
                    row["line"],
                    fmt_span(row["first"], row["last"]),
                    fmt_num(row["entries"]),
                    fmt_num(row["acres"]),
                    fmt_num(row["mix_gallons"]),
                ],
                "",
            )
            for row in summary["lines"]
        ],
        [
            "All lines",
            fmt_span(totals["first"], totals["last"]),
            fmt_num(totals["entries"]),
            fmt_num(totals["acres"]),
            fmt_num(totals["mix_gallons"]),
        ],
    )
    place = f" {esc(summary['place'])}." if summary.get("place") else ""
    return f"""<section class="card" id="{esc(summary['id'])}">
<h2>{esc(summary['title'])}</h2>
<p class="sub">{esc(summary['agency'])}.{place}</p>
<p>{esc(summary['source_note'])} {fmt_num(totals['entries'])} log entries, {fmt_num(totals['acres'])} acres, and {fmt_num(totals['mix_gallons'])} gallons of spray mix.</p>
<h3>By campaign</h3>
{campaign_table}
<h3>By {esc(line_label.lower())}</h3>
{line_table}
</section>"""


def page_html(summaries):
    sources = "\n".join(source_html(s) for s in summaries)
    desc = (
        "Public spray logs that record acres and gallons of spray mix, with no product amounts. "
        "Gallons of mix are diluted spray, not product or active-ingredient amounts. "
        "These logs are not part of the spray totals."
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Spray logs with acres and gallons of mix | SprayMap</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="Spray logs with acres and gallons of mix | SprayMap">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/spray-logs/">
<meta property="og:image" content="{SITE}/og.png?v=20m">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Spray logs with acres and gallons of mix | SprayMap">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/og.png?v=20m">
<meta property="og:site_name" content="SprayMap California">
<link rel="canonical" href="{SITE}/spray-logs/">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='14' fill='%232E5E3A'/%3E%3Ccircle cx='16' cy='14' r='6' fill='%23ff5a1f'/%3E%3Crect x='14.5' y='19' width='3' height='8' rx='1.5' fill='%23fff'/%3E%3C/svg%3E">
<style>
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0;background:#f4f6f4;color:#222;font-family:Arial,Helvetica,sans-serif}}
a{{color:#2E5E3A}}
.top{{position:sticky;top:0;z-index:10;display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:46px;padding:0 14px;background:#2E5E3A;color:#cfe3d2;box-shadow:0 2px 6px rgba(0,0,0,.3)}}
.brand{{color:#fff;font-weight:bold;text-decoration:none;letter-spacing:.04em}}
.top nav{{display:flex;flex-wrap:wrap;align-items:center;gap:12px}}
.top nav a{{color:#cfe3d2;text-decoration:none;font:bold 13px Arial,Helvetica,sans-serif}}
.top nav a:hover,.top nav a:focus-visible,.brand:focus-visible{{color:#fff}}
.top nav a:focus-visible,.brand:focus-visible{{outline:3px solid #fd8d3c;outline-offset:3px}}
.wrap{{max-width:860px;margin:0 auto;padding:22px 16px 56px}}
h1{{margin:0 0 8px;font-size:26px;line-height:1.2;color:#1d3f27}}
.lead{{margin:0 0 16px;font-size:15px;line-height:1.55;color:#333}}
.banner{{background:#fff7e6;border:1px solid #ffd591;border-left:4px solid #fd8d3c;border-radius:8px;padding:10px 12px;margin:0 0 16px;font-size:14px;color:#5c3b00;line-height:1.45}}
.card{{background:#fff;border-radius:10px;box-shadow:0 1px 4px rgba(0,0,0,.12);padding:14px;margin-bottom:16px}}
.card h2{{margin:0 0 4px;font-size:17px;color:#1d3f27}}
.card h3{{margin:16px 0 8px;font-size:14px;color:#2E5E3A}}
.card p{{font-size:14px;line-height:1.5;margin:6px 0}}
.card p.sub{{margin:0 0 10px;color:#777;font-size:13px}}
.tablewrap{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}}
th,td{{border:1px solid #dcdcdc;padding:5px 7px;text-align:right;vertical-align:top}}
th{{background:#2E5E3A;color:#fff}}
td:first-child,th:first-child,tbody th{{text-align:left}}
tbody th{{background:#fff;color:#222;font-weight:normal}}
tr.tot td,tr.tot th{{font-weight:bold;background:#eef3ee;color:#1d3f27}}
tr.note-row td{{text-align:left;background:#fff7e6;color:#5c3b00;font-size:12.5px;line-height:1.45}}
.note{{font-size:12px;color:#666;margin-top:8px;line-height:1.45}}
footer{{margin-top:8px;font-size:13px;color:#667;line-height:1.5}}
@media(max-width:640px){{
  h1{{font-size:22px}}
  .wrap{{padding:16px 12px 44px}}
  table{{font-size:12px}}
  th,td{{padding:5px 6px}}
}}
</style>
</head>
<body>
<header class="top">
<a class="brand" href="/">SprayMap</a>
<nav>
<a href="/">Map</a>
<a href="/?tab=raw">Source data</a>
<a href="/spray-logs/">Spray logs</a>
</nav>
</header>
<main class="wrap">
<h1>Spray logs with acres and gallons of mix</h1>
<p class="lead">These records list acres treated and gallons of spray mix. They do not list product amounts.</p>
<p class="banner"><b>Gallons of mix are diluted spray</b>, not product amounts and not active-ingredient amounts. These logs are not part of the spray totals on the map or in Data &amp; Trends. Acre totals add up every entry, so ground treated more than once is counted each time.</p>
{sources}
<p class="note">Download the log entries as <a href="/data/spray-logs/entries.csv">entries.csv</a>. Line names are the location groups written in the source.</p>
<footer>
<p><a href="/">Back to the map</a> · <a href="/?tab=raw">Source data and records requests</a> · <a href="/license/">License</a></p>
</footer>
</main>
</body>
</html>
"""


def generate(root=ROOT, data=None, page=None):
    data = Path(data) if data else root / "data" / "spray-logs"
    page = Path(page) if page else root / "spray-logs" / "index.html"
    catalog = read_json(data / "sources.json")
    all_rows = []
    summaries = []
    for source in catalog["sources"]:
        rows = load_source(source, root=root)
        all_rows.extend(rows)
        summaries.append(summarize(source, rows))
    write_entries(all_rows, data=data)
    summary = {
        "about": catalog["about"],
        "sources": summaries,
    }
    (data / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(page_html(summaries), encoding="utf-8")
    return summaries, all_rows


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the public spray-log table.")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--page", type=Path)
    args = parser.parse_args(argv)
    summaries, all_rows = generate(root=args.root, data=args.data_dir, page=args.page)
    if len(summaries) == 1:
        totals = summaries[0]["totals"]
        print(f"{summaries[0]['id']}: {totals['entries']} entries, {totals['acres']} acres, {totals['mix_gallons']} gallons of mix")
    else:
        print(f"{len(summaries)} sources, {len(all_rows)} entries")
    page = args.page or (args.root / "spray-logs" / "index.html")
    try:
        print(f"wrote {page.relative_to(args.root)}")
    except ValueError:
        print(f"wrote {page}")


if __name__ == "__main__":
    main()
