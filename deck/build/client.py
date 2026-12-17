"""Build the client version of the JSW Infra model."""
import openpyxl, re, sys, collections
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl, range_boundaries
from openpyxl.styles import PatternFill, Font, Border, Alignment, Protection

SRC, OUT = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(SRC)
REMOVE = ['Equibase', 'EquibaseQTR', 'Charts', 'Notes', 'Ramayapatnam Valuation', 'Sheet1', 'HDFC Life', 'ITI', 'QA', 'ROCE Summary', 'DCF']
for n in REMOVE:
    del wb[n]
log = collections.defaultdict(list)
# make the Jaigarh growth loop robust (text "--" from IFERROR -> 0)
jg = wb['Jaigarh']
for r in (4, 5, 6):
    for c in range(1, jg.max_column + 1):
        t = jg.cell(r, c).value
        if isinstance(t, str) and t.startswith('=') and '(1+Assumptions!' in t:
            jg.cell(r, c).value = re.sub(r'\(1\+(Assumptions!\$?[A-Z]+\$?\d+)\)', r'(1+N(\1))', t)

REF = re.compile(r"(?:('(?:[^']|'')+'|[A-Za-z_][A-Za-z0-9_\.]*)!)?(\$?[A-Z]{1,3}\$?\d+(?::\$?[A-Z]{1,3}\$?\d+)?)")
def ftext(v): return v.text if hasattr(v, 'text') else v
def refs(f, own):
    out = []
    for part in re.split(r'("(?:[^"]|"")*")', f):
        if part.startswith('"'): continue
        for m in REF.finditer(part):
            e = m.end()
            if e < len(part) and (part[e] == '(' or part[e].isalpha()): continue
            sh = m.group(1); sh = (sh[1:-1].replace("''", "'") if sh and sh.startswith("'") else sh) or own
            a = m.group(2).replace('$', '')
            if ':' in a:
                c1, r1, c2, r2 = range_boundaries(a)
            else:
                c1, r1, c2, r2 = range_boundaries(a + ':' + a)
            out.append((sh, c1, r1, c2, r2))
    return out
def all_formulas():
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                t = ftext(c.value)
                if isinstance(t, str) and t.startswith('='):
                    yield ws.title, c, t

def clear(ws, c1, r1, c2, r2):
    for mr in list(ws.merged_cells.ranges):
        if not (mr.max_row < r1 or mr.min_row > r2 or mr.max_col < c1 or mr.min_col > c2):
            ws.unmerge_cells(str(mr))
    for r in range(r1, r2 + 1):
        for cc in range(c1, c2 + 1):
            cell = ws.cell(r, cc)
            if cell.value is not None or cell.has_style:
                cell.value = None; cell.style = 'Normal'

FORMS = None
def build_forms():
    global FORMS
    FORMS = [(sh, cell.row, cell.column, refs(t, sh)) for sh, cell, t in all_formulas()]
def needed_cells(sheet, inside):
    """Cells of `sheet` within predicate `inside(r,c)` that kept formulas outside the area depend on (transitively)."""
    if FORMS is None: build_forms()
    need = set(); frontier = []
    for sh, crow, ccol, rl in FORMS:
        if sh == sheet and inside(crow, ccol): continue
        for tsh, c1, r1, c2, r2 in rl:
            if tsh != sheet: continue
            for r in range(r1, min(r2, 2000) + 1):
                for cc in range(c1, min(c2, 200) + 1):
                    if inside(r, cc) and (r, cc) not in need:
                        need.add((r, cc)); frontier.append((r, cc))
    ws = wb[sheet]
    while frontier:
        r, cc = frontier.pop()
        t = ftext(ws.cell(r, cc).value)
        if isinstance(t, str) and t.startswith('='):
            for tsh, c1, r1, c2, r2 in refs(t, sheet):
                if tsh != sheet: continue
                for rr in range(r1, r2 + 1):
                    for c3 in range(c1, c2 + 1):
                        if inside(rr, c3) and (rr, c3) not in need:
                            need.add((rr, c3)); frontier.append((rr, c3))
    return need

# ---------------- port sheets: DCF blocks (fed only the DCF sheet)
for ws in wb.worksheets:
    starts = [r for r in range(1, ws.max_row + 1) if isinstance(ws.cell(r, 2).value, str) and ws.cell(r, 2).value.startswith('DCF to end of concession')]
    for s in starts:
        clear(ws, 1, s, ws.max_column, s + 26)
        log['DCF blocks removed'].append(f'{ws.title}!{s}:{s + 26}')

# ---------------- SOTP: two-stage DCF line pointed to a removed sheet
s = wb['SOTP']
for c in range(1, s.max_column + 1):
    t = ftext(s.cell(53, c).value)
    if s.cell(53, c).value is not None: s.cell(53, c).value = None
log['SOTP'].append('row 53 (two-stage DCF value) cleared')

# ---------------- CMP fixed (Stocks data type cannot travel)
v = wb['Valuation']
v['C2'].value = 320; v['E2'].value = None; v['F2'].value = None
wb['NewFinSumm']['B88'].value = None
wb['NewFinSumm']['C88'].value = 320

# ---------------- column areas: Qtrly AD+, NewFinSumm S+
for sheet, first in (('Qtrly', 'AD'), ('NewFinSumm', 'S')):
    ws = wb[sheet]; fc = ci(first); lc = ws.max_column
    need = needed_cells(sheet, lambda r, c: c >= fc)
    keepcols = sorted({c for r, c in need})
    for c in range(fc, lc + 1):
        if c in keepcols:
            ws.column_dimensions[gl(c)].hidden = True
            for r in range(1, ws.max_row + 1):
                if (r, c) not in need and ws.cell(r, c).value is not None and not isinstance(ws.cell(r, c), openpyxl.cell.cell.MergedCell):
                    ws.cell(r, c).value = None
        else:
            clear(ws, c, 1, c, ws.max_row)
    log[sheet].append(f'columns {first}+: hidden {[gl(c) for c in keepcols]}, rest deleted')

# ---------------- Valuation: keep top 2 tables (rows 1-36, A:O)
ws = wb['Valuation']
tables = {'side notes P:X rows 1-36': (ci('P'), 1, ci('X'), 36), 'DCF': (1, 37, 24, 57), 'implied EV/EBITDA': (1, 58, 24, 65),
          'dilution': (1, 66, 24, 74), 'ROE/RoCE vs peers': (1, 75, 24, 88), 'DuPont': (1, 89, 24, 97), 'acquisition': (1, 98, 24, 101)}
for name, (c1, r1, c2, r2) in tables.items():
    need = needed_cells('Valuation', lambda r, c, c1=c1, r1=r1, c2=c2, r2=r2: r1 <= r <= r2 and c1 <= c <= c2)
    if need:
        if c1 == 1:
            for r in range(r1, r2 + 1): ws.row_dimensions[r].hidden = True
        else:
            for c in range(c1, c2 + 1): ws.column_dimensions[gl(c)].hidden = True
        log['Valuation'].append(f'{name}: hidden (feeds {sorted(need)[:3]}...)')
    else:
        clear(ws, c1, r1, c2, r2); log['Valuation'].append(f'{name}: deleted')
for ref in ('K36', 'N36', 'O36'):
    if not needed_cells('Valuation', lambda r, c, ref=ref: (r, c) == (int(ref[1:]), ci(ref[0]))): ws[ref].value = None

# ---------------- Key: keep the two asset tables (rows 2-41, B:AG)
ws = wb['Key']
for name, (c1, r1, c2, r2) in {'col A notes/links': (1, 1, 1, 253), 'cols AH:AL notes': (ci('AH'), 1, ci('AL'), 253),
                               'rows 42+': (1, 42, ci('AL'), 253)}.items():
    need = needed_cells('Key', lambda r, c, c1=c1, r1=r1, c2=c2, r2=r2: r1 <= r <= r2 and c1 <= c <= c2)
    if need and name == 'rows 42+':
        rows_needed = sorted({r for r, c in need})
        for r in range(r1, r2 + 1):
            if r in rows_needed: ws.row_dimensions[r].hidden = True
            else: clear(ws, c1, r, c2, r)
        log['Key'].append(f'{name}: hidden rows {rows_needed}, rest deleted')
    elif need:
        for c in range(c1, c2 + 1): ws.column_dimensions[gl(c)].hidden = True
        log['Key'].append(f'{name}: hidden')
    else:
        clear(ws, c1, r1, c2, r2); log['Key'].append(f'{name}: deleted')
ws._hyperlinks = []

# ---------------- internal notes anywhere (text constants not used by any formula)
NOTE = re.compile(r'^\s*(<|<<|GAP$|Source:|Note:|xx$|xxx$)', re.I)
EXTRA = {'Navkar Qtrly': ['C84', 'C85', 'C86'], 'Jaigarh': ['T6'], 'Assumptions': [], 'Consol': []}
textref = set()
for sh, cell, t in all_formulas():
    for tsh, c1, r1, c2, r2 in refs(t, sh):
        if r1 == r2 and c1 == c2: textref.add((tsh, r1, c1))
n_notes = 0
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            vv = c.value
            if isinstance(vv, str) and not vv.startswith('=') and (NOTE.match(vv) or c.coordinate in EXTRA.get(ws.title, [])):
                if c.column == 2 and vv.strip().lower() in ('xx', 'xxx'): continue   # placeholder row labels stay
                if (ws.title, c.row, c.column) in textref: continue
                c.value = None; n_notes += 1
log['notes removed'].append(n_notes)

# ---------------- comments, external links, broken names
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if c.comment: c.comment = None
for name in list(wb.defined_names.keys()) if hasattr(wb.defined_names, 'keys') else []:
    dn = wb.defined_names[name]
    if '#REF' in str(dn.attr_text): del wb.defined_names[name]
for ws in wb.worksheets:
    for name in list(ws.defined_names.keys()):
        if '#REF' in str(ws.defined_names[name].attr_text): del ws.defined_names[name]
ext_left = [(sh, cell.coordinate) for sh, cell, t in all_formulas() if re.search(r'\[\d+\]', t)]
if not ext_left: wb._external_links = []
log['external refs left'].append(ext_left[:5])
dangling = [(sh, cell.coordinate, t[:50]) for sh, cell, t in all_formulas() if any(n in t for n in [f"{x}!" for x in REMOVE] + [f"'{x}'!" for x in REMOVE])]
log['formulas still pointing to removed sheets'].append(dangling[:10])
wb.active = wb.sheetnames.index('NewFinSumm')
for ws in wb.worksheets: ws.sheet_view.tabSelected = (ws.title == 'NewFinSumm')
# external-workbook formulas -> saved values
orig = openpyxl.load_workbook(sys.argv[3], data_only=True)
n_ext = 0
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            t = ftext(c.value)
            if isinstance(t, str) and t.startswith('=') and re.search(r'\[\d+\]', t):
                ov = orig[ws.title][c.coordinate].value if ws.title in orig.sheetnames else None
                c.value = None if (isinstance(ov, str) and ov.startswith('#')) else ov; n_ext += 1
wb._external_links = []
log['external formulas converted to values'].append(n_ext)
for ws in wb.worksheets:
    ws._charts = []; ws._images = []
# named ranges: keep only those a formula uses
used = set()
tok = re.compile(r"[A-Za-z_\\][A-Za-z0-9_\.]*")
for sh, cell, t in all_formulas():
    for part in re.split(r'("(?:[^"]|"")*")', t):
        if not part.startswith('"'): used.update(tok.findall(part))
names = list(wb.defined_names.keys())
dropped = 0
for nm in names:
    if nm not in used:
        del wb.defined_names[nm]; dropped += 1
for ws in wb.worksheets:
    for nm in list(ws.defined_names.keys()):
        if nm not in used: del ws.defined_names[nm]; dropped += 1
log['named ranges dropped'].append(dropped)
log['named ranges kept'].append([n for n in wb.defined_names.keys()][:20])
wb.calculation.iterate = True
wb.calculation.iterateCount = 1000
wb.calculation.iterateDelta = 0.000001
wb.calculation.fullCalcOnLoad = True
wb.save(OUT)
for k, v in log.items(): print(k, ':', v)
