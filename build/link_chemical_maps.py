#!/usr/bin/env python3
"""Insert chemical-map links on existing state pages without changing preview images."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = json.loads((ROOT / "data" / "chemical_links_index.json").read_text())
CHEM_NAMES = {
    "atrazine": "Atrazine",
    "glyphosate": "Glyphosate",
    "2-4-d": "2,4-D",
    "paraquat": "Paraquat",
    "dicamba": "Dicamba",
    "glufosinate": "Glufosinate",
    "triclopyr": "Triclopyr",
    "simazine": "Simazine",
}
SLUG_TO_ABBR = {v["slug"]: k for k, v in INDEX["states"].items()}

STYLE = (
    "<style>.chem-maps{margin-top:22px;background:#111a2b;border:1px solid #1f2a3d;border-radius:12px;padding:16px 18px}"
    ".chem-maps h2{font-size:18px;margin:0 0 4px}.chem-maps p{margin:0 0 12px;font-size:14px;color:#9da7b3}"
    ".chem-maps ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}"
    ".chem-maps a{display:inline-block;border:1px solid #30363d;border-radius:8px;padding:7px 10px;text-decoration:none;color:#e6edf3;background:#0d1526}"
    ".chem-maps a:hover{border-color:#3fb950}</style>"
)


def section_for(slug: str) -> str:
    abbr = SLUG_TO_ABBR.get(slug)
    links = []
    if abbr in ("AK", "HI") or not abbr:
        live = {p["chem"] for p in INDEX["pages"] if p.get("state") == abbr}
        if abbr == "HI" and live:
            note = "Hawaii pages for atrazine, paraquat, and simazine show figures published by the state. The other chemicals open the national maps."
        else:
            note = "USGS county estimates used on these chemical maps cover the 48 contiguous states. Open a national chemical map."
        for chem, name in CHEM_NAMES.items():
            if chem in live:
                links.append(f'<li><a href="/states/{slug}/chemicals/{chem}/">{name}</a></li>')
            else:
                links.append(f'<li><a href="/chemicals/{chem}/">{name}</a></li>')
    elif abbr == "CA":
        note = "California chemical maps use CDPR reported use."
        for chem, name in CHEM_NAMES.items():
            links.append(f'<li><a href="/chemicals/{chem}/california/">{name}</a></li>')
    else:
        note = "Each chemical map has its own page and preview image. Figures are USGS estimates of farm use, not spray records."
        live = {p["chem"] for p in INDEX["pages"] if p.get("state") == abbr}
        for chem, name in CHEM_NAMES.items():
            if chem in live:
                links.append(f'<li><a href="/states/{slug}/chemicals/{chem}/">{name}</a></li>')
            else:
                links.append(f'<li><a href="/chemicals/{chem}/">{name} (national)</a></li>')
    return (
        STYLE
        + '<section class="chem-maps" id="chemical-maps"><h2>Chemical maps</h2><p>'
        + note
        + "</p><ul>"
        + "".join(links)
        + "</ul></section>"
    )


def patch_file(path: Path, slug: str | None):
    text = path.read_text(encoding="utf-8")
    if 'id="chemical-maps"' in text:
        return False
    block = section_for(slug) if slug else (
        STYLE
        + '<section class="chem-maps" id="chemical-maps"><h2>Chemical maps</h2>'
        + "<p>Shareable county maps for atrazine, glyphosate, 2,4-D, paraquat, dicamba, glufosinate, triclopyr and simazine. "
        + 'Each page has its own preview image. <a href="/chemicals/">Open the chemical maps</a>.</p>'
        + '<p><a href="/chemicals/atrazine/california/">California atrazine</a> · '
        + '<a href="/chemicals/glyphosate/california/">California glyphosate</a> · '
        + '<a href="/chemicals/">All chemical maps</a></p></section>'
    )
    if "<footer" not in text:
        raise SystemExit(f"no footer in {path}")
    text = text.replace("<footer", block + "<footer", 1)
    if slug == "oregon" and "html.embed .chem-maps" not in text:
        text = text.replace(
            "html.embed [data-farm-use],html.embed [data-fee-pins]{display:none!important}",
            "html.embed [data-farm-use],html.embed [data-fee-pins]{display:none!important}\nhtml.embed .chem-maps{display:none!important}",
        )
    path.write_text(text, encoding="utf-8")
    return True


def main():
    n = 0
    for path in sorted((ROOT / "states").glob("*/index.html")):
        if patch_file(path, path.parent.name):
            n += 1
    if patch_file(ROOT / "states" / "index.html", None):
        n += 1
    print("patched", n, "pages")


if __name__ == "__main__":
    main()
