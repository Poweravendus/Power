"""ACME on pages 4-6: post-QIP share count (705.985mn, ACME model Valuation C4; QIP of 100.18mn shares, Jun-26).
 MCap = CMP x shares; EV = MCap + FY26 net debt (model Valuation 'Prev year Net Debt' for FY27E); EPS FY27E-FY30E = model PAT / shares;
 P/E FY29E-FY30E at CMP; target prices @P/E on FY28E EPS. FY25-FY26 EPS left on the shares then outstanding."""
import sys, openpyxl
from pptx import Presentation
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/compsdata'); from check_links import model
PPT, OUT = sys.argv[1:3]
SH = 705.985; ND26 = 128.29958
P = Presentation(PPT); T = lambda si: [sh.table for sh in P.slides[si].shapes if getattr(sh, 'has_table', False)][0]
t4, t5, t6 = T(3), T(4), T(5)
row = lambda t: next(r for r in range(2, len(t.rows)) if t.cell(r, 0).text.startswith('Acme'))
r4, r5, r6 = row(t4), row(t5), row(t6)
def st(c, txt):
    p = c.text_frame.paragraphs[0]; p.runs[0].text = txt
    for rr in p.runs[1:]: rr._r.getparent().remove(rr._r)
num = lambda s: float(s.replace(',', '').replace('(', '-').replace(')', ''))
cmp_ = num(t4.cell(r4, 1).text); mcap = cmp_ * SH / 1000; ev = mcap + ND26
pat = {y: num(t4.cell(r4, c).text) for y, c in zip(['FY27E', 'FY28E', 'FY29E', 'FY30E'], (18, 19, 20, 21))}
m = model('ACME solar_1.xlsx')['Consolidated']; mp = {'FY27E': m['M46'].value, 'FY28E': m['N46'].value, 'FY29E': m['O46'].value, 'FY30E': m['P46'].value}
eps = {y: (mp[y] if isinstance(mp[y], (int, float)) else pat[y] * 1000) / SH for y in pat}
print('CMP', cmp_, '| MCap', round(t4.cell(r4, 2).text and num(t4.cell(r4, 2).text)), '->', round(mcap), '| EV', t4.cell(r4, 3).text, '->', round(ev))
st(t4.cell(r4, 2), f'{mcap:,.0f}'); st(t4.cell(r4, 3), f'{ev:,.0f}')
for y, c in zip(eps, (3, 4, 5, 6)):
    print(y, 'EPS', t5.cell(r5, c).text, '->', f'{eps[y]:,.0f}'); st(t5.cell(r5, c), f'{eps[y]:,.0f}')
for y, c in (('FY29E', 11), ('FY30E', 12)):
    pe = cmp_ / eps[y]; print(y, 'P/E', t5.cell(r5, c).text, '->', f'{pe:.1f}x'); st(t5.cell(r5, c), f'{pe:.1f}x')
for c, mult in ((14, 15), (15, 20), (16, 25)):
    print('TP', mult, t6.cell(r6, c).text, '->', f'{eps["FY28E"] * mult:,.0f}'); st(t6.cell(r6, c), f'{eps["FY28E"] * mult:,.0f}')
P.save(OUT)
