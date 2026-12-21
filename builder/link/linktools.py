"""Freeze external-link formulas to their cached values, repoint external link targets, add cached sheets to external links."""
import re, sys
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from lxml import etree
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
q = lambda t: '{%s}%s' % (NS, t)

def cells_in(rng):
    a, b = (rng.split(':') + [rng])[:2]
    ca, ra = re.match(r'([A-Z]+)(\d+)', a).groups(); cb, rb = re.match(r'([A-Z]+)(\d+)', b).groups()
    return [f'{gl(c)}{r}' for r in range(int(ra), int(rb) + 1) for c in range(ci(ca), ci(cb) + 1)]

def freeze(b, sheet, refs, only_external=True):
    """Strip formulas (keep cached value). Returns list of (ref, formula, value)."""
    sd = b.sheet(sheet).find(q('sheetData')); out = []
    for ref in refs:
        c = b.get_cell(sheet, ref)
        if c is None: continue
        f = c.find(q('f'))
        if f is None: continue
        if only_external and not re.search(r'\[\d+\]', f.text or ''): continue
        b._release_shared_master(sd, c)
        f = c.find(q('f')); ftxt = f.text
        c.remove(f)
        v = c.find(q('v'))
        if c.get('t') == 'str':
            txt = v.text if v is not None else ''
            if v is not None: c.remove(v)
            c.set('t', 'inlineStr'); is_ = etree.SubElement(c, q('is')); t = etree.SubElement(is_, q('t')); t.text = txt
            out.append((ref, ftxt, txt))
        else:
            out.append((ref, ftxt, v.text if v is not None else None))
    return out

def ext_links(b):
    """index (1-based) -> (path of externalLink xml, rels path, target)"""
    refs = b.wb.find(q('externalReferences'))
    RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    res = {}
    if refs is None: return res
    for i, e in enumerate(refs, start=1):
        rid = e.get('{%s}id' % RNS)
        tgt = next(r.get('Target') for r in b.rels if r.get('Id') == rid)
        p = 'xl/' + tgt.lstrip('/').replace('xl/', '')
        rp = 'xl/externalLinks/_rels/' + p.split('/')[-1] + '.rels'
        x = etree.fromstring(b.files[rp])
        res[i] = (p, rp, x[0].get('Target'))
    return res

def set_link_target(b, idx, new_target):
    p, rp, old = ext_links(b)[idx]
    x = etree.fromstring(b.files[rp])
    for r in x: r.set('Target', new_target); r.set('TargetMode', 'External')
    b.files[rp] = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
    return old

def set_ext_cache(b, idx, sheet, ref, value, add_sheet=True):
    p = ext_links(b)[idx][0]
    x = etree.fromstring(b.files[p])
    sn = next(x.iter(q('sheetNames')), None)
    names = [e.get('val') for e in sn] if sn is not None else []
    if sheet not in names:
        if not add_sheet: raise KeyError(sheet)
        e = etree.SubElement(sn, q('sheetName')); e.set('val', sheet); names.append(sheet)
    sid = str(names.index(sheet))
    sds = next(x.iter(q('sheetDataSet')), None)
    if sds is None:
        eb = next(x.iter(q('externalBook'))); sds = etree.SubElement(eb, q('sheetDataSet'))
    sd = next((e for e in sds if e.get('sheetId') == sid), None)
    if sd is None: sd = etree.SubElement(sds, q('sheetData')); sd.set('sheetId', sid)
    rn = ''.join(ch for ch in ref if ch.isdigit())
    row = next((e for e in sd if e.get('r') == rn), None)
    if row is None: row = etree.SubElement(sd, q('row')); row.set('r', rn)
    cell = next((e for e in row if e.get('r') == ref), None)
    if cell is None: cell = etree.SubElement(row, q('cell')); cell.set('r', ref)
    for ch in list(cell): cell.remove(ch)
    if 't' in cell.attrib: del cell.attrib['t']
    v = etree.SubElement(cell, q('v')); v.text = repr(float(value))
    b.files[p] = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)

def remove_all_links(b):
    """Remove every external link (only when no formula references remain)."""
    refs = b.wb.find(q('externalReferences'))
    if refs is None: return 0
    RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    n = 0
    for e in list(refs):
        rid = e.get('{%s}id' % RNS)
        rel = next(r for r in b.rels if r.get('Id') == rid)
        p = 'xl/' + rel.get('Target').lstrip('/').replace('xl/', '')
        rp = 'xl/externalLinks/_rels/' + p.split('/')[-1] + '.rels'
        for k in (p, rp):
            if k in b.files: del b.files[k]
            if k in b.order: b.order.remove(k)
        b.rels.remove(rel)
        for o in list(b.ct):
            if o.get('PartName') == '/' + p: b.ct.remove(o)
        n += 1
    b.wb.remove(refs)
    return n
