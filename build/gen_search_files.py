#!/usr/bin/env python3
"""Everything search engines and AI assistants read about the site. Standard library only, no network.

  robots.txt, llms.txt, sitemap.xml   written new each run
  one marked line in each public page  who publishes it, what data it holds, and the visit counter

Run after adding or rebuilding pages:  python3 build/gen_search_files.py
Safe to run twice. Pages marked noindex, internal folders and private work stay out of all of it.
"""
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://www.spraymapca.org'
PUBLIC = ('index.html', 'license/index.html', 'partners/index.html', 'spray-logs/index.html')
PUBLIC_DIRS = ('states', 'chemicals')
START, END = '<!-- search:start (build/gen_search_files.py) -->', '<!-- search:end -->'
COUNTER = ('<script>(function(){try{if(new URLSearchParams(location.search).get("embed")==="1")return;}catch(e){}'
           'var s=document.createElement("script");s.defer=true;s.src="/_vercel/insights/script.js";document.head.appendChild(s);})();</script>')
CHEM = json.loads((ROOT / 'data/chemical_pages/chemicals.json').read_text(encoding='utf-8'))
ORG = {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'SprayMap', 'url': SITE + '/', 'logo': SITE + '/og.png',
       'description': 'Public maps of herbicide and pesticide use in the United States, built from public records.', 'sameAs': ['https://x.com/SprayMap']}


def pages():
    out = [ROOT / p for p in PUBLIC]
    for d in PUBLIC_DIRS:
        out += sorted((ROOT / d).rglob('index.html'))
    return [p for p in out if p.exists() and not re.search(r'name="robots"[^>]*noindex', p.read_text(encoding='utf-8')[:20000])]


def url_of(p):
    rel = p.relative_to(ROOT).as_posix()
    return SITE + '/' + rel[:-len('index.html')]


def grab(t, pat):
    m = re.search(pat, t, re.S)
    return html.unescape(m[1]).strip() if m else ''


def crumbs(url, title):
    parts = [x for x in url[len(SITE) + 1:].split('/') if x]
    items, at = [('SprayMap', SITE + '/')], SITE + '/'
    for i, x in enumerate(parts):
        at += x + '/'
        name = title.split(' | ')[0] if i == len(parts) - 1 else x.replace('-', ' ').capitalize()
        if (ROOT / at[len(SITE) + 1:] / 'index.html').exists():
            items.append((name, at))
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}


def data_block(url, title, desc):
    graph = [ORG]
    if url == SITE + '/':
        graph.append({'@type': 'WebSite', '@id': SITE + '/#website', 'name': 'SprayMap', 'alternateName': ['SprayMap CA', 'spraymapca.org'], 'url': SITE + '/', 'publisher': {'@id': ORG['@id']}})
    graph.append({'@type': 'WebPage', '@id': url, 'url': url, 'name': title, 'description': desc, 'isPartOf': {'@id': SITE + '/#website'}})
    if not url.endswith(('/license/', '/partners/')):
        graph.append({'@type': 'Dataset', '@id': url + '#dataset', 'name': title.split(' | ')[0], 'description': desc, 'url': url, 'license': 'https://creativecommons.org/licenses/by/4.0/',
                      'isAccessibleForFree': True, 'creator': {'@id': ORG['@id']}, 'publisher': {'@id': ORG['@id']}})
    if url != SITE + '/':
        graph.append(crumbs(url, title))
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'


def stamp(p):
    raw = p.read_bytes().decode('utf-8')
    nl = '\r\n' if '\r\n' in raw else '\n'
    t = re.sub(re.escape(START) + '.*?' + re.escape(END) + r'\r?\n?', '', raw, flags=re.S)
    url = url_of(p)
    add = ''
    if 'application/ld+json' not in t:
        add += data_block(url, grab(t, r'<title>(.*?)</title>'), grab(t, r'<meta name="description" content="(.*?)"'))
    if '/_vercel/insights/script.js' not in t:
        add += COUNTER
    if 'rel="canonical"' not in t:
        add = f'<link rel="canonical" href="{url}">' + add
    if add:
        i = t.index('</title>') + len('</title>')
        i += len(re.match(r'\r?\n?', t[i:])[0])
        t = t[:i] + START + add + END + nl + t[i:]
    if t != raw:
        p.write_bytes(t.encode('utf-8'))
        return 1
    return 0


def last_changed():
    """Date each page's own content last changed. Commits that only restamp pages carry [restamp] and are skipped."""
    seen, day = {}, None
    log = subprocess.run(['git', 'log', '--invert-grep', '--grep=[restamp]', '--fixed-strings', '--format=@%cs', '--name-only', '--', 'index.html', *PUBLIC_DIRS, 'license', 'partners', 'spray-logs'],
                         cwd=ROOT, capture_output=True, text=True).stdout
    for line in log.splitlines():
        if line.startswith('@'):
            day = line[1:]
        elif line and line not in seen:
            seen[line] = day
    return seen


def main():
    ps = pages()
    changed = sum(stamp(p) for p in ps)
    dates = last_changed()
    rows = []
    for p in ps:
        rel = p.relative_to(ROOT).as_posix()
        day = dates.get(rel) or (CHEM['counted'] if rel.startswith('chemicals/') else None)
        rows.append(f'<url><loc>{url_of(p)}</loc>' + (f'<lastmod>{day}</lastmod>' if day else '') + '</url>')
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(rows) + '\n</urlset>\n', encoding='utf-8')
    (ROOT / 'robots.txt').write_text(f'''# Search engines and AI assistants are welcome here. The data is free to reuse with credit (CC BY 4.0).
User-agent: *
Allow: /
Disallow: /api/

Sitemap: {SITE}/sitemap.xml
''', encoding='utf-8')
    (ROOT / 'llms.txt').write_text(f'''# SprayMap

> Free public maps of herbicide and pesticide use in the United States, built from public records. California has reported applications by map section; the other states have federal farm-use estimates where they exist and the state and local spray records SprayMap has collected.

Please credit: Source: SprayMap (spraymapca.org), compiled from public records. License: CC BY 4.0.

## Start here
- [Every chemical]({SITE}/chemicals/): {len(CHEM["chemicals"])} herbicides, insecticides, fungicides, fumigants and rodenticides, each with use by county and state
- [All chemicals as a CSV]({SITE}/chemicals/data/all-chemicals-california.csv): California applications by year, 2020 to 2025
- [All state maps]({SITE}/states/): spray records and maps for each state
- [California live map]({SITE}/): what was reported near a town or in a county
- [Spray logs with acres and gallons of mix]({SITE}/spray-logs/): logs that record acres and gallons of diluted spray mix, with no product amounts. These figures are not part of the spray totals.
- [License]({SITE}/license/)

## How to read the numbers
- California figures count applications reported to the state and counties. Each is counted once, under its heaviest active ingredient.
- State figures from the U.S. Geological Survey are farm-use estimates in pounds, not spray records. Never add the two together.
- The pages count use. They do not say whether a use was safe, lawful or needed.
''', encoding='utf-8')
    print(f'{len(ps)} public pages, {changed} updated, sitemap has {len(rows)} addresses')


if __name__ == '__main__':
    main()
