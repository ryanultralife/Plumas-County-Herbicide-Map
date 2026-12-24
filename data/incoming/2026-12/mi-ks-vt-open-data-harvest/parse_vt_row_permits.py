#!/usr/bin/env python3
"""Parse VAAFM archived Right-of-Way herbicide permits (2016-2025) into permit x town rows.
Only permit number, year, permittee organisation, ROW type, authorised towns/places, active ingredients
and effective/expiration dates are extracted. Contact names, addresses, phones and staff emails are never extracted."""
import re, glob, json, os, hashlib
os.chdir(os.path.dirname(os.path.abspath(__file__)))
gaz = {}
for line in open('../2023_Gaz_cousubs_national.txt', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'VT':
        gaz[p[3].strip()] = (p[1].strip(), float(p[9]), float(p[10]))
links = [l.rstrip('\n').split('\t') for l in open('links.tsv', encoding='utf-8')]

ALIAS = {
 'alburg':'Alburgh town','alburgh':'Alburgh town','enosburg':'Enosburgh town','enosburgh':'Enosburgh town',
 'warren gore':"Warren's gore",'warrens gore':"Warren's gore","warren's gore":"Warren's gore",
 'ferdinand':"Ferdinand town",'s. burlington':'South Burlington city','s burlington':'South Burlington city','st albans town':'St. Albans town','mt. tabor':'Mount Tabor town','mt tabor':'Mount Tabor town','passumpsic':'Barnet town','saint george':'St. George town','ferrisburg':'Ferrisburgh town','st johnsbury':'St. Johnsbury town','st. johnsbury':'St. Johnsbury town',
 'st albans':'St. Albans town','st. albans':'St. Albans town','st albans city':'St. Albans city',
 'rutland town':'Rutland town','rutland city':'Rutland city','rutland':'Rutland town',
 'barre city':'Barre city','barre town':'Barre town','barre':'Barre town',
 'newport town':'Newport town','newport city':'Newport city','newport':'Newport town',
 'montpelier':'Montpelier city','burlington':'Burlington city','vergennes':'Vergennes city','winooski':'Winooski city',
 'south burlington':'South Burlington city','essex junction':'Essex Junction city','essex':'Essex town',
 'north troy':'Troy town','newport center':'Newport town','killington':'Killington town',
}
VILLAGE = {'passumpsic':'Barnet town',  # villages/places named in permits -> containing town (documented mapping)
 'white river':'Hartford town','wilder':'Hartford town','wells river':'Newbury town','south barre':'Barre town',
 'orleans':'Barton town','west burke':'Burke town','lyndonville':'Lyndon town','bellows falls':'Rockingham town',
 'east wallingford':'Wallingford town','essex junction [village]':'Essex Junction city','essex [town]':'Essex town',
 'north bennington':'Bennington town','old bennington':'Bennington town',
}
def norm(tok):
    t = tok.strip().strip('.').strip()
    t = re.sub(r'\s+', ' ', t)
    key = t.lower().replace('\u2019', "'")
    if key in ('vermont',): return None, None
    if key in VILLAGE: return VILLAGE[key], 'village:' + t
    if key in ALIAS: return ALIAS[key], None
    for suf in (' town', ' city', ''):
        cand = (t + suf).strip()
        for g in gaz:
            if g.lower() == cand.lower(): return g, None
    base = re.sub(r'\s*\(.*?\)\s*', '', t).strip()
    if base != t: return norm(base)
    return None, 'unmatched:' + t

AI = [('rodeo','Glyphosate'),('accord','Glyphosate'),('aquaneat','Glyphosate'),('roundup','Glyphosate'),('ranger pro','Glyphosate'),('garlon','Triclopyr'),('vastlan','Triclopyr'),('pathfinder','Triclopyr'),('polaris','Imazapyr'),('arsenal','Imazapyr'),('habitat','Imazapyr'),('escort','Metsulfuron-methyl'),('opensight','Metsulfuron-methyl'),('opensight','Aminopyralid'),('krenite','Fosamine ammonium'),('milestone','Aminopyralid'),('method','Aminocyclopyrachlor'),('glyphosate','Glyphosate'),('triclopyr','Triclopyr'),('imazapyr','Imazapyr'),('metsulfuron','Metsulfuron-methyl'),
      ('sulfometuron','Sulfometuron-methyl'),('fosamine','Fosamine ammonium'),('indaziflam','Indaziflam'),('aminopyralid','Aminopyralid'),
      ('2,4-d','2,4-D'),('dicamba','Dicamba'),('aminocyclopyrachlor','Aminocyclopyrachlor'),('picloram','Picloram'),
      ('fluroxypyr','Fluroxypyr'),('diquat','Diquat'),('pelargonic','Pelargonic acid'),('glufosinate','Glufosinate')]

def permittee_of(fname, text):
    f = fname.lower()
    table = [('national_grid','National Grid','Electric Utility'),('national grid','National Grid','Electric Utility'),('nat_grid','National Grid','Electric Utility'),
      ('velco','Vermont Electric Power Company (VELCO)','Electric Utility'),('vec','Vermont Electric Cooperative, Inc. (VEC)','Electric Utility'),
      ('gmp','Green Mountain Power (GMP)','Electric Utility'),('greatriver','Great River Hydro','Electric Utility'),
      ('aot','Agency of Transportation (AOT)','State Highways'),('vtrans','Agency of Transportation (AOT)','State Highways'),
      ('natgrid','National Grid','Electric Utility'),('clarendon','Clarendon & Pittsford Railroad (CLPR)','Railroad'),('green_mountain_rr','Green Mountain Railroad (GMR)','Railroad'),
      ('green_mountain_rwc','Green Mountain Railroad (GMR)','Railroad'),('green_mountain_railroad','Green Mountain Railroad (GMR)','Railroad'),('greenmtn','Green Mountain Railroad (GMR)','Railroad'),('green_mountain_amended','Green Mountain Railroad (GMR)','Railroad'),
      ('ct_river','Washington County Railroad, Connecticut River Division','Railroad'),('ctriver','Washington County Railroad, Connecticut River Division','Railroad'),('connecticutriver','Washington County Railroad, Connecticut River Division','Railroad'),('washingcountyconnriv','Washington County Railroad, Connecticut River Division','Railroad'),('wcrrcrd','Washington County Railroad, Connecticut River Division','Railroad'),
      ('wcrcrd','Washington County Railroad, Connecticut River Division','Railroad'),('barre','Washington County Railroad, Barre (WCRB)','Railroad'),('wcrr2016','Washington County Railroad, Barre (WCRB)','Railroad'),('rr07_wcr','Washington County Railroad, Barre (WCRB)','Railroad'),
      ('vt_railway','Vermont Railway (VTR)','Railroad'),('vermont_railway','Vermont Railway (VTR)','Railroad'),('rr06_vtr','Vermont Railway (VTR)','Railroad'),
      ('necr','New England Central Railroad (NECR)','Railroad'),('newenglandcentral','New England Central Railroad (NECR)','Railroad'),
      ('cpkcr','Canadian Pacific Kansas City Railroad (CPKCR)','Railroad'),('rr07_cpr','Canadian Pacific Kansas City Railroad (CPKCR)','Railroad'),
      ('panam','Pan Am Southern Railway','Railroad'),('pan_am','Pan Am Southern Railway','Railroad'),('pasr','Pan Am Southern Railway','Railroad'),
      ('central_maine','Central Maine & Quebec Railway','Railroad'),('centralmaine','Central Maine & Quebec Railway','Railroad'),('cmqr','Central Maine & Quebec Railway','Railroad'),
      ('slr','St. Lawrence & Atlantic Railroad (SLR)','Railroad'),('slar','St. Lawrence & Atlantic Railroad (SLR)','Railroad'),('stlawrence','St. Lawrence & Atlantic Railroad (SLR)','Railroad'),
      ('clarendonandpittsford','Clarendon & Pittsford Railroad (CLPR)','Railroad'),('rr01_cp','Clarendon & Pittsford Railroad (CLPR)','Railroad'),
      ('rr02_gmr','Green Mountain Railroad (GMR)','Railroad'),
      ('addison','Town of Addison (municipal)','Municipal'),('bennington','Town/Village of Bennington (municipal)','Municipal'),('braintree','Town of Braintree (municipal)','Municipal'),
      ('vergennes','City of Vergennes (municipal)','Municipal'),('towns','Towns of Addison, Bennington, Bridport, Braintree, Charlotte, Cornwall, Shoreham & Starksboro (municipal)','Municipal'),
      ('municipalities','','Municipal')]
    for k, name, kind in table:
        if k in f:
            if k == 'municipalities':
                name = 'Town of Addison (municipal)' if 'addison' in f else 'Town of Bennington (municipal)'
            return name, kind
    return None, None

out = []; skipped = []
seen_md5 = set()
for i, (title, url) in enumerate(links, 1):
    pdfs = glob.glob(f'{i:03d}_*.pdf')
    if not pdfs: skipped.append((i, title, 'missing')); continue
    pdf = pdfs[0]; b = pdf[:-4]
    if 'Summary' in pdf: skipped.append((i, pdf, 'public comment summary, not a permit')); continue
    md5 = hashlib.md5(open(pdf,'rb').read()).hexdigest()
    if md5 in seen_md5: skipped.append((i, pdf, 'duplicate file')); continue
    seen_md5.add(md5)
    txt = open(f'txt_{b}.txt', encoding='utf-8', errors='ignore').read()
    flat = re.sub(r'\s+', ' ', txt).replace('é', 'e')
    ocr = os.path.exists(f'{b}.ocr.txt')
    m = re.search(r'(20\d\d)', b)
    year = int(m.group(1)) if m else None
    if year is None:
        m = re.search(r'calendar year (20\d\d)', flat); year = int(m.group(1)) if m else None
    name, kind = permittee_of(b, flat)
    pm = re.search(r'Permit number:?\s*(ROW[^\n]{0,30})', txt, re.I)
    pnum = re.sub(r'\s+', ' ', pm.group(1)).strip() if pm else None
    # authorised area sentence
    am = re.search(r'authorizes the use of\s*(?:pesticides|herbicides)(.*?)(?:This [Pp]ermit (?:does not|in no way|is issued)|Ballast maintenance|$)', flat)
    area = am.group(1) if am else ''
    towns = []; notes = []
    mode = None
    prot = re.sub(r'\b(St|Mt|S)\.\s', lambda m: m.group(1) + ' ', area)
    tm = re.search(r'in the towns?(?: and gores)? of (.+?)(?:\.| This permit|$)', prot, re.I)
    if tm and not re.match(r'\s*listed', tm.group(1)):
        lst = tm.group(1)
        lst = re.sub(r'\[(Town|Village)\]', lambda m: ' [%s]' % m.group(1), lst)
        parts = re.split(r',|\band\b|(?<=\))\s+(?=[A-Z])', lst)
        for p in parts:
            p = p.strip()
            if not p: continue
            # "Rockingham (Bellows Falls)" -> Rockingham
            g, n = norm(p)
            if g: towns.append((g, n, p))
            else: notes.append(n)
        mode = 'towns_listed'
    elif kind == 'State Highways':
        mode = 'statewide'
    elif kind == 'Municipal':
        mode = 'municipal'
        mp = re.search(r'Permittee:\s*(.+?)(?:Permit conditions|\d\. )', flat)
        pt = mp.group(1) if mp else title
        for cand in ['Addison','Bridport','Braintree','Charlotte','Cornwall','Shoreham','Starksboro','Bennington','Vergennes']:
            if re.search(r'\b'+cand+r'\b', pt):
                g, n = norm(cand); towns.append((g, n, cand))
        if not towns: notes.append('municipal permittee not parsed: ' + pt[:80])
    else:
        mode = 'towns_in_application_attachment'
    ais = []
    low = flat.lower()
    for k, v in AI:
        if k in low and v not in ais: ais.append(v)
    eff = re.search(r'Effective(?: Date:)?\s*([A-Z][a-z]+ \d{1,2}, \d{4})', flat)
    out.append(dict(idx=i, file=pdf, url=url, year=year, permit_no=pnum, permittee=name, kind=kind, mode=mode, ocr=ocr,
                    towns=towns, notes=notes, area=area[:600], active_ingredients=ais, effective=eff.group(1) if eff else None))
json.dump(dict(permits=out, skipped=skipped), open('vt_row_parsed.json','w'), indent=1, ensure_ascii=False)
for p in out:
    print(p['idx'], p['year'], p['permittee'], p['kind'], p['mode'], len(p['towns']), p['notes'], 'OCR' if p['ocr'] else '', p['permit_no'])
print('skipped', skipped)
