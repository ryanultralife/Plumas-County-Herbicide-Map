#!/usr/bin/env python3
"""Add Elbert County, CO records to states/colorado/index.html as unmapped rows.

Follows the North Dakota state page pattern (PR #250), where the unmapped
J & J Spraying 2026 spray log rows are listed inside the local public records
stat and counted in that stat's total.

- Elbert County applications (staging source id 135): 273 applications,
  7,293.43 mapped acres, added to the local records total (1,633 + 273 = 1,906).
- Elbert County 2025 ROW spray schedule (staging source id 136): 26 planned
  rows, shown as planned only and not added to any total.
- states/maps/co.png is not changed.

Usage (from the repo root): python3 data/incoming/2026-12/elbert-county-co/update_co_state_page.py
The script is idempotent: it stops if the Elbert text is already present.
"""
import os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
PAGE = os.path.join(ROOT, 'states', 'colorado', 'index.html')

OLD_META = '1,633 records, CO South Suburban Parks (2024–2026);'
NEW_META = ('1,906 local public records, CO South Suburban Parks (2024–2026) and '
            'Elbert County right-of-way noxious weed applications (2025, 273 applications, not mapped);')

OLD_STAT = ('<div class="v">1,633 records</div><div class="n">CO South Suburban Parks (2024–2026)</div>')
NEW_STAT = ('<div class="v">1,906 records</div><div class="n">CO South Suburban Parks (2024–2026; 1,633); '
            'Elbert County Public Works right-of-way noxious weed applications, 2025 '
            '(273 applications, 7,293.43 mapped acres, main herbicide Trimec 992; '
            'area names only, OCR, medium confidence; not mapped). '
            'Planned only, not counted in any total: Elbert County 2025 ROW spray schedule '
            '(26 area rows)</div>')

OLD_SRC = 'CO South Suburban Parks (2024–2026) | USFS'
NEW_SRC = 'CO South Suburban Parks (2024–2026) | Elbert County Public Works (2025) | USFS'


def main():
    raw = open(PAGE, 'rb').read()
    crlf = b'\r\n' in raw
    text = raw.decode('utf-8').replace('\r\n', '\n')
    if 'Elbert County' in text:
        sys.exit('Elbert County already on the CO page; nothing changed')
    for old, new, n in [(OLD_META, NEW_META, 3), (OLD_STAT, NEW_STAT, 1), (OLD_SRC, NEW_SRC, 1)]:
        c = text.count(old)
        if c != n:
            sys.exit(f'expected {n} occurrence(s) of {old!r}, found {c}')
        text = text.replace(old, new)
    if crlf:
        text = text.replace('\n', '\r\n')
    open(PAGE, 'wb').write(text.encode('utf-8'))
    print('updated states/colorado/index.html')


if __name__ == '__main__':
    main()
