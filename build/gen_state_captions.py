#!/usr/bin/env python3
"""Refresh static summaries, captions and descriptions on twelve state pages.

Reads only the same public, prepared state documents that the interactive state pages read.
Each source has its own entry because the sources count different things. Existing entries for
notifications, permits and other records are preserved.

    python3 build/gen_state_captions.py                  write the ten pages not affected by the
                                                         December 31, 2026 load
    python3 build/gen_state_captions.py --after-load     write Illinois and Vermont, only after that
                                                         load and registration have rebuilt both states

Add --check to fail when a page is out of date, or --dry-run to show which pages would change.
Safe to run twice. This script never rebuilds database documents and never publishes anything.
"""
import argparse
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def src(key, title, unit, plural, detail, kind='treated', filings=False):
    return dict(key=key, title=title, unit=unit, plural=plural, detail=detail, kind=kind, filings=filings)


# Each entry: state code -> page slug and the additional sources shown on that page.
PAGES = {
    'OR': ('oregon', [
        src('or_oda_noxious_weed_pars_2020_2026', 'Oregon Department of Agriculture weed treatments',
            'application', 'applications', 'Completed herbicide applications to control weeds, on the ground and in water.'),
    ]),
    'IL': ('illinois', [
        src('il_tollway_roadside_spraying_tasks_2020_2026', 'Illinois Tollway roadside spraying',
            'spraying task', 'spraying tasks', 'Completed roadside spraying, recorded by the section of road maintained.'),
    ]),
    'RI': ('rhode-island', [
        src('ri_barrington_town_herbicide_fertilizer_2023_2024', 'Town of Barrington field treatments',
            'application', 'applications', 'Herbicide mixed with fertilizer on town fields, transcribed from scanned town records.'),
        src('ri_charlestown_ninigret_park_mosquito_tick_2026', 'Town of Charlestown mosquito and tick treatments',
            'treatment', 'treatments', 'Mosquito and tick control at Ninigret Park. The product is not listed.'),
    ]),
    'NE': ('nebraska', [
        src('ne_lower_elkhorn_nrd_herbicide_applications_2024_2026', 'Lower Elkhorn Natural Resources District herbicide treatments',
            'application', 'applications', 'Includes treatments by district crews and a contractor using a drone.'),
    ]),
    'NV': ('nevada', [
        src('nv_washoe_county_roads_vegetation_work_orders_2020_2026', 'Washoe County roadside weed and vegetation work',
            'work order', 'work orders', 'Road maintenance work orders that show spraying. These are work orders and are not counted as individual applications.'),
        src('nv_washoe_county_parks_pesticide_annual_fy2024_2026', 'Washoe County parks pesticide use',
            'annual summary', 'annual summaries', 'One summary for each parks district and fiscal year. These are yearly totals, not individual applications.',
            kind='summary'),
    ]),
    'ID': ('idaho', [
        src('id_meridian_city_herbicide_work_orders', 'City of Meridian herbicide work',
            'work record', 'work records', 'Water and wastewater weed control. A group project counts once, not once for each site. These are work orders and projects, not a separate count of applications.'),
    ]),
    'LA': ('louisiana', [
        src('la_st_tammany_parish_structural_pest_control_2026', 'St. Tammany Parish building pest control',
            'service report', 'service reports', 'Pest control at parish buildings, listed separately from outdoor spraying.'),
    ]),
    'IA': ('iowa', [
        src('ia_hancock_county_contractor_spray_logs_2026', 'Hancock County road brush and ditch spraying',
            'spray log entry', 'spray log entries', 'Contractor spray log, rated medium confidence. Gallons in the log are spray mix, not amounts of pesticide product.'),
    ]),
    'VT': ('vermont', [
        src('vt_rutland_city_knotweed_application_2026', 'City of Rutland knotweed treatment',
            'application', 'applications', 'Transcribed from a handwritten report, with medium confidence.'),
    ]),
    'MN': ('minnesota', [
        src('mn_brown_county_spray_records_2025_2026', 'Brown County ditch and park spraying',
            'spray record', 'spray records', 'Transcribed from handwritten reports, with medium confidence. Some amounts or acreage are unclear or overwritten; those values were not estimated.'),
    ]),
    'ND': ('north-dakota', [
        src('nd_cass_county_weed_control_spray_reports', 'Cass County weed control spray reports',
            'spray report', 'spray reports', 'Transcribed from handwritten reports, with medium confidence. Values that could not be read were left blank. Only reports without matching GPS records are included here.'),
    ]),
    'WA': ('washington', [
        src('wa_whitman_county_public_works_application_records_2024', 'Whitman County roadside pesticide applications',
            'application', 'applications', 'County road maintenance records.'),
    ]),
}

# Sources that become available only with the December 31, 2026 load.
AFTER_LOAD = {
    'IL': [
        src('il_mason_county_highway_herbicide_applications_2026', 'Mason County highway herbicide treatments',
            'daily application record', 'daily application records', 'Herbicide applied around traffic control devices on county highways.'),
        src('il_calhoun_county_herbicide_spot_treatments_2026', 'Calhoun County herbicide spot treatments',
            'spot treatment', 'spot treatments', 'Spot treatments along county roads.'),
        src('il_calhoun_county_herbicide_annual_totals_2026', 'Calhoun County annual herbicide quantities',
            'annual product total', 'annual product totals', 'Approximate yearly product quantities, not individual applications.', kind='summary'),
        src('il_lasalle_county_guardrail_herbicide_2020', 'LaSalle County guard rail herbicide spraying',
            'daily application', 'daily applications', 'Includes records transcribed from handwritten sheets. Each day counts once, even when it has more than one entry. Some amounts and lengths could not be read with certainty.',
            filings=True),
    ],
    'VT': [
        src('vt_barre_city_pesticide_applications_2023_2026', 'City of Barre pesticide treatments',
            'visit', 'visits', 'Each visit counts once, even when several products were used.', filings=True),
    ],
}

START = '<!-- additional-sources:start -->'
END = '<!-- additional-sources:end -->'
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(<\/script>)', re.S)
SUFFIX = ' Mapped by SprayMap.'
NL = chr(10)


def fetch(code):
    app = (ROOT / 'js/state-app.js').read_text(encoding='utf-8')
    base = re.search(r"var SB = '([^']+)'", app)[1]
    key = re.search(r"var KEY = '([^']+)'", app)[1]
    req = urllib.request.Request(
        base + '/rest/v1/rpc/state_page_data',
        data=json.dumps({'p_state': code, 'p_key': None, 'p_have': None}).encode(),
        headers={'apikey': key, 'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        doc = json.load(r)
    if isinstance(doc, str):
        doc = json.loads(doc)
    if not isinstance(doc, dict) or doc.get('state') != code or not isinstance(doc.get('sources'), list):
        raise ValueError(f'{code}: unexpected state page data')
    return doc


def one(pattern, text, what):
    found = list(re.finditer(pattern, text, re.S))
    if len(found) != 1:
        raise ValueError(f'expected one {what}, found {len(found)}')
    return found[0]


def render(code, text, doc, after_load=False):
    slug, entries = PAGES[code]
    if after_load:
        entries = entries + AFTER_LOAD.get(code, [])
    live = {s['key']: s for s in doc['sources']}
    cards, descriptions, sources = [], [], []

    for e in entries:
        s = live.get(e['key'])
        if s is None:
            raise ValueError(f"{code}: {e['key']} is not in the live state page data")
        if s.get('kind') != e['kind']:
            raise ValueError(f"{code}: {e['key']} has an unexpected record type: {s.get('kind')}")
        rows, mapped = s.get('rows'), s.get('mapped')
        if not isinstance(rows, int) or not isinstance(mapped, int) or rows <= 0 or not 0 <= mapped <= rows:
            raise ValueError(f"{code}: {e['key']} has invalid counts")
        count = rows
        if e['filings']:
            count = s.get('filings')
            if not isinstance(count, int) or count <= 0:
                raise ValueError(f"{code}: {e['key']} has no distinct count")
        amount = f"{count:,} {e['unit'] if count == 1 else e['plural']}"

        y0, y1 = s.get('y0'), s.get('y1')
        if y0 is None or y1 is None:
            years = 'years not given'
        else:
            years = str(y0) if y0 == y1 else f'{y0}\u2013{y1}'
        if e['kind'] == 'summary' and code == 'NV':
            years = 'fiscal years ' + years

        if mapped == 0:
            location = 'not shown on the map because no location is available'
        elif mapped == rows:
            location = 'shown on the map at approximate locations' if s.get('coarse') else 'shown on the map'
        else:
            location = f'{mapped:,} of {rows:,} map entries have locations'

        detail = e['detail']
        if e['filings'] and rows != count:
            detail += f' Based on {rows:,} entries.'

        esc = lambda v: html.escape(v, quote=True)
        cards.append(
            f'<div class="stat"><div class="k" style="color:#58a6ff">{esc(e["title"])} ({esc(years)})</div>'
            f'<div class="v">{esc(amount)}</div>'
            f'<div class="n">{esc(detail)} {esc(location[0].upper() + location[1:])}.</div></div>\n'
        )
        descriptions.append(f"{e['title']} ({years}): {amount}, {location}. {detail}")
        sources.append(f"{e['title']} ({years})")

    # Remove what an earlier run wrote, so reruns replace it instead of adding it again.
    while START in text:
        a = text.index(START)
        b = text.index(END, a) + len(END)
        if text[a + len(START):a + len(START) + 1] == NL and text[b:b + 1] == NL:
            b += 1
        text = text[:a] + text[b:]

    top = one(r'<div class="top3">', text, 'top counties section')
    block = START + '\n' + ''.join(cards) + END + '\n'
    text = text[:top.start()] + block + text[top.start():]

    m = one(r'(<p class="sources">.*?)( \| Verified public records via spraymapca\.org</p>)', text, 'source list')
    added = ''.join(' | ' + html.escape(v, quote=True) for v in sources)
    text = text[:m.end(1)] + START + added + END + text[m.end(1):]

    meta = one(r'<meta name="description" content="(.*?)">', text, 'description')
    base = html.unescape(meta[1])
    if MARK in base:
        base = base[:base.index(MARK)] + SUFFIX
    if not base.endswith(SUFFIX):
        raise ValueError(f'{code}: description does not end as expected')
    prefix = base[:-len(SUFFIX)]
    desc = prefix + MARK + ' '.join(descriptions) + SUFFIX

    head_end = text.index('</head>')
    head, rest = text[:head_end], text[head_end:]
    for attr, name in (('name', 'description'), ('property', 'og:description'), ('name', 'twitter:description')):
        pat = re.compile(r'(<meta ' + attr + '="' + re.escape(name) + r'" content=")(.*?)(">)', re.S)
        if len(pat.findall(head)) != 1:
            raise ValueError(f'{code}: expected one {name} tag')
        head = pat.sub(lambda mm: mm[1] + html.escape(desc, quote=True) + mm[3], head)

    ld = one(LD.pattern, head, 'structured data block')
    data = json.loads(ld[2])
    changed = 0
    for item in data.get('@graph', []):
        if item.get('@type') in ('WebPage', 'Dataset'):
            item['description'] = desc
            changed += 1
    if changed != 2:
        raise ValueError(f'{code}: expected two structured descriptions, found {changed}')
    encoded = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    head = head[:ld.start(2)] + encoded + head[ld.end(2):]
    return head + rest


MARK = ' Also listed:'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--after-load', action='store_true', help='write Illinois and Vermont after the December 31 load')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    codes = list(AFTER_LOAD) if args.after_load else [c for c in PAGES if c not in AFTER_LOAD]
    out = {}
    try:
        for code in codes:
            path = ROOT / 'states' / PAGES[code][0] / 'index.html'
            raw = path.read_bytes().decode('utf-8')
            new = render(code, raw, fetch(code), after_load=args.after_load)
            if new != raw:
                out[path] = new
    except (ValueError, OSError) as err:
        print(f'No pages written: {err}', file=sys.stderr)
        return 1

    for path, new in out.items():
        rel = path.relative_to(ROOT).as_posix()
        if args.check or args.dry_run:
            print(('out of date: ' if args.check else 'would write: ') + rel)
        else:
            path.write_bytes(new.encode('utf-8'))
            print('wrote ' + rel)
    if not args.after_load:
        print('Illinois and Vermont are left unchanged; run with --after-load after the December 31 load and registration.')
    if not out:
        print('All selected pages are up to date.')
    return 1 if args.check and out else 0


if __name__ == '__main__':
    sys.exit(main())
