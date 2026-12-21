"""Apply user-approved edits to a COPY of the demand-supply model. Every edit is listed in EDITS and logged in a Change_Log sheet.
XML-level edits only (charts and external links untouched)."""
import sys, json
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book
from openpyxl.utils import get_column_letter as gl
SRC = '/tmp/claude-0/s/825975579187/scratchpad/dsm/m.xlsx'
OUT = '/home/user/Power/India_Power_Demand_Supply_Model_v3.xlsx'
from lxml import etree as _et
NSM='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
def set_ext_cache(b, link, sheet, ref, value):
    path=f'xl/externalLinks/externalLink{link}.xml'
    x=_et.fromstring(b.files[path]); q=lambda t:'{%s}%s'%(NSM,t)
    names=[e.get('val') for e in x.iter(q('sheetName'))]; sid=str(names.index(sheet))
    sds=next(x.iter(q('sheetDataSet')))
    sd=next((e for e in sds if e.get('sheetId')==sid), None)
    if sd is None: sd=_et.SubElement(sds,q('sheetData')); sd.set('sheetId',sid)
    rn=''.join(ch for ch in ref if ch.isdigit())
    row=next((e for e in sd if e.get('r')==rn), None)
    if row is None: row=_et.SubElement(sd,q('row')); row.set('r',rn)
    cell=next((e for e in row if e.get('r')==ref), None)
    if cell is None: cell=_et.SubElement(row,q('cell')); cell.set('r',ref)
    for ch in list(cell): cell.remove(ch)
    if 't' in cell.attrib: del cell.attrib['t']
    v=_et.SubElement(cell,q('v')); v.text=repr(float(value))
    b.files[path]=_et.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
import linktools as LT
EDITS = json.load(open('/tmp/claude-0/s/825975579187/scratchpad/dsm/edits.json'))
b = Book(SRC)
blue = b.style(color='0000FF', fmt='#,##0')
log = []
for e in EDITS:
    if e.get('extcache'):
        if e.get('add_sheet'): LT.set_ext_cache(b, e['link'], e['xsheet'], e['cell'], e['new'], add_sheet=True)
        else: set_ext_cache(b, e['link'], e['xsheet'], e['cell'], e['new'])
        log.append(e); continue
    if e.get('linktarget'):
        e['old'] = LT.set_link_target(b, e['linktarget'], e['new']); log.append(e); continue
    if e.get('freeze'):
        fr = LT.freeze(b, e['sheet'], LT.cells_in(e['range'])); e['cell'] = e['range']; e['new'] = f'values ({len(fr)} cells)'; log.append(e); continue
    c = b.get_cell(e['sheet'], e['cell'])
    st = int(c.get('s')) if c is not None and c.get('s') else None
    if str(e['new']).startswith('='): kw = {'formula': e['new'][1:]}
    elif e.get('string'): kw = {'string': e['new']}
    else: kw = {'value': e['new']}
    if e.get('green'):
        st = b.style(color='008000', fmt='#,##0_);(#,##0)')
    elif e.get('note_style'):
        st = b.style(italic=True, color='7F7F7F')
    elif e.get('style_copy'):
        sc = b.get_cell(e['sheet'], e['style_copy']); st = int(sc.get('s')) if sc is not None and sc.get('s') else st
    elif e.get('style_from'):
        sf = b.get_cell(e['sheet'], e['style_from']); st = int(sf.get('s'))
    elif e.get('blue'):
        st = blue
    b.set_cell(e['sheet'], e['cell'], style=st, **kw)
    log.append(e)
TMP = OUT.replace('.xlsx', '_phase1.tmp.xlsx')
b.save(TMP)
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/dsm')
import rebuild_coal
b = Book(TMP)
rlog, first, last, layout = rebuild_coal.rebuild(b, TMP)
log += rlog
import os
L = b.add_sheet('Change_Log', widths={'B': 6, 'C': 22, 'D': 10, 'E': 34, 'F': 34, 'G': 70, 'H': 16, 'I': 14})
hdr = b.style(bold=True, color='FFFFFF', fill='336699'); t = b.style(); red = b.style(color='FF0000')
b.set_cell(L, 'B1', string='Change log – edits to the user\'s demand-supply model (only user-approved changes)', style=red)
for j, h in enumerate(['#', 'Sheet', 'Cell', 'Old (formula / value)', 'New', 'Why / evidence', 'Approved', 'Date']):
    b.set_cell(L, f'{gl(2+j)}3', string=h, style=hdr)
for i, e in enumerate(log):
    for j, v in enumerate([str(i + 1), e['sheet'], e['cell'], str(e['old']), str(e['new']), e['why'], e['approved'], e['date']]):
        b.set_cell(L, f'{gl(2+j)}{4+i}', string=v, style=t)
b.save(OUT); os.remove(TMP); print('saved', OUT, len(log), 'log rows', first, last)
