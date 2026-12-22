"""Build the user's Solar_Demand_Supply.xlsx (user format) with:
 - Demand: FY27E-FY30E additions by segment linked to India_Power_Demand_Supply_Model.xlsx
   ('Under Construction Power Plants' rows 224-229) + a capacity check row vs 'Model with Storage' row 122
 - Supply: verified capacity updates (company filings / MNRE ALMM List-II) with a Change_Log sheet
XML-level edits keep the user's formatting."""
import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
from lxml import etree
from xlsxpatch import Book
import linktools as L
SRC, OUT, DSM = sys.argv[1], sys.argv[2], '/home/user/Power/linked/India_Power_Demand_Supply_Model.xlsx'
TARGET = 'file:///Y:\\9%20Broking\\Bharani\\2026\\96%20(Nov)%203QFY27%20REPORT\\Power%20Sector%20Update\\Power%20Sector%20Models\\India_Power_Demand_Supply_Model.xlsx'
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'; RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
q = lambda t: '{%s}%s' % (NS, t)

def add_ext_link(b, target, sheets):
    n = 1 + sum(1 for k in b.files if k.startswith('xl/externalLinks/externalLink'))
    p = f'xl/externalLinks/externalLink{n}.xml'; rp = f'xl/externalLinks/_rels/externalLink{n}.xml.rels'
    names = ''.join(f'<sheetName val="{s}"/>' for s in sheets)
    b.files[p] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><externalLink xmlns="{NS}" xmlns:r="{RNS}"><externalBook r:id="rId1">'
                  f'<sheetNames>{names}</sheetNames><sheetDataSet/></externalBook></externalLink>').encode()
    b.files[rp] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   f'<Relationship Id="rId1" Type="{RNS}/externalLinkPath" Target="{target}" TargetMode="External"/></Relationships>').encode()
    b.order += [p, rp]
    rid = 'rId' + str(max(int(r.get('Id')[3:]) for r in b.rels if r.get('Id', '')[3:].isdigit()) + 1)
    r = etree.SubElement(b.rels, '{http://schemas.openxmlformats.org/package/2006/relationships}Relationship')
    r.set('Id', rid); r.set('Type', f'{RNS}/externalLink'); r.set('Target', f'externalLinks/externalLink{n}.xml')
    o = etree.SubElement(b.ct, '{http://schemas.openxmlformats.org/package/2006/content-types}Override')
    o.set('PartName', '/' + p); o.set('ContentType', 'application/vnd.openxmlformats-officedocument.spreadsheetml.externalLink+xml')
    refs = b.wb.find(q('externalReferences'))
    if refs is None:
        refs = etree.Element(q('externalReferences'))
        anchor = b.wb.find(q('sheets')); nxt = anchor.getnext()
        # externalReferences goes after sheets/functionGroups, before definedNames/calcPr
        while nxt is not None and etree.QName(nxt).localname == 'functionGroups': anchor = nxt; nxt = nxt.getnext()
        anchor.addnext(refs)
    e = etree.SubElement(refs, q('externalReference')); e.set('{%s}id' % RNS, rid)
    return len(refs)

b = Book(SRC)
V = openpyxl.load_workbook(SRC, data_only=True)
DV = openpyxl.load_workbook(DSM, data_only=True)
UC, MS = 'Under Construction Power Plants', 'Model with Storage'
idx = add_ext_link(b, TARGET, [UC, MS])
X = f'[{idx}]'
log = []
st = lambda sh, ref: (b.get_cell(sh, ref).get('s') if b.get_cell(sh, ref) is not None else None)

# ---- Demand: link FY27E-FY30E additions to the demand-supply model (UC sheet cols G..J = FY27..FY30)
for uc, col in zip('GHIJ', 'JKLM'):
    f = {10: f"'{X}{UC}'!{uc}225/1000",
         11: f"('{X}{UC}'!{uc}227+'{X}{UC}'!{uc}228)/1000",
         12: f"'{X}{UC}'!{uc}224/1000",
         13: f"'{X}{UC}'!{uc}229/1000"}
    for r, fx in f.items():
        old = V['Demand'][f'{col}{r}'].value
        b.set_cell('Demand', f'{col}{r}', formula=fx, style=st('Demand', f'{col}{r}'))
        log.append(('Demand', f'{col}{r}', old, '=' + fx, 'Linked to demand-supply model (solar additions by segment)'))
    for r in range(224, 231):
        L.set_ext_cache(b, idx, UC, f'{uc}{r}', DV[UC][f'{uc}{r}'].value or 0)
# capacity check row vs Model with Storage row 122 (AB..AF = FY26..FY30)
b.set_cell('Demand', 'B15', string='Check: total capacity less demand-supply model (should be 0)', style=st('Demand', 'B14'))
for col, mc in zip('IJKLM', ['AB', 'AC', 'AD', 'AE', 'AF']):
    b.set_cell('Demand', f'{col}15', formula=f"{col}7-'{X}{MS}'!{mc}122/1000", style=st('Demand', f'{col}14'))
    L.set_ext_cache(b, idx, MS, f'{mc}122', DV[MS][f'{mc}122'].value)
log.append(('Demand', 'B15:M15', None, 'check row', "Total solar capacity less 'Model with Storage' row 122"))

# ---- Supply: verified updates (cell, expected old, new, source)
U = [('I21', 49.75, 31.75, 'Module Others FY26: total set to ALMM List-I enlisted capacity ~172GW at 31-Mar-2026 (IREDA Annual Report FY26 p.201; MNRE data)'),
     ('K4', 15, 20, 'Reliance module FY28E: Reliance Q2FY27 results, company filings (module 6+GW now, 20GW early CY27)'),
     ('J6', 10.31, 16.31, 'Emmvee module FY27E: Emmvee Jul-2026 filing p.3 and Q1FY27 presentation p.9 (module line Dec-2026; 16.3GW modules)'),
     ('J11', 6, 10, 'Adani module FY27E: Adani Enterprises Q2FY27 investor presentation p.15 (10GW operational)'),
     ('K25', 11.24, 20, 'Reliance cell FY28E: Reliance Q2FY27 results, company filings (cells ~5GW now, 20GW in H1 CY27)'),
     ('L25', 16.24, 20, 'Reliance cell FY29E: as above'),
     ('M25', 16.24, 20, 'Reliance cell FY30E: as above'),
     ('J28', 0, 7.117, 'Avaada cell FY27E: MNRE ALMM List-II Rev-15 (26-Nov-2026), 7,117MW enlisted (company: 3GW line of a 6GW Nagpur plant operational Jul-2026)'),
     ('K28', 6, 7.117, 'Avaada cell FY28E: kept at FY27 enlisted level (was below it)'),
     ('J26', 10.4, 15.4, 'Waaree cell FY27E: Waaree Q2FY27 investor presentation p.19 (5.4GW operating + 10GW Unn cell plant, timeline FY2027); Annual Report FY26 p.9 (15.4GW)'),
     ('J29', 4, 10, 'Adani cell FY27E: Adani Enterprises Q2FY27 investor presentation p.15 (4GW operating + 6GW commissioning by FY27 year-end)'),
     ('J32', 0, 2.407, 'Grew cell FY27E: MNRE ALMM List-II Rev-15, 2,407MW enlisted'),
     ('K34', 5.94, 8.94, 'Emmvee cell FY28E: Emmvee Annual Report FY26 p.28 (8.94GW cells by FY28; cell line Mar-2027)'),
     ('J35', 0, 2.4, 'Saatvik cell FY27E: Saatvik Annual Report FY26 p.36 (Odisha cell phase-1 2.4GW ramping up)'),
     ('J42', 0.12, 7.605, 'Cell Others FY27E: + Websol 1.202, Evervolt 1.074, Fujiyama 1.077, Gopin 2.42, Ampin 1.16, Renewsys 0.552 (ALMM List-II Rev-15)'),
     ('K42', 0.12, 7.605, 'Cell Others FY28E: as FY27E'), ('L42', 0.12, 7.605, 'Cell Others FY29E: as FY27E'), ('M42', 0.12, 7.605, 'Cell Others FY30E: as FY27E'),
     ('I48', 0.5, 0, 'Indosolar ingot-wafer FY26: no operating plant in Waaree Q2FY27 investor presentation p.19 facility list'),
     ('L54', 0, 9, 'Vikram ingot-wafer FY29E: Vikram Solar Nov-2026 filing p.2 (9GW ingot-wafer by FY29)'),
     ('M54', 10, 12, 'Vikram ingot-wafer FY30E: Vikram Solar Annual Report FY26 p.20 (two 6GW plants, FY29 and FY30 = 12GW)')]
for ref, old, new, src in U:
    cur = V['Supply'][ref].value
    assert abs((cur or 0) - old) < 0.01, (ref, cur, old)
    b.set_cell('Supply', ref, value=new, style=st('Supply', ref))
    log.append(('Supply', ref, cur, new, src))

# ---- Change log
CL = 'Change_Log'
b.add_sheet(CL, widths={'A': 5, 'B': 10, 'C': 9, 'D': 16, 'E': 40, 'F': 90})
hs = b.style(bold=True, color='FFFFFF', fill='336699'); ns = b.style(size=9)
for j, h in enumerate(['#', 'Sheet', 'Cell', 'Old', 'New', 'Why / source']): b.set_cell(CL, f"{'ABCDEF'[j]}1", string=h, style=hs)
for i, (sh, ref, old, new, why) in enumerate(log, 2):
    b.set_cell(CL, f'A{i}', value=i - 1, style=ns); b.set_cell(CL, f'B{i}', string=sh, style=ns); b.set_cell(CL, f'C{i}', string=ref, style=ns)
    b.set_cell(CL, f'D{i}', string='' if old is None else str(round(old, 3) if isinstance(old, float) else old), style=ns)
    b.set_cell(CL, f'E{i}', string=str(new), style=ns); b.set_cell(CL, f'F{i}', string=why, style=ns)
r = len(log) + 3
for k, t in enumerate(["Not changed (flagged): Vikram cells FY27E 3GW (company: 9GW plant, first cells Dec-2026, phased ramp); Indosolar ingot-wafer 5GW from FY27E (not in Waaree filings, possible overlap with Waaree Nagpur 10GW);",
                       "Rayzon cells (not yet on ALMM List-II); ReNew cells 2.5GW (ALMM List-II shows 1.77GW); cell totals are company nameplate; ALMM List-II enlisted was ~27GW at Mar-2026 and ~49GW at Nov-2026 (Ind-Ra);",
                       "Premier Energies: user's model, not changed. Edits made 22-Dec-2026 at the user's request (Claude)."]):
    b.set_cell(CL, f'B{r + k}', string=t, style=ns)
b.save(OUT); print('saved', OUT, 'changes', len(log), 'ext link idx', idx)
