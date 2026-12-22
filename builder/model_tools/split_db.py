"""Split India_Power_Sector_DataBase into (a) the user's original sheets and (b) Power_Data_PPT.xlsx holding the added sheets.
Rewires links: Renewables rows back to the demand-supply model (original design); added sheets refer to the database by
external link; demand-supply model 'RE Model' references repointed to Power_Data_PPT. XML-level throughout."""
import sys, re, copy, posixpath
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
sys.path.insert(0, '/home/user/Power/builder/model_tools')
from lxml import etree
from xlsxpatch import Book
import linktools as L
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'; RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PR = 'http://schemas.openxmlformats.org/package/2006/relationships'; CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
q = lambda t: '{%s}%s' % (NS, t)
FOLDER = 'file:///Y:\\9%20Broking\\Bharani\\2026\\96%20(Nov)%203QFY27%20REPORT\\Power%20Sector%20Update\\Power%20Sector%20Models\\'
AUTHOR = 'Dheeraj Kripalani'

def rels_path(part):
    d, f = posixpath.split(part); return f'{d}/_rels/{f}.rels'

def part_targets(b, part):
    rp = rels_path(part)
    if rp not in b.files: return []
    x = etree.fromstring(b.files[rp]); out = []
    for r in x:
        if r.get('TargetMode') == 'External': continue
        t = posixpath.normpath(posixpath.join(posixpath.dirname(part), r.get('Target'))).lstrip('/')
        out.append(t)
    return out

def remove_sheets(b, names):
    sheets = b.wb.find(q('sheets'))
    keep_parts, drop_parts = set(), set()
    for s in list(sheets):
        p = b.sheet_path(s.get('name'))
        (drop_parts if s.get('name') in names else keep_parts).add(p)
    def closure(parts):
        seen, stack = set(), list(parts)
        while stack:
            p = stack.pop()
            if p in seen: continue
            seen.add(p); stack += part_targets(b, p)
        return seen
    kept = closure(keep_parts); dropped = closure(drop_parts) - kept
    for s in list(sheets):
        if s.get('name') in names:
            rid = s.get('{%s}id' % RNS); sheets.remove(s)
            for r in list(b.rels):
                if r.get('Id') == rid: b.rels.remove(r)
    for p in dropped:
        for k in (p, rels_path(p)):
            if k in b.files: del b.files[k]
            if k in b.order: b.order.remove(k)
            b.sheets.pop(k, None)
        for o in list(b.ct):
            if o.get('PartName') == '/' + p: b.ct.remove(o)
    # active tab / first sheet must exist
    bv = b.wb.find(q('bookViews'))
    if bv is not None:
        for v in bv: v.set('activeTab', '0'); v.set('firstSheet', '0') if 'firstSheet' in v.attrib else None
    for s in sheets:
        sv = b.sheet(s.get('name')).find(q('sheetViews'))
        if sv is not None:
            for v in sv:
                if 'tabSelected' in v.attrib: del v.attrib['tabSelected']
    first = b.sheet(sheets[0].get('name')).find(q('sheetViews'))
    if first is not None and len(first): first[0].set('tabSelected', '1')
    dn = b.wb.find(q('definedNames'))
    if dn is not None:
        for d in list(dn):
            if any(f"'{n}'!" in (d.text or '') or f"{n}!" in (d.text or '') for n in names): dn.remove(d)
        if len(dn) == 0: b.wb.remove(dn)

def keep_links(b, keep_idx):
    """Keep only external links whose (1-based) index is in keep_idx; return old->new index map."""
    refs = b.wb.find(q('externalReferences')); m = {}
    if refs is None: return m
    new = 0
    for i, e in enumerate(list(refs), start=1):
        rid = e.get('{%s}id' % RNS)
        rel = next(r for r in b.rels if r.get('Id') == rid)
        if i in keep_idx:
            new += 1; m[i] = new; continue
        p = posixpath.normpath(posixpath.join('xl', rel.get('Target'))).lstrip('/')
        for k in (p, rels_path(p)):
            if k in b.files: del b.files[k]
            if k in b.order: b.order.remove(k)
        b.rels.remove(rel); refs.remove(e)
        for o in list(b.ct):
            if o.get('PartName') == '/' + p: b.ct.remove(o)
    if len(refs) == 0: b.wb.remove(refs)
    return m

def all_formula_cells(b, sheet):
    for c in b.sheet(sheet).find(q('sheetData')).iter(q('c')):
        f = c.find(q('f'))
        if f is not None and f.text: yield c, f

def set_author(b):
    core = 'docProps/core.xml'
    if core in b.files:
        x = b.files[core].decode('utf8')
        x = re.sub(r'<dc:creator>.*?</dc:creator>', f'<dc:creator>{AUTHOR}</dc:creator>', x)
        x = re.sub(r'<dc:creator/>', f'<dc:creator>{AUTHOR}</dc:creator>', x)
        x = re.sub(r'<cp:lastModifiedBy>.*?</cp:lastModifiedBy>', f'<cp:lastModifiedBy>{AUTHOR}</cp:lastModifiedBy>', x)
        if '<dc:creator>' not in x: x = x.replace('</cp:coreProperties>', f'<dc:creator>{AUTHOR}</dc:creator></cp:coreProperties>')
        if '<cp:lastModifiedBy>' not in x: x = x.replace('</cp:coreProperties>', f'<cp:lastModifiedBy>{AUTHOR}</cp:lastModifiedBy></cp:coreProperties>')
        b.files[core] = x.encode('utf8')
    app = 'docProps/app.xml'
    if app in b.files:   # sheet list in app.xml goes stale after a split: drop it (Excel rebuilds it)
        x = b.files[app].decode('utf8')
        x = re.sub(r'<HeadingPairs>.*?</HeadingPairs>', '', x, flags=re.S); x = re.sub(r'<TitlesOfParts>.*?</TitlesOfParts>', '', x, flags=re.S)
        b.files[app] = x.encode('utf8')

from build_user_solar_mfg_lib import add_ext_link
import openpyxl
REF = re.compile(r"!\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?")
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl

def cells_of(m):
    c1, r1, c2, r2 = m.group(1), int(m.group(2)), m.group(3), m.group(4)
    if not c2: return [f'{c1}{r1}']
    return [f'{gl(c)}{r}' for r in range(r1, int(r2) + 1) for c in range(ci(c1), ci(c2) + 1)]

def main(src, orig_first, dsm_path, out_db, out_ppt, out_dsm):
    ORIG = openpyxl.load_workbook(orig_first, read_only=True).sheetnames
    ALL = openpyxl.load_workbook(src, read_only=True).sheetnames
    NEW = [s for s in ALL if s not in ORIG]
    VAL = openpyxl.load_workbook(src, data_only=True)
    DSMV = openpyxl.load_workbook(dsm_path, data_only=True)
    OF = openpyxl.load_workbook(orig_first)['Renewables']
    # ---------- (a) clean database ----------
    b = Book(src); remove_sheets(b, NEW)
    UC = 'Under Construction Power Plants'
    k = add_ext_link(b, FOLDER + 'India_Power_Demand_Supply_Model.xlsx', [UC])
    restored = 0
    for c, f in list(all_formula_cells(b, 'Renewables')):
        if 'RE Model' in f.text:
            ref = c.get('r'); of = OF[ref].value
            if of is None:
                b.clear_cell('Renewables', ref); restored += 1; continue
            nf = of.replace('[260]', f'[{k}]')
            b.set_cell('Renewables', ref, formula=nf, style=c.get('s')); restored += 1
            for m in REF.finditer(nf):
                if UC in nf:
                    for cell in cells_of(m): L.set_ext_cache(b, k, UC, cell, DSMV[UC][cell].value or 0)
    left = [n for s in ORIG for c, f in all_formula_cells(b, s) for n in NEW if n in f.text and '[' not in f.text.split(n)[0][-6:]]
    set_author(b); b.save(out_db)
    print('clean DB: removed', len(NEW), 'sheets; Renewables formulas restored to demand-supply model:', restored, '; refs to removed sheets left:', len(left))
    # ---------- (b) Power_Data_PPT ----------
    p = Book(src); remove_sheets(p, ORIG)
    used = set()
    for s in NEW:
        for c, f in all_formula_cells(p, s): used |= {int(x) for x in re.findall(r'\[(\d+)\]', f.text)}
    m = keep_links(p, used)
    for s in NEW:
        for c, f in all_formula_cells(p, s):
            if '[' in f.text: f.text = re.sub(r'\[(\d+)\]', lambda g: f'[{m[int(g.group(1))]}]', f.text)
    targets = sorted({o for s in NEW for c, f in all_formula_cells(p, s) for o in ORIG
                      if re.search(r"(?<![\w\]])'?" + re.escape(o) + r"'?!", f.text)})
    kd = add_ext_link(p, FOLDER + 'India_Power_Sector_DataBase.xlsx', targets) if targets else None
    nref = 0
    for s in NEW:
        for c, f in all_formula_cells(p, s):
            for o in targets:
                pat = re.compile(r"(?<![\w\]\[])(?:'" + re.escape(o) + r"'|" + re.escape(o) + r")!")
                if pat.search(f.text):
                    f.text = pat.sub(f"'[{kd}]{o}'!", f.text); nref += 1
                    for mm in REF.finditer(f.text):
                        for cell in cells_of(mm):
                            v = VAL[o][cell].value
                            if isinstance(v, (int, float)): L.set_ext_cache(p, kd, o, cell, v)
    set_author(p); p.save(out_ppt)
    print('Power_Data_PPT:', len(NEW), 'sheets; links kept', m, '; database link sheets', targets, '; formulas repointed', nref)
    # ---------- (c) demand-supply model ----------
    d = Book(dsm_path)
    kp = add_ext_link(d, FOLDER + 'Power_Data_PPT.xlsx', ['RE Model'])
    old = None
    for i, (path, rp, tgt) in L.ext_links(d).items():
        if tgt.endswith('India_Power_Sector_DataBase.xlsx'): old = i
    n = 0
    for s in openpyxl.load_workbook(dsm_path, read_only=True).sheetnames:
        for c, f in all_formula_cells(d, s):
            key = f"'[{old}]RE Model'!"
            if key in f.text:
                f.text = f.text.replace(key, f"'[{kp}]RE Model'!"); n += 1
                mm = REF.search(f.text); cell = cells_of(mm)[0]
                own = DSMV[s][c.get('r')].value           # the model's own saved result for this cell
                v = (own or 0) * (1000 if f.text.endswith('/1000') else 1)
                L.set_ext_cache(d, kp, 'RE Model', cell, v)
    note = d.get_cell('Under Construction Power Plants', 'P222')
    if note is not None:
        d.set_cell('Under Construction Power Plants', 'P222', string="<< Solar and wind additions read Power_Data_PPT sheet 'RE Model' (feed rows 38-42 solar, 77 wind)", style=note.get('s'))
    set_author(d); d.save(out_dsm)
    print('demand-supply model: RE Model formulas repointed to Power_Data_PPT:', n)

if __name__ == '__main__':
    main(*sys.argv[1:7])
