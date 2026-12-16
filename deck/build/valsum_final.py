"""Final deck slide 3: valuation summary moved to FY25-FY29E; revenue/EBITDA/PAT in Rs bn."""
import sys, openpyxl
from pptx import Presentation
U = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/'
JW = openpyxl.load_workbook(U + '5da63d4c-JSW_Infra_2.xlsx', data_only=True); JF, JV = JW['NewFinSumm'], JW['Valuation']
AF = openpyxl.load_workbook(U + '2c17e7f2-Adani_Ports__SEZ_1.xlsx', data_only=True)['New FinSumm']
YRS = ['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E']
jr = lambda r: [JF.cell(r, c).value for c in range(10, 15)]      # FY25..FY29E
ar = lambda r: [AF.cell(r, c).value for c in range(24, 29)]
CMPJ0 = JV['C2'].value; kJ = 320 / CMPJ0; dMC = (CMPJ0 - 320) * 2330
A_cmp, A_sh = AF['AD41'].value, 2303.939; A_ev = A_cmp * A_sh / 1000 + AF.cell(34, 25).value / 1000
D = {
 'Adani Ports': dict(rev=ar(5), ebitda=ar(7), pat=ar(15), eps=ar(16), mgn=ar(58), roe=ar(63), roic=ar(66),
                     pe=[A_cmp / e for e in ar(16)], eve=[A_ev * 1000 / e for e in ar(7)]),
 'JSW Infra': dict(rev=jr(5), ebitda=jr(7), pat=jr(15), eps=jr(16), mgn=jr(57), roe=jr(62), roic=jr(65),
                   pe=[JV.cell(23, c).value * kJ for c in range(5, 10)], eve=[JV.cell(30, c).value - dMC / JV.cell(29, c).value for c in range(5, 10)]),
}
prs = Presentation(sys.argv[1]); s = prs.slides[2]
def st(cell, txt):
    p = cell.text_frame.paragraphs[0]
    if p.runs:
        p.runs[0].text = txt
        for r in p.runs[1:]: r._r.getparent().remove(r._r)
    else: p.add_run().text = txt
tabs = {sh.name: sh.table for sh in s.shapes if sh.has_table}
# table 1: revenue / EBITDA / PAT (cols 4-8, 9-13, 14-18)
t = tabs['Table 17']
for c0, title in ((4, 'Consolidated Revenues (Rs. bn)'), (9, 'Consolidated EBITDA (Rs. bn)'), (14, 'Consolidated PAT (Rs. bn) - Adjusted for Exceptionals')):
    st(t.cell(0, c0), title)
    for j, y in enumerate(YRS): st(t.cell(1, c0 + j), y)
for r in (2, 3):
    d = D[t.cell(r, 0).text.strip()]
    for c0, key in ((4, 'rev'), (9, 'ebitda'), (14, 'pat')):
        for j, v in enumerate(d[key]): st(t.cell(r, c0 + j), f'{v / 1000:,.1f}')
# table 2: EPS / P/E / EV/EBITDA (cols 1-5, 6-10, 11-15)
t = tabs['Table 3']
for c0 in (1, 6, 11):
    for j, y in enumerate(YRS): st(t.cell(1, c0 + j), y)
for r in (2, 3):
    name = t.cell(r, 0).text.strip(); d = D[name]
    for j, v in enumerate(d['eps']): st(t.cell(r, 1 + j), f'{v:,.0f}' if name == 'Adani Ports' else f'{v:,.1f}')
    for j, v in enumerate(d['pe']): st(t.cell(r, 6 + j), f'{v:,.0f}')
    for j, v in enumerate(d['eve']): st(t.cell(r, 11 + j), f'{v:,.0f}')
# table 3: margin / RoE / RoIC (cols 1-5, 6-10, 11-15)
t = tabs['Table 7']
for c0 in (1, 6, 11):
    for j, y in enumerate(YRS): st(t.cell(1, c0 + j), y)
for r in (2, 3):
    d = D[t.cell(r, 0).text.strip()]
    for c0, key in ((1, 'mgn'), (6, 'roe'), (11, 'roic')):
        for j, v in enumerate(d[key]): st(t.cell(r, c0 + j), f'{v:.0%}')
prs.save(sys.argv[1])
for sh in s.shapes:
    if sh.has_table:
        for row in sh.table.rows: print([c.text for c in row.cells])
