"""Valuation summary (pos 13): Adani Ports and JSW Infra only, from the two models; CMP as of 15-Dec-26."""
import sys, openpyxl
from pptx import Presentation
from pptx.util import Emu
U = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/'
J = openpyxl.load_workbook(U + '6e3664f3-JSW_Infra_2.xlsx', data_only=True)
A = openpyxl.load_workbook(U + '56c61a15-Adani_Ports__SEZ_1.xlsx', data_only=True)['New FinSumm']
JF, JC = J['NewFinSumm'], J['Consol']
YJ, YA = range(9, 14), range(23, 28)                     # FY24..FY28E
def jr(r): return [JF.cell(r, c).value for c in YJ]
def ar(r): return [A.cell(r, c).value for c in YA]
co = {
 'Adani Ports': dict(cmp=1837.9, sh=2303.939, nd=A.cell(34, 25).value, rev=ar(5), ebitda=ar(7), pat=ar(15), eps=ar(16),
                     mgn=ar(58), roe=ar(63), roic=ar(66), tp=('18x EV/EBITDA', '2,180'), epsd=0),
 'JSW Infra':   dict(cmp=325.65, sh=2330, nd=JC.cell(233, 15).value, rev=jr(5), ebitda=jr(7), pat=jr(15), eps=jr(16),
                     mgn=jr(57), roe=jr(62), roic=jr(65), tp=('18x EV/EBITDA', '360'), epsd=1),
}
JV = J['Valuation']   # JSW multiples taken from our valuation table (FY24..FY28E = cols 4..8)
co['JSW Infra']['pe'] = [JV.cell(23, c).value for c in range(4, 9)]
co['JSW Infra']['eve'] = [JV.cell(30, c).value for c in range(4, 9)]
for d in co.values():
    d['mcap'] = d['cmp'] * d['sh'] / 1000; d['ev'] = d['mcap'] + d['nd'] / 1000
def n0(v, d=0): return f'{v:,.{d}f}'
def pc(v): return f'{v * 100:.0f}%'
def settext(cell, txt):
    p = cell.text_frame.paragraphs[0]
    if p.runs:
        p.runs[0].text = txt
        for r in p.runs[1:]: r._r.getparent().remove(r._r)
    else: p.add_run().text = txt
prs = Presentation(sys.argv[1]); s = prs.slides[14]
for sh in list(s.shapes):
    if sh.name in ('Rectangle: Top Corners Rounded 4', 'Rectangle: Top Corners Rounded 6'):
        sh._element.getparent().remove(sh._element)
tabs = {sh.name: sh for sh in s.shapes if sh.has_table}
for name, sh in tabs.items():
    t = sh.table
    for r in list(t.rows)[2:]:
        lab = r.cells[0].text.strip()
        if lab not in co: continue
        d = co[lab]; c = list(r.cells)
        if name == 'Table 17':
            vals = [n0(d['cmp']), n0(d['mcap']), n0(d['ev'])] + [n0(v) for v in d['rev'] + d['ebitda'] + d['pat']]
        elif name == 'Table 3':
            pe = d.get('pe') or [d['cmp'] / e for e in d['eps']]
            eve = d.get('eve') or [d['ev'] * 1000 / e for e in d['ebitda']]
            cg = lambda x: (x[4] / x[2]) ** 0.5 - 1
            vals = [n0(e, d['epsd']) for e in d['eps']] + [n0(x) for x in pe] + [n0(x) for x in eve] + [pc(cg(d['pat'])), pc(cg(d['ebitda']))]
        else:
            vals = [pc(x) for x in d['mgn'] + d['roe'] + d['roic']] + list(d['tp'])
        for cell, v in zip(c[1:], vals): settext(cell, v)
    # header tweak + drop Gujarat Pipavav
    if name == 'Table 7': settext(t.cell(1, 16), '@ FY28E')
    trs = t._tbl.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}tr')
    for tr in trs:
        if 'Pipavav' in ''.join(tr.itertext()):
            h = int(tr.get('h')); tr.getparent().remove(tr); sh.height = Emu(sh.height - h)
# spread the three tables evenly between the heading and the source line
ts = [tabs[k] for k in ('Table 17', 'Table 3', 'Table 7')]
top, bottom = 1.3 * 914400, 7.05 * 914400
gap = (bottom - top - sum(t.height for t in ts)) / 2
y = top
for t in ts:
    t.top = Emu(int(y)); y += t.height + gap
for sh in s.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith('Source:'):
        p = sh.text_frame.paragraphs[0]; p.runs[0].text = ('Source: Company, Avendus Spark Research. Note: CMP as of 15-Dec-26; EV = market cap + FY26 net debt; '
            'P/E and EV/EBITDA at CMP (JSW Infra as per our valuation table); *RoIC: (EBIT minus Other Income)/(Capital Employed less Cash and CWIP); TP on 18x FY28E EV/EBITDA for both')
        for r in p.runs[1:]: r._r.getparent().remove(r._r)
        for x in sh.text_frame.paragraphs[1:]: x._p.getparent().remove(x._p)
prs.save(sys.argv[1]); print('valsum ok', {k: (round(v['mcap']), round(v['ev'])) for k, v in co.items()})
