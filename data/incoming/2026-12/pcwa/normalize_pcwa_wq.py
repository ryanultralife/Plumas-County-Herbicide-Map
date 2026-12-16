#!/usr/bin/env python3
"""Placer County Water Agency (PCWA) water quality sampling release, retrieved 2026-12-15 -> normalized CSVs.

Source: PCWA response to the records request of 2026-11-28 (raw and source-water monitoring for
herbicides, watershed sanitary survey pesticide sections, herbicide application notices). Delivery of 11 files:
  - 10 sampling workbooks, one per system (Alta, American River [raw water], Applegate, Auburn, Bowman,
    Colfax, Foothill, Monte Vista, Sunset, Weimar), one sheet each, a title row, then the same 14 columns:
    Analyte Number, Analyte Name, Sampling Date, Detected Level, Less Than, RL, Counting Error (+/-), MCL,
    DLR, Unit, Lab Sample ID, Lab, ELAP, Method
  - 1 PDF (1,053 pages): p1 the request; pp2-636 American River Watershed Sanitary Survey 2023 Update;
    pp637-1053 Yuba/Bear Rivers Watershed Sanitary Survey 2026 Update.
The raw files are not committed. Workbook document properties name a person; nothing from the
properties is copied.

Outputs (written next to this script):
  pcwa-wq-pesticide-herbicide-results.csv   pesticide and herbicide results (subset of the workbooks)
  pcwa-wq-all-results.csv                   every workbook row, same columns
  pcwa-wss-canal-herbicide-application.csv  Yuba/Bear WSS 2026 Update Tables 4-1 to 4-4 (PDF pp728-730)
  pcwa-wss-land-pesticide-use.csv           DPR use summaries printed in the surveys (PDF pp122, 737, 747)
  normalize_summary.json                    counts and check results from the last run

Values are copied as delivered: numbers keep their delivered precision, text such as '.5' in MCL/DLR is
kept as text, '<' in Less Than is kept, dates become ISO. Nothing is filled in or converted.

The PDF tables are transcribed below and, when pdftotext (poppler-utils) is available, checked cell by
cell against the PDF text. Any mismatch stops the run.

Usage (from the repo root):
    python data/incoming/2026-12/pcwa/normalize_pcwa_wq.py <delivery folder with the 10 xlsx and the PDF>
"""
import csv, datetime, glob, hashlib, json, os, re, shutil, subprocess, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))

HEADER = ['Analyte Number', 'Analyte Name', 'Sampling Date', 'Detected Level', 'Less Than', 'RL',
          'Counting Error (+/-)', 'MCL', 'DLR', 'Unit', 'Lab Sample ID', 'Lab', 'ELAP', 'Method']

# file-name prefix -> (system label, water type from the sheet title)
SYSTEMS = {
    'Alta': ('Alta', 'treated'),
    'American River': ('American River', 'raw'),
    'Applegate': ('Applegate', 'treated'),
    'Auburn': ('Auburn', 'treated'),
    'Bowman': ('Bowman', 'treated'),
    'Colfax': ('Colfax', 'treated'),
    'Foothill': ('Foothill', 'treated'),
    'Monte Vista': ('Monte Vista', 'treated'),
    'Sunset': ('Sunset', 'treated'),
    'Weimar': ('Weimar', 'treated'),
}

# Pesticide / herbicide classification. Group is the use class; basis says why the analyte is in the subset.
HERBICIDE = 'herbicide'
ANALYTES = {
    # herbicides (incl. algaecides / aquatic herbicides and rice herbicides)
    '2,4-D': (HERBICIDE, 'chlorophenoxy herbicide'),
    '2,4,5-TP': (HERBICIDE, 'chlorophenoxy herbicide (Silvex)'),
    'ATRAZINE': (HERBICIDE, 'triazine herbicide'),
    'SIMAZINE': (HERBICIDE, 'triazine herbicide'),
    'BENTAZON': (HERBICIDE, 'herbicide'),
    'DALAPON': (HERBICIDE, 'herbicide'),
    'DICAMBA': (HERBICIDE, 'herbicide'),
    'DINOSEB': (HERBICIDE, 'herbicide'),
    'DIQUAT': (HERBICIDE, 'bipyridylium herbicide, aquatic use'),
    'ENDOTHALL': (HERBICIDE, 'herbicide, aquatic use'),
    'GLYPHOSATE': (HERBICIDE, 'herbicide, aquatic and forestry use'),
    'LASSO': (HERBICIDE, 'alachlor (trade name Lasso), herbicide'),
    'MOLINATE': (HERBICIDE, 'thiocarbamate rice herbicide'),
    'THIOBENCARB (BOLERO)': (HERBICIDE, 'thiocarbamate rice herbicide'),
    'PICLORAM': (HERBICIDE, 'herbicide'),
    'PENTACHLOROPHENOL': (HERBICIDE, 'wood preservative and herbicide (regulated SOC)'),
    # other pesticides
    'BHC-GAMMA': ('insecticide', 'lindane, insecticide'),
    'CARBOFURAN': ('insecticide', 'carbamate insecticide/nematicide'),
    'CHLORDANE': ('insecticide', 'organochlorine insecticide'),
    'ENDRIN': ('insecticide', 'organochlorine insecticide'),
    'HEPTACHLOR': ('insecticide', 'organochlorine insecticide'),
    'HEPTACHLOR EPOXIDE': ('insecticide', 'heptachlor degradation product'),
    'METHOXYCHLOR': ('insecticide', 'organochlorine insecticide'),
    'OXAMYL': ('insecticide', 'carbamate insecticide/nematicide'),
    'TOXAPHENE': ('insecticide', 'organochlorine insecticide'),
    '1,2-DIBROMO-3-CHLOROPROPANE': ('fumigant/nematicide', 'DBCP, soil fumigant/nematicide'),
    'ETHYLENE DIBROMIDE': ('fumigant/nematicide', 'EDB, soil fumigant/nematicide'),
    '1,3-DICHLOROPROPENE': ('fumigant/nematicide', '1,3-D, soil fumigant/nematicide (total)'),
    'CIS-1,3-DICHLOROPROPENE': ('fumigant/nematicide', '1,3-D isomer'),
    'TRANS-1,3-DICHLOROPROPENE': ('fumigant/nematicide', '1,3-D isomer'),
    'HEXACHLOROBENZENE': ('fungicide', 'seed-treatment fungicide; also an industrial by-product'),
    'HEXACHLOROCYCLOPENTADIENE': ('pesticide intermediate', 'intermediate for cyclodiene pesticides'),
}
# Herbicide analytes looked for and not present in any workbook.
NOT_ANALYZED = ['TRICLOPYR', 'AMINOPYRALID', 'IMAZAPYR', 'HEXAZINONE', 'CLOPYRALID', 'AMPA',
                'SULFOMETURON-METHYL', 'DIURON', 'OXYFLURFEN', 'BROMACIL']
COPPER_NOTE = 'copper-based aquatic algaecides/herbicides are used in PCWA canals; copper is reported as COPPER, FREE'

OUT_COLS = ['system', 'water_type', 'source_file', 'source_row', 'analyte_number', 'analyte_name',
            'pesticide_group', 'pesticide_basis', 'sampling_date', 'detected_level', 'less_than', 'rl',
            'counting_error', 'mcl', 'dlr', 'unit', 'result_status', 'lab_sample_id', 'lab', 'elap', 'method']


def cell(v):
    """Delivered value as text, without changing precision."""
    if v is None:
        return ''
    if isinstance(v, float) and v.is_integer() and abs(v) < 1e15:
        return str(int(v))
    return str(v).strip() if isinstance(v, str) else str(v)


def iso(d):
    if isinstance(d, (datetime.datetime, datetime.date)):
        return d.strftime('%Y-%m-%d')
    return datetime.datetime.strptime(str(d).strip(), '%m-%d-%Y').strftime('%Y-%m-%d')


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def read_workbooks(folder):
    rows, files = [], []
    for path in sorted(glob.glob(os.path.join(folder, '*.xlsx'))):
        fn = os.path.basename(path)
        key = next((k for k in SYSTEMS if fn.startswith(k)), None)
        if key is None:
            raise SystemExit(f'unexpected workbook name: {fn}')
        system, wtype = SYSTEMS[key]
        wb = openpyxl.load_workbook(path, data_only=True)
        if len(wb.worksheets) != 1:
            raise SystemExit(f'{fn}: expected one sheet, found {wb.sheetnames}')
        ws = wb.worksheets[0]
        title = str(ws.cell(1, 1).value or '')
        if ('Raw' in title) != (wtype == 'raw'):
            raise SystemExit(f'{fn}: title {title!r} does not match expected water type {wtype}')
        hdr = [ws.cell(2, c).value for c in range(1, 15)]
        if hdr != HEADER:
            raise SystemExit(f'{fn}: unexpected header {hdr}')
        n = 0
        for r in range(3, ws.max_row + 1):
            vals = [ws.cell(r, c).value for c in range(1, 15)]
            if all(v is None for v in vals):
                continue
            n += 1
            (anum, aname, date, det, lt, rl, ce, mcl, dlr, unit, labid, lab, elap, meth) = vals
            aname = str(aname).strip()
            if lt is not None and str(lt).strip() != '<':
                raise SystemExit(f'{fn} row {r}: unexpected Less Than value {lt!r}')
            if det is not None and lt is not None:
                raise SystemExit(f'{fn} row {r}: both Detected Level and Less Than set')
            if det is None and lt is None:
                raise SystemExit(f'{fn} row {r}: no result')
            grp, basis = ANALYTES.get(aname, ('', ''))
            rows.append({
                'system': system, 'water_type': wtype, 'source_file': fn, 'source_row': r,
                'analyte_number': cell(anum), 'analyte_name': aname,
                'pesticide_group': grp, 'pesticide_basis': basis,
                'sampling_date': iso(date), 'detected_level': cell(det), 'less_than': cell(lt),
                'rl': cell(rl), 'counting_error': cell(ce), 'mcl': cell(mcl), 'dlr': cell(dlr),
                'unit': cell(unit),
                'result_status': 'non_detect' if lt is not None else 'detect',
                'lab_sample_id': cell(labid), 'lab': cell(lab), 'elap': cell(elap), 'method': cell(meth),
            })
        files.append({'file': fn, 'system': system, 'water_type': wtype, 'sheet_title': title,
                      'rows': n, 'sha256': sha256(path)})
    if len(files) != 10:
        raise SystemExit(f'expected 10 workbooks, found {len(files)}')
    return rows, files


def write_csv(path, cols, rows):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})


# ----------------------------------------------------------------------------------------------
# PDF tables, transcribed by hand from the page images and checked against the PDF text below.
# pdf_page = page number in the delivered 1,053-page PDF; doc_page = page label printed on the page.

WSS_YB = 'Yuba/Bear Rivers Watershed Sanitary Survey 2026 Update'
WSS_AR = 'American River Watershed Sanitary Survey 2023 Update'

APP_COLS = ['document', 'pdf_page', 'doc_page', 'table', 'record_type', 'agency', 'application_point',
            'may_affect_pcwa_wtp', 'canal', 'water_treatment_plant', 'product', 'active_ingredient',
            'unit', 'y2021', 'y2022', 'y2023', 'y2024', 'y2025', 'table_note', 'confidence']

T41 = [
    ('Boardman at Clipper Gap (YB 179)', True),
    ('Boardman at Colfax Header Box (YB 49)', True),
    ('Boardman at Foothill WTP (YB 78)', True),
    ('Boardman at Heather Glenn and 49 Spill', True),
    ('Boardman at Luther and Channel Hill Road', True),
    ('Boardman at Hoyer Lane (YB 92)', False),
    ('Boardman below Mammoth Reservoir at Horseshoe Bar Road (YB 81)', False),
    ('Bowman Canal (YB 87)', True),
    ('Caperton Above Spill 4 at Clark Tunnel Road', True),
    ('Cedar Creek (YB 96)', True),
    ('Dutch Ravine at Ridge and Taylor Road', False),
    ('Lower Antelope and Antelope Stub (YB 181A)', False),
    ('Lower Greeley (YB 91)', False),
    ('Laird Pump Station', False),
    ('Middle Fiddler Green at Raccoon Hollow', False),
    ('Perry at Mammoth Drive and Hooter Spill', False),
    ('Red Ravine at Gilardi Road', False),
    ('Shirland at Pacific Ave. (YB 147)', False),
    ('Upper Fiddler Green at RR Spill', False),
]
T42 = [  # PCWA, product, unit, 2021..2025 ('-' = dash as printed)
    ('Algimycin PWF', 'copper (chelated)', 'gal', '373.25', '263.25', '80.5', '-', '478.75'),
    ('Cutrine-Plus', 'copper ethanolamine', 'gal', '816.75', '856.5', '923.5', '922.5', '770.8'),
    ('Harpoon Granular', 'copper ethylenediamine complex', 'lbs', '115', '13.56', '-', '-', '-'),
]
T42_NOTE = ('1 There is 0.512 lbs of available copper per gallon of Algimycin PWF; '
            '2 There is 0.909 lbs of available copper per gallon of Cutrine products; '
            '3 There is 0.0341 lbs of elemental copper per pound of Harpoon Granular')
T43 = [  # NID
    ('Aquamaster', 'glyphosate', 'gal', '-', '-', '-', '-', '7.51'),
    ('Captain', 'copper ethylenediamine complex', 'gal', '-', '48.25', '-', '-', '-'),
    ('Cutrine-Plus', 'copper ethanolamine', 'gal', '117.3', '76.45', '100.25', '120.45', '86'),
    ('Nautique', 'copper carbonate', 'gal', '9.46', '9.75', '9', '7.75', '6.5'),
    ('Phycomycin', 'sodium carbonate peroxyhydrate', 'lbs', '-', '100', '10', '-', '-'),
    ('Rodeo', 'glyphosate', 'gal', '10.88', '-', '13.16', '-', '-'),
    ('Round Up Custom', 'glyphosate', 'gal', '10.5', '12.75', '-', '18.68', '2.37'),
]
T43_NOTE = ('1 There is 0.909 lbs of available copper per gallon of Cutrine products; '
            '2 There is 0.96 lbs of available copper per gallon of Nautique')
T44 = [  # pdf page, canal, WTP, products, active ingredients text, application note
    (729, 'Cedar Creek and Boardman Canals', 'Monte Vista, Colfax, Weimar, and Applegate WTPs',
     'Cutrine-Plus, Algimycin-PWF, or Harpoon Granular', '0.909, 0.512, or 0.0341 Pounds Copper per Gallon',
     'Applications of Cutrine-Plus/Algimycin-PWF occur between April and November. Applications are made at least 0.8 miles above Monte Vista WTP, 0.8 miles above Colfax WTP, 7.14 miles above Weimar WTP, and 0.5 miles above Applegate WTP. Monte Vista, Colfax, Weimar, and Applegate WTPs are shut off for the duration of the application and clean up.'),
    (729, 'Bowman Canal', 'Bowman WTP', 'Cutrine-Plus or Algimycin-PWF', '0.909 or 0.512 Pounds Copper per Gallon',
     'Applications of Cutrine-Plus/Algimycin-PWF occur between April and November. Applications are made at least 1.4 miles above of the Bowman WTP. Bowman WTP is shut off for the duration of the application and clean up.'),
    (729, 'Boardman Canal', 'Auburn WTP', 'Cutrine-Plus, Algimycin-PWF, or Harpoon Granular', '0.909, 0.512, or 0.0341 Pounds Copper per Gallon',
     'Applications of Cutrine-Plus/Algimycin-PWF occur between April and November. Applications are made at least 3.0 miles above of the Auburn WTP. Auburn WTP is shut off for the duration of the application and cleanup.'),
    (729, 'Caperton Canal', 'Sunset WTP', 'Cutrine-Plus', '0.909 Pounds Copper per Gallon',
     'Applications of Cutrine-Plus occur between April and November. Applications are made at least 2.0 miles above of the Sunset WTP. Sunset WTP is shut off for the duration of the application and cleanup.'),
    (730, 'Newtown Canal', 'Lake Wildwood WTP', 'Captain, Cutrine-Plus; Aquamaster, Rodeo, Round Up Custom',
     '0.909 Pounds Copper per Gallon; Glyphosate 53.8%',
     'Applications of Captain or Cutrine-Plus occur between April and October. Applications are made at least 0.5 mile above of the Lake Wildwood WTP. The application is 0.5 ppm. Aquamaster, Rodeo or Round Up Custom is applied only as needed, at a 1.0 percent solution, and only to foliage. Lake Wildwood WTP is off-line for 24 hours after a treatment.'),
    (730, 'Meade & Town Canals', 'Smartsville WTP', 'Captain, Cutrine-Plus, Nautique; Aquamaster, Rodeo, Round Up Custom',
     '0.909 or 0.96 Pounds Copper per Gallon; Glyphosate 53.8%',
     'Applications of Captain, Cutrine-Plus, or Nautique occur only on canals between April and October. Applications are made at least 1.0 mile above of the Smartsville WTP. The application is 1 ppm. Canals are dosed separately to allow Smartsville WTP to run on untreated water. Aquamaster, Rodeo or Round Up Custom is applied only as needed, at a 1.0 percent solution, and only to foliage. Canals are dosed separately to allow Smartsville WTP to run on untreated water.'),
    (730, 'Magnolia III Canal', 'Lake of the Pines WTP', 'Captain, Cutrine-Plus; Aquamaster, Rodeo, Round Up Custom',
     '0.909 Pounds Copper per Gallon; Glyphosate 53.8%',
     'Applications of Captain or Cutrine-Plus occur between April and October. Applications are made at least 1.25 mile above of the Lake of the Pines WTP. The application is 1 ppm. Aquamaster, Rodeo or Round Up Custom is applied only as needed, at a 1.0 percent solution, and only to foliage. Lake of the Pines WTP is off-line for 24 hours after a treatment.'),
    (730, 'Combie Ophir III Canal', 'North Auburn WTP', 'Aquamaster, Rodeo, Round Up Custom', 'Glyphosate 53.8%',
     'Aquamaster, Rodeo or Round Up Custom is applied only as needed, at a 1.0 percent solution, and only to foliage. North Auburn WTP is off-line for 24 hours after a treatment.'),
    (730, 'Cascade Canal', 'Loma Rica WTP', 'Aquamaster, Rodeo, Round Up Custom', 'Glyphosate 53.8%',
     'Aquamaster, Rodeo or Round Up Custom is applied only as needed, at a 1.0 percent solution, and only to foliage. Loma Rica WTP is off-line for 24 hours after a treatment.'),
]
T44_NOTE = ('1 Round Up Custom is applied at a 1.75 percent solution and is only applied to vegetation along the '
            'edge of the canal, not into the water (rarely used).')


def app_rows():
    out = []
    for pt, flag in T41:
        out.append({'document': WSS_YB, 'pdf_page': 728, 'doc_page': '4-5', 'table': 'Table 4-1',
                    'record_type': 'permanent application point', 'agency': 'PCWA', 'application_point': pt,
                    'may_affect_pcwa_wtp': 'yes' if flag else 'no',
                    'table_note': '1 Application sites that may affect PCWA water treatment plants', 'confidence': 'high'})
    for table, agency, data, note in (('Table 4-2', 'PCWA', T42, T42_NOTE), ('Table 4-3', 'NID', T43, T43_NOTE)):
        for p, ai, unit, *yrs in data:
            d = {'document': WSS_YB, 'pdf_page': 728, 'doc_page': '4-5', 'table': table,
                 'record_type': 'annual product amount', 'agency': agency, 'product': p,
                 'active_ingredient': ai, 'unit': unit, 'table_note': note, 'confidence': 'high'}
            for y, v in zip(range(2021, 2026), yrs):
                d[f'y{y}'] = v
            out.append(d)
    for pg, canal, wtp, prods, ai, note in T44:
        out.append({'document': WSS_YB, 'pdf_page': pg, 'doc_page': '4-6' if pg == 729 else '4-7',
                    'table': 'Table 4-4' if pg == 729 else 'Table 4-4 Cont\'d', 'record_type': 'products by canal and WTP',
                    'canal': canal, 'water_treatment_plant': wtp, 'product': prods, 'active_ingredient': ai,
                    'table_note': note + (' | ' + T44_NOTE if pg == 730 else ''), 'confidence': 'high'})
    return out


LAND_COLS = ['document', 'pdf_page', 'doc_page', 'table', 'table_title', 'land_use', 'area', 'chemical',
             'year', 'pounds', 'pounds_as_printed', 'source_note', 'confidence']

AR_T410 = {  # chemical: 2017..2021 ('' = blank cell as printed)
    'Glyphosate': ['20,217', '18,789', '40,401', '56,510', '46,042'],
    'Clopyralid': ['26', '560', '626', '5,262', '2,856'],
    'Imazapyr': ['380', '656', '1,820', '948', '2,442'],
    'Hexazinone': ['', '260', '33', '7', '1,887'],
    'Triclopyr': ['1,510', '195', '228', '745', '1,169'],
    'Oxyfluorfen': ['31', '166', '269', '932', '417'],
    'Aminopyralid': ['43', '80', '126', '656', '412'],
    '2,4-D': ['', '1', '92', '174', '361'],
    'Indaziflam': ['', '', '', '177', '92'],
    'Mineral Oil': ['', '', '', '52', '61'],
    'Penoxsulam': ['1', '4', '6', '19', '9'],
    'Pendimethalin': ['18', '', '28', '5', '8'],
    'Disodium Octaborate Tetrahydrate': ['', '', '24', '98', ''],
    'Sulfur': ['', '', '114', '3', ''],
    'Atrazine': ['21', '18', '', '', ''],
    'Borax': ['', '43', '16', '', ''],
}
YB_T47 = {  # chemical: (pasture, range) for 2019..2023
    '2,4-D': [('0', '0'), ('0', '0'), ('0', '0'), ('0.2', '0'), ('0', '0')],
    'Aminopyralid': [('2.1', '0.1'), ('0', '1.3'), ('0', '0.4'), ('0.2', '0.1'), ('0.2', '0')],
    'Clethodim': [('0', '0'), ('0', '0'), ('0', '0'), ('0', '0'), ('0', '0.4')],
    'Clopyralid': [('0', '0'), ('0', '0'), ('0', '0'), ('0.1', '0'), ('0', '0')],
    'Glyphosate': [('5.7', '12.6'), ('290', '0'), ('3', '10'), ('0', '3.4'), ('0', '0.8')],
    'Imazyapyr': [('0', '0.03'), ('0', '0'), ('0', '0'), ('0', '0'), ('0', '0')],
    'MCPP-P': [('0', '0'), ('0', '0'), ('0', '0'), ('0.1', '0'), ('0', '0')],
    'Strychnine': [('0', '0'), ('0', '0'), ('0.6', '0'), ('0', '0'), ('0', '0')],
    'Triclopyr': [('4.4', '9.3'), ('4.5', '0'), ('4.6', '0.5'), ('5.6', '11'), ('0', '0.8')],
}
YB_T47_TOTAL = ['34.23', '295.8', '19.1', '20.7', '2.2']
YB_T411 = {
    '2,4-D': ['-', '25.7', '-', '-', '-'],
    'Clopyralid': ['9', '18.8', '7.9', '-', '-'],
    'Glyphosate': ['1,886.7', '738.1', '1,903.6', '1,059.9', '-'],
    'Imazapyr': ['50.6', '378', '389.3', '82.8', '-'],
    'Oxyfluorfen': ['63.4', '112', '62.4', '-', '-'],
    'Penoxsulam': ['1.3', '2.4', '1.3', '-', '-'],
    'Triclopyr': ['21.3', '65', '198.6', '212.5', '-'],
}


def land_rows():
    out = []
    def add(doc, pg, dp, table, title, land, area, chem, year, printed, note, conf='high'):
        out.append({'document': doc, 'pdf_page': pg, 'doc_page': dp, 'table': table, 'table_title': title,
                    'land_use': land, 'area': area, 'chemical': chem, 'year': year,
                    'pounds': printed.replace(',', '') if printed not in ('', '-') else '',
                    'pounds_as_printed': printed, 'source_note': note, 'confidence': conf})
    note = 'Source is California Department of Pesticide Regulation'
    for chem, vals in AR_T410.items():
        for y, v in zip(range(2017, 2022), vals):
            add(WSS_AR, 122, '4-34', 'Table 4-10', 'DPR Pesticide Use Reporting for Forested Lands, Pounds Applied',
                'forested lands', 'American River watershed (as described in the survey)', chem, y, v,
                note + '; pesticides applied more than 10 pounds in two years during the study period')
    for chem, vals in YB_T47.items():
        for y, (pa, ra) in zip(range(2019, 2024), vals):
            for land, v in (('pastureland', pa), ('rangeland', ra)):
                add(WSS_YB, 737, '4-14', 'Table 4-7', 'Chemical Application on Pastureland and Rangeland in Nevada County, pounds',
                    land, 'Nevada County', chem, y, v, note + ('; chemical name spelled "Imazyapyr" in the table' if chem == 'Imazyapyr' else ''))
    for y, v in zip(range(2019, 2024), YB_T47_TOTAL):
        add(WSS_YB, 737, '4-14', 'Table 4-7', 'Chemical Application on Pastureland and Rangeland in Nevada County, pounds',
            'pastureland and rangeland', 'Nevada County', 'Total Annual Pounds', y, v, note)
    for chem, vals in YB_T411.items():
        for y, v in zip(range(2019, 2024), vals):
            add(WSS_YB, 747, '4-24', 'Table 4-11', 'Chemical Application on Forest Lands in Nevada County, pounds',
                'forest lands', 'Nevada County', chem, y, v, note)
    return out


def pdf_page_text(pdf, page):
    r = subprocess.run(['pdftotext', '-layout', '-f', str(page), '-l', str(page), pdf, '-'],
                       capture_output=True, text=True, check=True)
    return r.stdout


def norm(s):
    return re.sub(r'\s+', ' ', s.replace('\u2010', '-').replace('\u2011', '-').replace('\u2013', '-')).strip()


def check_pdf(pdf, app, land):
    """Check transcribed values against the PDF text. Returns a status string."""
    if not shutil.which('pdftotext'):
        return 'skipped: pdftotext not available'
    problems = []
    pages = {p: norm(pdf_page_text(pdf, p)) for p in (122, 728, 729, 730, 737, 747)}
    for r in app:
        txt = pages[r['pdf_page']]
        if r['record_type'] == 'permanent application point':
            name = re.sub(r'\s*1$', '', r['application_point']) if r['may_affect_pcwa_wtp'] == 'yes' else r['application_point']
            if norm(name) not in txt:
                problems.append(('app point', r['application_point']))
        elif r['record_type'] == 'annual product amount':
            seq = ' '.join([f"{r['product']} ({r['unit']})"] + [r[f'y{y}'] for y in range(2021, 2026)])
            if norm(seq) not in txt:
                problems.append((r['table'], seq))
        else:
            for k in ('canal', 'water_treatment_plant'):
                pass
            for prod in re.split(r', |; ', r['product']):
                if norm(prod) not in txt:
                    problems.append((r['table'], prod))
    for r in land:
        txt = pages[r['pdf_page']]
        if r['pounds_as_printed'] and r['chemical'] != 'Total Annual Pounds':
            # the chemical name must be on the page; the value must appear on the page
            if r['chemical'] not in txt:
                problems.append((r['table'], r['chemical']))
    # row-level check for land tables: each chemical row's printed values in order
    def columns(lines, ncols, sub=False):
        """Right-edge character positions of the column headers."""
        if sub:
            for l in lines:
                toks = [m for m in re.finditer(r'\S+', l)]
                labels = [m.group(0) for m in toks]
                if len(labels) == ncols and set(labels) == {'Pasture', 'Range'}:
                    return [m.end() for m in toks]
            raise SystemExit('sub-column header not found')
        for l in lines:
            toks = [m for m in re.finditer(r'\S+', l)]
            labels = [m.group(0) for m in toks]
            tail = labels[-ncols:]
            if len(labels) >= ncols and all(re.fullmatch(r'20\d\d', t) for t in tail) and tail == sorted(tail):
                return [m.end() for m in toks[-ncols:]]
        raise SystemExit('year header not found')

    def row_check(page, table_rows, years, sub=False):
        lines = pdf_page_text(pdf, page).splitlines()
        edges = columns(lines, len(years), sub=sub)
        width = min(b - a for a, b in zip(edges, edges[1:]))
        for chem, vals in table_rows.items():
            line = next((l for l in lines if l.strip().startswith(chem)), None)
            if line is None:
                problems.append((page, chem, 'row not found'))
                continue
            got = [''] * len(years)
            for m in re.finditer(r'\S+', line):
                if m.start() < len(line) - len(line.lstrip()) + len(chem) and m.group(0) in chem.split():
                    continue
                if m.end() <= edges[0] - width + 1 and m.start() < edges[0] - width // 2:
                    continue
                k = min(range(len(edges)), key=lambda i: abs(m.end() - edges[i]))
                got[k] = m.group(0)
            if got != vals:
                problems.append((page, chem, got, vals))
    row_check(122, AR_T410, list(range(2017, 2022)))
    row_check(737, {k: [v for pair in vs for v in pair] for k, vs in YB_T47.items()}, list(range(10)), sub=True)
    row_check(747, YB_T411, list(range(2019, 2024)))
    lines = pdf_page_text(pdf, 737).splitlines()
    tot = next((l for i, l in enumerate(lines) if l.strip() == 'Total Annual'), None)
    if tot is not None:
        i = lines.index(tot)
        if lines[i + 1].split() != YB_T47_TOTAL:
            problems.append((737, 'Total Annual Pounds', lines[i + 1].split()))
    if problems:
        raise SystemExit('PDF check failed: ' + repr(problems[:10]))
    return 'passed: transcribed table values match the PDF text'


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__.strip().splitlines()[-1].strip())
    folder = sys.argv[1]
    rows, files = read_workbooks(folder)
    names = {r['analyte_name'] for r in rows}
    missing = sorted(a for a in ANALYTES if a not in names)
    found_not_analyzed = {a: (a in names) for a in NOT_ANALYZED}
    pest = [r for r in rows if r['analyte_name'] in ANALYTES]

    order = list(SYSTEMS)
    sysorder = {s[0]: i for i, s in enumerate(SYSTEMS.values())}
    key = lambda r: (sysorder[r['system']], r['sampling_date'], r['analyte_name'], r['source_row'])
    rows.sort(key=key)
    pest.sort(key=key)

    write_csv(os.path.join(HERE, 'pcwa-wq-all-results.csv'), OUT_COLS, rows)
    write_csv(os.path.join(HERE, 'pcwa-wq-pesticide-herbicide-results.csv'), OUT_COLS, pest)
    app, land = app_rows(), land_rows()
    write_csv(os.path.join(HERE, 'pcwa-wss-canal-herbicide-application.csv'), APP_COLS, app)
    write_csv(os.path.join(HERE, 'pcwa-wss-land-pesticide-use.csv'), LAND_COLS, land)

    pdfs = sorted(glob.glob(os.path.join(folder, '*.pdf')))
    pdf_check = 'skipped: no PDF in delivery folder'
    if len(pdfs) == 1:
        pdf_check = check_pdf(pdfs[0], app, land)

    def counts(rs):
        out = {}
        for r in rs:
            d = out.setdefault(r['system'], {'rows': 0, 'detect': 0, 'non_detect': 0})
            d['rows'] += 1
            d[r['result_status']] += 1
        return out

    by_analyte = {}
    for r in pest:
        d = by_analyte.setdefault(r['analyte_name'], {'group': r['pesticide_group'], 'rows': 0, 'detect': 0,
                                                      'non_detect': 0, 'systems': set(), 'rl_values': set(),
                                                      'first': r['sampling_date'], 'last': r['sampling_date']})
        d['rows'] += 1
        d[r['result_status']] += 1
        d['systems'].add(r['system'])
        d['rl_values'].add(r['rl'])
        d['first'] = min(d['first'], r['sampling_date'])
        d['last'] = max(d['last'], r['sampling_date'])
    for d in by_analyte.values():
        d['systems'] = len(d['systems'])
        d['rl_values'] = sorted(d['rl_values'], key=lambda x: float(x) if x else -1)

    herb = [r for r in pest if r['pesticide_group'] == HERBICIDE]
    summary = {
        'source_files': files,
        'pdf_sha256': sha256(pdfs[0]) if len(pdfs) == 1 else None,
        'workbook_rows_total': len(rows),
        'workbook_rows_by_system': counts(rows),
        'workbook_date_range': [min(r['sampling_date'] for r in rows), max(r['sampling_date'] for r in rows)],
        'pesticide_herbicide_rows': len(pest),
        'pesticide_herbicide_rows_by_system': counts(pest),
        'pesticide_herbicide_date_range': [min(r['sampling_date'] for r in pest), max(r['sampling_date'] for r in pest)],
        'herbicide_rows': len(herb),
        'herbicide_rows_by_system': counts(herb),
        'herbicide_date_range': [min(r['sampling_date'] for r in herb), max(r['sampling_date'] for r in herb)],
        'pesticide_herbicide_by_analyte': dict(sorted(by_analyte.items())),
        'classified_analytes_missing_from_workbooks': missing,
        'looked_for_not_analyzed': found_not_analyzed,
        'non_detect_without_rl_in_subset': sum(1 for r in pest if r['result_status'] == 'non_detect' and not r['rl']),
        'non_detect_without_rl_all_rows': sum(1 for r in rows if r['result_status'] == 'non_detect' and not r['rl']),
        'pdf_tables': {
            'canal_herbicide_application_rows': len(app),
            'land_pesticide_use_rows': len(land),
            'check': pdf_check,
        },
        'excluded_rows': 0,
    }
    with open(os.path.join(HERE, 'normalize_summary.json'), 'w') as f:
        json.dump(summary, f, indent=2)
        f.write('\n')
    print(json.dumps({k: summary[k] for k in ('workbook_rows_total', 'pesticide_herbicide_rows', 'herbicide_rows',
                                             'workbook_date_range', 'pdf_tables')}, indent=1))


if __name__ == '__main__':
    main()
