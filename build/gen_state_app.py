#!/usr/bin/env python3
"""Copy the parts of the California page that every state page shares.

The state pages (js/state-app.js) use the same look, the same Transparency tab and the same
science cards as index.html. index.html stays the one place to edit them. After changing its
styles, its ledger or donate code, or its science cards, run:

    python3 build/gen_state_app.py          write the shared copies
    python3 build/gen_state_app.py --check  fail if a copy is out of date

It also makes sure every state page loads the shared page code (one line in <head>).
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NOTE = 'Copied from index.html by build/gen_state_app.py. Edit index.html, then run that script.'
TAGS = '<script src="/js/state-app.js" data-state="%s"></script><!-- state-app (build/gen_state_app.py) -->'


def shared(html):
    css = '\n'.join(re.findall(r'<style>(.*?)</style>', html[:html.index('<body')], re.S))
    a = html.index('/* ===== Transparency ledger (added) ===== */')
    b = html.index('</script>', html.index('window.refreshDonationTotals=function'))
    ledger = html[a:b].strip().replace("fetch('data/ledger.json'", "fetch('/data/ledger.json'")
    if re.search(r"fetch\('data/", ledger):
        raise SystemExit('a relative data path is left in the ledger block')
    a = html.index('</div>', html.index('id="sciScope"')) + len('</div>')
    b = html.index('<div id="workview">')
    sci = html[a:b].strip()
    if not sci.endswith('</div></div>'):
        raise SystemExit('the science view does not end where expected')
    sci = sci[:-len('</div></div>')]
    sci = re.sub(r'href="(?=data/)', 'href="/', sci)
    return {
        'css/site-tabs.css': '/* %s */\n%s\n' % (NOTE, css.strip()),
        'js/ledger-donate.js': '/* %s */\n%s\n' % (NOTE, ledger),
        'data/science-cards.html': '<!-- %s -->\n%s\n' % (NOTE, sci),
    }


def with_tags(page, code):
    page = re.sub(r'<script src="/js/state-app\.js"[^>]*></script><!-- state-app \(build/gen_state_app\.py\) -->\n?', '', page)
    return page.replace('</head>', TAGS % code + '\n</head>', 1)


def main():
    check = '--check' in sys.argv
    out = shared((ROOT / 'index.html').read_text(encoding='utf-8'))
    codes = {}
    for code, slug in re.findall(r"code: '([A-Z]{2})', slug: '([a-z-]+)'", (ROOT / 'js/us-states.js').read_text(encoding='utf-8')):
        codes[slug] = code
    for slug, code in codes.items():
        if code == 'CA':
            continue
        rel = 'states/%s/index.html' % slug
        out[rel] = with_tags((ROOT / rel).read_text(encoding='utf-8'), code)
    stale = [p for p, text in out.items() if not (ROOT / p).exists() or (ROOT / p).read_text(encoding='utf-8') != text]
    if check:
        if stale:
            raise SystemExit('Out of date, run python3 build/gen_state_app.py: ' + ', '.join(stale[:8]))
        print('Shared state page files are up to date.')
        return
    for p in stale:
        (ROOT / p).write_text(out[p], encoding='utf-8')
    print('wrote %d file(s)' % len(stale))


if __name__ == '__main__':
    main()
