#!/usr/bin/env python3
"""Build /chemicals/<slug>/ text-and-map pages from stored counts. No database, no network, no packages
beyond Pillow (used only for the share pictures; pass --no-images to skip them).

  data/chemical_pages/chemicals.json   counts per chemical (how it was made: data/chemical_pages/README.md)
  build/chemical_page_list.py          which chemicals, and which reported names belong to each

Eight herbicides already have map pages from build/gen_chemical_maps.py. For those this script only adds
a marked text block, so run it after that one. Everything it writes is safe to regenerate.
"""
import csv
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'build'))
from chemical_page_list import EXISTING, families  # noqa: E402

SITE = 'https://www.spraymapca.org'
DATA = json.loads((ROOT / 'data/chemical_pages/chemicals.json').read_text())
YEARS = DATA['years']
INDEX = json.loads((ROOT / 'data/chemical_links_index.json').read_text())
ST = {'01': 'Alabama', '04': 'Arizona', '05': 'Arkansas', '06': 'California', '08': 'Colorado', '09': 'Connecticut', '10': 'Delaware', '12': 'Florida', '13': 'Georgia', '16': 'Idaho', '17': 'Illinois', '18': 'Indiana', '19': 'Iowa', '20': 'Kansas', '21': 'Kentucky', '22': 'Louisiana', '23': 'Maine', '24': 'Maryland', '25': 'Massachusetts', '26': 'Michigan', '27': 'Minnesota', '28': 'Mississippi', '29': 'Missouri', '30': 'Montana', '31': 'Nebraska', '32': 'Nevada', '33': 'New Hampshire', '34': 'New Jersey', '35': 'New Mexico', '36': 'New York', '37': 'North Carolina', '38': 'North Dakota', '39': 'Ohio', '40': 'Oklahoma', '41': 'Oregon', '42': 'Pennsylvania', '44': 'Rhode Island', '45': 'South Carolina', '46': 'South Dakota', '47': 'Tennessee', '48': 'Texas', '49': 'Utah', '50': 'Vermont', '51': 'Virginia', '53': 'Washington', '54': 'West Virginia', '55': 'Wisconsin', '56': 'Wyoming'}
ABBR = {'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
COLORS = ['#1a2f4c', '#2d4a6e', '#6d4c2a', '#b45a1e', '#df571e', '#e6432e']
KIND_PLURAL = {'herbicide': 'Herbicides', 'insecticide': 'Insecticides', 'fungicide': 'Fungicides', 'fumigant': 'Fumigants', 'rodenticide': 'Rodenticides'}
KIND_WHAT = {'herbicide': 'used to kill or hold back plants', 'insecticide': 'used against insects, mites or related pests', 'fungicide': 'used against plant diseases caused by fungi',
             'fumigant': 'applied as a gas, or as a product that turns into one', 'rodenticide': 'used against rats, mice, gophers or other rodents'}
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='14' fill='%232E5E3A'/%3E%3Ccircle cx='16' cy='14' r='6' fill='%23ff5a1f'/%3E%3Crect x='14.5' y='19' width='3' height='8' rx='1.5' fill='%23fff'/%3E%3C/svg%3E"
COUNT_JS = ('<script>(function(){try{if(new URLSearchParams(location.search).get("embed")==="1")return;}catch(e){}'
            'window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments);};'
            'var s=document.createElement("script");s.defer=true;s.src="/_vercel/insights/script.js";document.head.appendChild(s);})();</script>')
START, END = '<!-- chemical-text:start (build/gen_chemical_pages.py) -->', '<!-- chemical-text:end -->'
e = html.escape


def slugify(s):
    return s.lower().replace(' ', '-')


def num(n):
    if n and abs(n) < 100 and n != int(n):
        return f'{n:,.1f}'
    return f'{round(n):,}'


def big(n):
    if n >= 1e6:
        return f'{n / 1e6:,.1f} million'
    return num(n)


def ca_totals(c):
    cs = c.get('counties', {})
    by_year = [[sum(v[0][i] for v in cs.values()), sum(v[1][i] for v in cs.values())] for i in range(6)]
    by_county = sorted(((sum(v[0]), sum(v[1]), v[0][5], k) for k, v in cs.items()), key=lambda r: (-r[0], r[3]))
    return by_year, by_county, sum(y[0] for y in by_year)


def us_totals(c):
    """state -> (high total, first year, last year, last-year high)"""
    rows = []
    for st, ys in c.get('usgs', {}).items():
        yy = sorted(ys)
        rows.append((sum(ys[y][1] for y in yy), int(yy[0]), int(yy[-1]), ys, ST[st]))
    rows.sort(key=lambda r: (-r[0], r[4]))
    return rows


def quantiles(vals):
    v = sorted(x for x in vals if x > 0)
    if not v:
        return []
    out = []
    for i in range(1, 6):
        q = v[min(len(v) - 1, round(i * len(v) / 6))]
        if not out or q > out[-1]:
            out.append(q)
    return out


def county_shapes():
    """fips -> svg path, taken from the committed California map so no shape download is needed."""
    src = (ROOT / 'chemicals/triclopyr/california/index.html').read_text(encoding='utf-8')
    names = {f: r['n'] for f, r in INDEX['california']['glyphosate'].items()}
    out = {}
    for fips, d in re.findall(r'<path data-fips="(\d+)"[^>]*? d="([^"]+)"', src):
        out[fips] = (names.get(fips, '').replace(' County', ''), d)
    return out


SHAPES = county_shapes()


def short(c):
    return re.sub(r' \(.*\)$', '', c['name'])


def low(c):
    """Name inside a sentence: keep capitals only where the name itself needs them."""
    s = short(c)
    if re.match(r'^(2,4-D|MCPA|DCPA|EPTC|Bacillus)', s):
        return s
    return re.sub(r'[A-Z]', lambda m: m[0].lower(), s, count=1)


def nice_name(s):
    s = s.capitalize()
    for a in ('2,4-DB', '2,4-D', 'MCPA', 'DCPA', 'EPTC'):
        s = re.sub(rf'(?<![A-Za-z0-9]){re.escape(a)}(?![A-Za-z0-9])', a, s, flags=re.I)
    return s


def pounds_cell(lb):
    return num(lb) if lb >= 0.05 else 'under 0.1'


def where(c):
    """What the page covers, for its title: no state table means California only."""
    return 'by county and state' if c.get('usgs') else 'in California by county'


def year_cell(county, year, n):
    part = year in DATA['partly_in'].get(county, [])
    if year in DATA['not_in_yet'].get(county, []) or (part and not n):
        return 'not in yet'
    return num(n) + (' so far' if part else '')


def map_html(c):
    _, by_county, _ = ca_totals(c)
    val = {k: n for n, _, _, k in by_county}
    q = quantiles(val.values())
    paths = []
    for fips, (name, d) in SHAPES.items():
        n = val.get(name, 0)
        col = COLORS[min(sum(1 for b in q if n > b), 5)] if n else '#243044'
        paths.append(f'<path fill="{col}" d="{d}"><title>{e(name)} County: {num(n)} applications</title></path>')
    edges = [0] + q
    lab = []
    for i in range(len(q)):
        lab.append(f'<span class="swatch"><i style="background:{COLORS[i]}"></i>{num(edges[i] + 1)} to {num(edges[i + 1])}</span>')
    if q and max(val.values()) > q[-1]:
        lab.append(f'<span class="swatch"><i style="background:{COLORS[min(len(q), 5)]}"></i>more than {num(q[-1])}</span>')
    lab.append('<span class="swatch"><i class="na"></i>None reported</span>')
    return (f'<figure class="map"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 820" role="img" aria-label="Map of California counties by reported {e(low(c))} applications, 2020 to 2025">'
            + ''.join(paths) + f'</svg><figcaption class="hint">Reported {e(low(c))} applications by county, 2020 to 2025.</figcaption><div class="legend">' + ''.join(lab) + '</div></figure>')


def table(head, rows, cls='data'):
    h = ''.join(f'<th scope="col">{e(x)}</th>' for x in head)
    b = ''.join('<tr>' + ''.join((f'<th scope="row">{x}</th>' if i == 0 else f'<td>{x}</td>') for i, x in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="tablewrap"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def fold(label, inner):
    return f'<details class="fold"><summary>{label}</summary>{inner}</details>'


def long_table(head, rows, rest):
    """First ten rows in view, the others one tap away."""
    if len(rows) <= 13:
        return table(head, rows)
    return table(head, rows[:10]) + fold(f'{len(rows) - 10} more {rest}', table(head, rows[10:]))


def join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def lead(c):
    by_year, by_county, total = ca_totals(c)
    n = short(c)
    us = us_totals(c)
    parts = []
    if total >= 500:
        top = [f'{k}' for _, _, _, k in by_county[:3]]
        parts.append(f'<strong>{e(n)} was the main ingredient in {num(total)} pesticide applications reported in California from 2020 to 2025, in {"all 58 counties" if len(by_county) == 58 else f"{len(by_county)} of the state's 58 counties"}.</strong> '
                     f'The most were reported in {e(join(top))} counties.')
    if us:
        tot = sum(r[0] for r in us)
        y0, y1 = min(r[1] for r in us), max(r[2] for r in us)
        parts.append(f'Across the 48 contiguous states, the U.S. Geological Survey estimates up to {big(tot)} pounds of farm use from {y0} to {y1}, led by {e(join([r[4] for r in us[:3]]))}.')
    if total < 500:
        parts[0] = '<strong>' + parts[0] + '</strong>'
        if total:
            parts.append(f'California\'s use reports list it as the main ingredient only {num(total)} times from 2020 to 2025.')
        else:
            parts.append('California\'s use reports for 2020 to 2025 do not list it as the main ingredient of any application SprayMap holds.')
    return ' '.join(parts)


def sec_what(c):
    names = c.get('reported_names', {})
    out = f'<h2>What is {e(low(c))}?</h2><p>{e(c["name"][0].upper() + c["name"][1:])} is {"an" if c["kind"][0] in "aeiou" else "a"} {c["kind"]} active ingredient: a chemical {KIND_WHAT[c["kind"]]}.'
    shown = [k for k in names if not re.search(r'OTHER RELATED', k)][:6]
    if len(shown) > 1:
        out += f' California\'s reports list it under these names, which are counted together here: {e("; ".join(nice_name(x) for x in shown))}.'
    out += '</p>'
    pr = [(p, n) for p, n in c.get('products', []) if n >= 5][:10]
    if len(pr) >= 3:
        out += (f'<h3>Products it was reported in</h3><p>These are the products most often named on California applications where {e(low(c))} was the main ingredient, 2020 to 2025.</p>'
                + table(['Product, as reported', 'Applications'], [[e(p), num(n)] for p, n in pr]))
    return out


def sec_ca(c, pounds=True):
    by_year, by_county, total = ca_totals(c)
    if total < 500:
        return ''
    nm = low(c)
    out = f'<h2>Where is {e(nm)} used in California?</h2>'
    if pounds:
        rows = [[e(k), num(n), year_cell(k, YEARS[-1], last), pounds_cell(lb)] for n, lb, last, k in by_county]
        head = ['County', 'Applications, 2020 to 2025', 'In 2025', 'Pounds, 2020 to 2025']
    else:
        rows = [[e(k), num(n), year_cell(k, YEARS[-1], last)] for n, lb, last, k in by_county]
        head = ['County', 'Applications, 2020 to 2025', 'In 2025']
    out += f'<p>Most applications first.</p>{long_table(head, rows, "counties")}'
    out += f'<h2>How much {e(nm)} is used each year?</h2>'
    head = ['Year', 'Applications'] + (['Pounds of active ingredient on them'] if pounds else [])
    out += table(head, [[str(y), num(by_year[i][0])] + ([num(by_year[i][1])] if pounds else []) for i, y in enumerate(YEARS)])
    chk = c.get('state_2023_lb')
    if pounds and chk:
        ours = by_year[3][1]
        diff = abs(ours - chk) / chk
        if diff <= 0.02:
            out += f'<p class="note">Checked against the state: California\'s own 2023 summary lists {num(chk)} pounds, and SprayMap\'s 2023 records add to {num(ours)}. <a href="{DATA["state_2023_url"]}">State summary (PDF)</a></p>'
        else:
            out += (f'<p class="note">California\'s own 2023 summary lists {num(chk)} pounds, and SprayMap\'s 2023 records add to {num(ours)}. The gap comes from mixed products: the state splits each mix by ingredient, '
                    f'and SprayMap files the whole application under its heaviest one. Use the state\'s figure for total pounds. <a href="{DATA["state_2023_url"]}">State summary (PDF)</a></p>')
    elif pounds:
        out += '<p class="note">Pounds cover every active ingredient on those applications, so a mix counts in full under its heaviest ingredient.</p>'
    mo = {int(k): n for k, n in c.get('months', {}).items() if k}
    if sum(mo.values()) >= 500:
        top = sorted(mo.items(), key=lambda x: -x[1])[:3]
        out += (f'<h2>When is {e(nm)} applied?</h2><p>California applications were reported most often in {join([MONTHS[m - 1] for m, _ in top])}.</p>'
                + fold('Applications by month', table(['Month', 'Applications, 2020 to 2025'], [[MONTHS[m - 1], num(mo.get(m, 0))] for m in range(1, 13)])))
    me = c.get('methods', {})
    stated = sum(n for k, n in me.items() if k != 'not stated')
    bits = []
    if stated >= 500:
        air = me.get('aerial', 0)
        bits.append(f'{num(air)} applications were reported as made from the air and {num(me.get("ground", 0))} from the ground.' if air else f'None were reported as made from the air; {num(me.get("ground", 0))} were made from the ground.')
        if me.get('fumigation', 0) >= 50:
            bits.append(f'{num(me["fumigation"])} were reported as fumigations.')
        if me.get('other', 0):
            bits.append(f'{num(me["other"])} were reported as another method.')
        if me.get('not stated', 0):
            bits.append(f'{num(me["not stated"])} do not say.')
    if c.get('forestry', 0) >= 50:
        bits.append(f'{num(c["forestry"])} were reported on forest or timber sites.')
    if bits:
        out += f'<h2>How is {e(nm)} applied?</h2><p>{" ".join(bits)}</p>'
    return out


def sec_us(c):
    us = us_totals(c)
    nm = low(c)
    out = ''
    if us:
        rows = []
        for tot, y0, y1, ys, st in us:
            last = ys[str(y1)]
            rows.append([f'<a href="/{"states/" + slugify(st) + "/" if st != "California" else ""}">{e(st)}</a>', num(tot), f'{y0} to {y1}' if y0 != y1 else str(y0), num(last[1])])
        out += (f'<h2>Which states use the most {e(nm)}?</h2><p>These are U.S. Geological Survey estimates of farm use in pounds, high estimate. They are estimates and not spray records, they leave out homes, roads, parks and forests, '
                f'and 2018 and 2019 are preliminary. They are the newest state and county estimates published.</p>'
                + long_table(['State', 'Pounds, all years', 'Years', 'Pounds, last year'], rows, 'states'))
    rec = c.get('other_records')
    if rec:
        items = []
        for st in sorted(rec, key=lambda a: ABBR[a]):
            progs = '; '.join(DATA['record_sources'][k]['name'] for k in rec[st])
            items.append(f'<li><a href="/states/{slugify(ABBR[st])}/">{e(ABBR[st])}</a>: {e(progs)}.</li>')
        out += f'<h2>Public spray records outside California that name {e(nm)}</h2><p>Many agencies\' records name only a product or no chemical at all, so this list is a floor.</p><ul>{"".join(items)}</ul>'
    return out


def sec_near():
    return ('<h2>How do I find out what was sprayed near me?</h2><p>In California, open <a href="/?tab=map" rel="nofollow">the live map</a> and search your county or town. Each dot is a map section about a mile across, with the products and years reported there. '
            'For any other state, start at <a href="/states/">the state maps</a>. For a farm field in California, the county agricultural commissioner holds the original report.</p>')


def sec_limits(ca=True):
    x = '<h2>What these numbers leave out</h2><ul>'
    if ca:
        x += ('<li>Each application is counted once, under its heaviest active ingredient. An application that also held a smaller amount of this chemical is not in these counts.</li>'
              '<li>California requires reports for farm use and for hired applicators. Home and garden use by residents does not have to be reported.</li>'
              '<li>Alameda County stops at 2023 here. Its 2024 and 2025 reports are not in these counts yet.</li>'
              '<li>2025 comes from records the state released on request in December 2026, before its own yearly release. Stanislaus uses its county\'s own records for 2025, which can count slightly differently. Plumas also uses its county\'s records, and those cover mostly forestry herbicides so far.</li>')
    x += '<li>These pages count use. They say nothing about whether a use was safe, lawful or needed.</li></ul>'
    return x


def sec_cite(c, url, files):
    nm = short(c)
    links = ' · '.join(f'<a href="{f}">{e(t)}</a>' for f, t in files)
    return (f'<h2>Use this data</h2><p>Free to reuse with credit, under <a href="/license/">CC BY 4.0</a>. {links}</p>'
            f'<p class="cite">Cite as: SprayMap, &ldquo;{e(nm)}: reported use {where(c)},&rdquo; counted {nice_date(DATA["counted"])}, {url}</p>')


def nice_date(s):
    y, m, d = s.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


def sources(c, ca=True):
    s = []
    if ca:
        s.append('California: Pesticide Use Reports from the <a href="https://www.cdpr.ca.gov/pesticide-use-in-california/pesticide-use-reporting/">California Department of Pesticide Regulation</a> and county agricultural commissioners, 2020 to 2025, including 2025 records released on request.')
    if c.get('usgs'):
        s.append('States: U.S. Geological Survey, <a href="https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/">Pesticide National Synthesis Project county estimates</a>, 2013 to 2019.')
    return f'<p class="sources">Sources. {" ".join(s)} Counted {nice_date(DATA["counted"])}.</p>'


def related(c, slug):
    same = [f for f in FAMS if f['kind'] == c['kind'] and f['slug'] != slug]
    same.sort(key=lambda f: -ca_totals(DATA['chemicals'][f['slug']])[2])
    lis = ''.join(f'<li><a href="/chemicals/{f["slug"]}/">{e(short(DATA["chemicals"][f["slug"]]))}</a></li>' for f in same[:6])
    return f'<nav class="chem-maps" aria-label="More chemicals"><h2>Other {KIND_PLURAL[c["kind"]].lower()}</h2><ul>{lis}<li><a href="/chemicals/">All {len(FAMS)} chemicals</a></li></ul></nav>'


def jsonld(c, url, title, desc, files, image):
    ca = ca_totals(c)[2] > 0
    ds = {'@type': 'Dataset', '@id': url + '#dataset', 'name': f'{short(c)}: reported use {where(c)}', 'description': desc, 'url': url,
          'license': 'https://creativecommons.org/licenses/by/4.0/', 'isAccessibleForFree': True, 'creator': {'@id': SITE + '/#organization'}, 'publisher': {'@id': SITE + '/#organization'},
          'dateModified': DATA['counted'], 'keywords': [short(c), c['kind'], 'pesticide use', 'pesticide map', 'pesticide use by county'],
          'temporalCoverage': '2020/2025' if ca else '2013/2019',
          'spatialCoverage': [{'@type': 'Place', 'name': 'California, United States'}] * ca + [{'@type': 'Place', 'name': 'United States'}] * bool(c.get('usgs')),
          'variableMeasured': ['Reported applications', 'Pounds of active ingredient'],
          'isBasedOn': ['https://www.cdpr.ca.gov/pesticide-use-in-california/pesticide-use-reporting/'] * ca + ['https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/'] * bool(c.get('usgs')),
          'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': SITE + f, 'name': t} for f, t in files]}
    g = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'SprayMap', 'url': SITE + '/', 'parentOrganization': {'@type': 'Organization', 'name': 'Plumas Grassroots Collective'}, 'sameAs': ['https://x.com/SprayMap']},
        {'@type': 'WebPage', '@id': url, 'url': url, 'name': title, 'description': desc, 'dateModified': DATA['counted'], 'primaryImageOfPage': SITE + image, 'mainEntity': {'@id': url + '#dataset'}},
        ds,
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'SprayMap', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Chemicals', 'item': SITE + '/chemicals/'}, {'@type': 'ListItem', 'position': 3, 'name': short(c), 'item': url}]}]}
    return '<script type="application/ld+json">' + json.dumps(g, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'


def head(title, desc, url, image, extra=''):
    t, d = e(title), e(desc)
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="SprayMap"><meta property="og:url" content="{url}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@SprayMap"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{SITE}{image}">
<meta name="theme-color" content="#0b1220"><link rel="icon" href="{ICON}">
<link rel="stylesheet" href="/css/chemical-pages.css">
{COUNT_JS}
{extra}
</head><body><div class="wrap">
<header class="top"><a class="brand" href="/">SPRAYMAP</a><nav><a href="/chemicals/">Chemicals</a><a href="/states/">All state maps</a><a href="/?tab=map" rel="nofollow">Live map</a><a href="https://x.com/SprayMap">@SprayMap on X</a></nav></header>
'''


FOOT = '<footer>SprayMap maps public herbicide and pesticide records. <a href="/chemicals/">Chemicals</a> · <a href="/states/">All state maps</a> · <a href="/license/">License</a> · <a href="https://x.com/SprayMap">Follow @SprayMap on X</a></footer>\n</div></body></html>\n'


def write_csvs(slug, c):
    d = ROOT / 'chemicals/data'
    d.mkdir(parents=True, exist_ok=True)
    files = []
    if ca_totals(c)[2] > 0:
        p = d / f'{slug}-california-county-year.csv'
        with open(p, 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['chemical', 'county', 'year', 'applications', 'pounds_active_ingredient_on_those_applications'])
            for co, (n, lb) in sorted(c['counties'].items()):
                for i, y in enumerate(YEARS):
                    if n[i]:
                        w.writerow([short(c), co, y, n[i], lb[i]])
        files.append((f'/chemicals/data/{p.name}', 'California by county and year (CSV)'))
    if c.get('usgs'):
        p = d / f'{slug}-us-state-year.csv'
        with open(p, 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['chemical', 'state', 'year', 'usgs_farm_use_low_lb', 'usgs_farm_use_high_lb', 'counties_missing_a_low_estimate'])
            for st, ys in sorted(c['usgs'].items(), key=lambda x: ST[x[0]]):
                for y in sorted(ys):
                    w.writerow([short(c), ST[st], y, *ys[y]])
        files.append((f'/chemicals/data/{p.name}', 'US farm-use estimates by state and year (CSV)'))
    return files


def picture(slug, c, path):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1200, 630
    im = Image.new('RGB', (W, H), '#0b1220')
    d = ImageDraw.Draw(im)

    def font(sz, bold=True):
        for p in (f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if bold else ""}.ttf', f'/usr/share/fonts/truetype/liberation/LiberationSans-{"Bold" if bold else "Regular"}.ttf'):
            if Path(p).exists():
                return ImageFont.truetype(p, sz)
        return ImageFont.load_default(sz)
    by_year, by_county, total = ca_totals(c)
    left = 60
    if total >= 500:
        val = {k: n for n, _, _, k in by_county}
        q = quantiles(val.values())
        xs = [float(x) for _, dd in SHAPES.values() for x in re.findall(r'(-?[\d.]+),', dd)]
        ys = [float(y) for _, dd in SHAPES.values() for y in re.findall(r',(-?[\d.]+)', dd)]
        s = min(460 / (max(xs) - min(xs)), 560 / (max(ys) - min(ys)))
        ox, oy = 700 - min(xs) * s, 35 - min(ys) * s
        for name, dd in SHAPES.values():
            n = val.get(name, 0)
            col = COLORS[min(sum(1 for b in q if n > b), 5)] if n else '#243044'
            for ring in re.findall(r'M([^MZ]+)', dd):
                pts = [(float(a) * s + ox, float(b) * s + oy) for a, b in re.findall(r'(-?[\d.]+),(-?[\d.]+)', ring)]
                if len(pts) > 2:
                    d.polygon(pts, fill=col, outline='#0b1220')
    d.text((left, 60), 'SPRAYMAP', font=font(26), fill='#3fb950')
    name = short(c)
    width = 600 if total >= 500 else 1080
    sz = 76
    while sz > 30 and max(d.textlength(w, font=font(sz)) for w in name.split()) > width:
        sz -= 4
    lines, cur = [], ''
    for w in name.split():
        if d.textlength((cur + ' ' + w).strip(), font=font(sz)) > width:
            lines.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    lines.append(cur)
    y = 130
    for ln in lines:
        d.text((left, y), ln, font=font(sz), fill='#e6edf3'); y += sz + 12
    y += 26
    if total >= 500:
        for t, f, col in ((num(total), font(58), '#e3b341'), ('applications reported in California,', font(28, False), '#c9d1d9'), ('2020 to 2025, by county', font(28, False), '#c9d1d9')):
            d.text((left, y), t, font=f, fill=col); y += 72 if col == '#e3b341' else 40
    else:
        us = us_totals(c)
        for t, f, col in ((big(sum(r[0] for r in us)) + ' lb', font(58), '#e3b341'), (f'estimated US farm use, {min(r[1] for r in us)} to {max(r[2] for r in us)}', font(28, False), '#c9d1d9')):
            d.text((left, y), t, font=f, fill=col); y += 72 if col == '#e3b341' else 40
    d.text((left, 560), 'spraymapca.org · from public records', font=font(24, False), fill='#8b949e')
    path.parent.mkdir(parents=True, exist_ok=True)
    im.quantize(64).save(path, optimize=True)


def build_page(slug, c, images):
    url = f'{SITE}/chemicals/{slug}/'
    _, by_county, total = ca_totals(c)
    n = short(c)
    title = f'{n} use {where(c)}: map and records | SprayMap'
    if total >= 500:
        desc = f'Where {low(c)} is used: {num(total)} applications reported in California, 2020 to 2025, by county, year, month and product'
        desc += ', plus US farm-use estimates by state. Free data with sources.' if c.get('usgs') else '. Free data with sources.'
    else:
        desc = f'Where {low(c)} is used: USGS farm-use estimates for {len(c["usgs"])} states by year, and the public spray records that name it. Free data with sources.'
    img = f'/chemicals/maps/use-{slug}.png'
    if images:
        picture(slug, c, ROOT / img.lstrip('/'))
    files = write_csvs(slug, c)
    ca = total >= 500
    body = head(title, desc, url, img, jsonld(c, url, title, desc, files, img))
    body += f'<nav class="crumbs"><a href="/">SprayMap</a> › <a href="/chemicals/">Chemicals</a> › {e(n)}</nav>\n<h1>{e(n)} use {where(c)}</h1>\n<article class="chem">\n<p class="lead">{lead(c)}</p>\n'
    if ca:
        body += map_html(c)
    body += '\n'.join(x for x in (sec_what(c), sec_ca(c), sec_us(c), sec_near(), sec_limits(ca), sec_cite(c, url, files), sources(c, ca), related(c, slug)) if x)
    body += '\n</article>\n' + FOOT
    p = ROOT / 'chemicals' / slug / 'index.html'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body, encoding='utf-8')


def inject(path, label, block):
    raw = path.read_bytes().decode('utf-8')
    crlf = '\r\n' in raw
    t = raw.replace('\r\n', '\n')
    t = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', t, flags=re.S)
    mark = '<p class="sources">'
    assert t.count(mark) == 1, path
    t = t.replace(mark, f'{START}<div class="chem">{fold(label, block)}</div>{END}\n{mark}')
    path.write_bytes((t.replace('\n', '\r\n') if crlf else t).encode('utf-8'))


def index_block():
    out = []
    for kind, plural in KIND_PLURAL.items():
        fs = sorted((f for f in FAMS if f['kind'] == kind), key=lambda f: short(DATA['chemicals'][f['slug']]).lower())
        rows = []
        for f in fs:
            c = DATA['chemicals'][f['slug']]
            t = ca_totals(c)[2]
            us = us_totals(c)
            rows.append([f'<a href="/chemicals/{f["slug"]}/">{e(c["name"])}</a>', num(t) if t else 'none', e(us[0][4]) if us else 'no estimate'])
        out.append(fold(f'{plural} ({len(fs)})', table(['Chemical', 'California applications, 2020 to 2025', 'State with most farm use (USGS estimate)'], rows)))
    return ('<h2>All ' + str(len(FAMS)) + ' chemicals</h2><p>Each has its own page. Spray oils, soaps, disinfectants and insect pheromones are left out. '
            '<a href="/chemicals/data/all-chemicals-california.csv">Download the full list (CSV)</a></p>' + ''.join(out))


FAMS = families()


def main():
    images = '--no-images' not in sys.argv
    for f in FAMS:
        c = DATA['chemicals'][f['slug']]
        if f['slug'] in EXISTING:
            files = write_csvs(f['slug'], c)
            us_only = [x for x in files if 'us-state' in x[0]]
            ca_only = [x for x in files if 'california' in x[0]]
            inject(ROOT / 'chemicals' / f['slug'] / 'index.html', f'{e(short(c))} by state: numbers and download', sec_us(c) + sec_near() + sec_cite(c, f'{SITE}/chemicals/{f["slug"]}/', us_only))
            # Pounds stay out of this block: the map above shows the state's own per-chemical pounds.
            strip = [x for x in ca_only]
            inject(ROOT / 'chemicals' / f['slug'] / 'california/index.html', f'{e(short(c))} in California: products, counties, years and download', f'<p class="lead">{lead({**c, "usgs": {}})}</p>' + sec_what(c) + sec_ca(c, pounds=False) + sec_near() + sec_limits(True) + sec_cite(c, f'{SITE}/chemicals/{f["slug"]}/california/', strip))
        else:
            build_page(f['slug'], c, images)
    with open(ROOT / 'chemicals/data/all-chemicals-california.csv', 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['chemical', 'kind', 'page', 'applications_2020_2025', 'counties_reporting', *[f'applications_{y}' for y in YEARS]])
        for f in FAMS:
            c = DATA['chemicals'][f['slug']]
            by, bc, t = ca_totals(c)
            w.writerow([short(c), c['kind'], f'{SITE}/chemicals/{f["slug"]}/', t, len(bc), *[y[0] for y in by]])
    p = ROOT / 'chemicals/index.html'
    t = p.read_bytes().decode('utf-8').replace('\r\n', '\n')
    t = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', t, flags=re.S)
    assert t.count('</div></body></html>') == 1
    t = t.replace('</div></body></html>', f'{START}<div class="chem">{index_block()}</div>{END}\n</div></body></html>')
    p.write_bytes(t.replace('\n', '\r\n').encode('utf-8'))
    print(f'{len(FAMS)} chemicals: {len(FAMS) - len(EXISTING)} pages written, {len(EXISTING)} existing pages given a text block')


if __name__ == '__main__':
    main()
