"""User deck: new slide 8 = before vs after the deal, P&L (revenue, EBITDA, margin, PBT, PAT, EPS), FY27E-FY30E."""
import sys
src = open(sys.path[0] + '/asset.py').read().split('Y0, H0 = 1.33, 5.42')[0]
src = src.replace('"s = prs.slides[3]"', '"s = prs.slides[7]"')
exec(src)
from pptx.oxml.ns import qn as _qn
from pptx.enum.chart import XL_LEGEND_POSITION
for sh in list(s.shapes):
    if sh.is_placeholder or sh.name == 'Source': continue
    if sh.shape_type == 3:
        rid = sh._element.find('.//' + _qn('c:chart')).get(_qn('r:id')); s.part.drop_rel(rid)
    sh._element.getparent().remove(sh._element)
for sh in s.shapes:
    if sh.is_placeholder and sh.has_text_frame and sh.text_frame.text.startswith('Before vs after'):
        sh.text_frame.paragraphs[0].runs[0].text = 'Before vs after the deal, P&L: FY30E EBITDA rises 7% and EPS 5%; FY27E–FY29E earnings are broadly unchanged'
        for r in sh.text_frame.paragraphs[0].runs[1:]: r._r.getparent().remove(r._r)
OLD = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/23690ef9-JSW_Infra_1.xlsx'
wo = openpyxl.load_workbook(OLD, data_only=True)
YRS = ['FY27E', 'FY28E', 'FY29E', 'FY30E']
cons = lambda w, r: [w['Consol'].cell(r, c).value for c in range(16, 20)]
D = {}
for tag, w in (('pre', wo), ('post', wb)):
    D[tag] = dict(rev=[x / 1000 for x in cons(w, 16)], ebitda=[x / 1000 for x in cons(w, 23)], mgn=cons(w, 24),
                  pbt=[x / 1000 for x in cons(w, 35)], pat=[x / 1000 for x in cons(w, 49)], eps=cons(w, 54))
GREYT = RGBColor(0x7F, 0x7F, 0x7F); GRN = RGBColor(0x00, 0x80, 0x3C)
X0, Y0 = 0.17, 1.33
WID = [2.53] + [1.05] * 4
SECT = [('Revenue, Rs bn', 'rev', 1), ('EBITDA, Rs bn', 'ebitda', 1), ('EBITDA margin, %', 'mgn', 'p'), ('PBT, Rs bn', 'pbt', 1),
        ('PAT (after minorities), Rs bn', 'pat', 1), ('EPS, Rs', 'eps', 2)]
rows = []
for lab, k, d in SECT: rows += [('h', lab), ('pre', k, d), ('post', k, d), ('chg', k, d)]
H = [0.24, 0.24] + [round((6.75 - Y0 - 0.48) / len(rows), 3)] * len(rows)
tbl = table(X0, Y0, WID, H, 'PNL table')
title_row(tbl, len(WID), 'Before vs after the Ramayapatnam deal: P&L (our estimates)', sz=10)
for c_, h_ in enumerate(['Year ending March'] + YRS):
    put(tbl, 1, c_, h_, True, WHITE, NAVY, L_ if c_ == 0 else C_, sz=8.5)
def fv(x, d): return '–' if x is None else (f'{x:.1%}' if d == 'p' else fmt(x, d))
for i, row in enumerate(rows):
    r = i + 2; kind = row[0]
    if kind == 'h':
        for c_ in range(len(WID)): put(tbl, r, c_, row[1] if c_ == 0 else '', True, NAVY, LIGHT, L_, sz=8.5)
        continue
    _, k, d = row
    if kind in ('pre', 'post'):
        lab = 'Before the deal' if kind == 'pre' else 'After the deal'; cells = [fv(x, d) for x in D[kind][k]]
        col = GREYT if kind == 'pre' else BLACK; bold = kind == 'post'; fill = None
        put(tbl, r, 0, lab, bold, col, None, L_, sz=8.5)
        for c_, t_ in enumerate(cells): put(tbl, r, c_ + 1, t_, bold, col, None, PP_ALIGN.RIGHT, sz=8.5)
    else:
        put(tbl, r, 0, 'Change' if d != 'p' else 'Change, pp', True, BLACK, LIGHT, L_, sz=8.5)
        for c_, (a, b) in enumerate(zip(D['pre'][k], D['post'][k])):
            if d == 'p': v_ = (b - a) * 100; t_ = '–' if abs(v_) < 0.05 else f'{v_:+.1f}'
            else:
                v_ = b / a - 1 if a else 0; t_ = '–' if abs(v_) < 0.0005 else f'{v_:+.1%}'
            put(tbl, r, c_ + 1, t_, True, BLACK if t_ == '–' else (GRN if v_ > 0 else RED), LIGHT, PP_ALIGN.RIGHT, sz=8.5)
TX1 = X0 + sum(WID); RX = TX1 + 0.15; RW = 12.83 - RX
def bars(title, key, ypos, ht, nf, mx, name):
    x, y, w, h = panel(RX, ypos, RW, ht, title, name)
    cd = CategoryChartData(); cd.categories = YRS
    cd.add_series('Before the deal', [round(v, 2) for v in D['pre'][key]]); cd.add_series('After the deal', [round(v, 2) for v in D['post'][key]])
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd); gf.name = name + ' chart'
    c = gf.chart; c.has_title = False; c.font.size = Pt(8); c.font.name = 'Calibri'
    c.has_legend = True; c.legend.position = XL_LEGEND_POSITION.TOP; c.legend.include_in_layout = False; c.legend.font.size = Pt(8)
    pl = c.plots[0]; pl.gap_width = 60; pl.overlap = 0
    for sr, col in zip(pl.series, (RGBColor(0xBF, 0xBF, 0xBF), NAVY)):
        sr.format.fill.solid(); sr.format.fill.fore_color.rgb = col
    pl.has_data_labels = True; dl = pl.data_labels; dl.number_format = nf; dl.number_format_is_linked = False; dl.font.size = Pt(8); dl.position = XL_LABEL_POSITION.OUTSIDE_END
    va = c.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = mx
    c.category_axis.tick_labels.font.size = Pt(8); c.category_axis.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
bars('EBITDA, Rs bn: higher from FY30E', 'ebitda', Y0, 2.3, '0.0', 90, 'PE')
bars('EPS, Rs: up 5% in FY30E', 'eps', Y0 + 2.4, 2.1, '0.0', 15, 'PS')
ty = Y0 + 4.6; th = 6.75 - ty
box(RX, ty, RW, th, LIGHT, None, 'PNL note box')
dE = D['post']['ebitda'][3] - D['pre']['ebitda'][3]; dP = D['post']['pat'][3] - D['pre']['pat'][3]
text(RX + 0.06, ty + 0.03, RW - 0.12, th - 0.06, [
  [('FY30E: ', 9.5, True, NAVY), (f'Ramayapatnam adds Rs {dE:.1f} bn of EBITDA, but higher interest and depreciation absorb most of it; PAT rises Rs {dP:.1f} bn and EPS {D["post"]["eps"][3] / D["pre"]["eps"][3] - 1:.0%}', 9.5, False, TXT)],
  [('FY27E–FY29E: ', 9.5, True, NAVY), ('EBITDA is unchanged; small PBT differences come from other income and depreciation, not the deal', 9.5, False, TXT)]],
  'PNL note text', anchor=MSO_ANCHOR.MIDDLE)
prs.save(sys.argv[1]); print('pnl ok', [round(x, 2) for x in D['post']['eps']], round(dE, 2), round(dP, 2))
