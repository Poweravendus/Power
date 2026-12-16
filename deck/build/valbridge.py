"""User deck v2, new slide 8: FY30E value per share before vs after the deal (EV/EBITDA bridge, multiple sensitivity, long-term view)."""
import sys
src = open(sys.path[0] + '/asset.py').read().split('Y0, H0 = 1.33, 5.42')[0]
src = src.replace('"s = prs.slides[3]"', '"s = prs.slides[7]"')
exec(src)
from pptx.enum.chart import XL_TICK_LABEL_POSITION
from pptx.oxml.ns import qn as _qn
# ---- clear the copied valuation content (keep title placeholder, page number, source)
for sh in list(s.shapes):
    if sh.is_placeholder or sh.name == 'Source': continue
    if sh.shape_type == 3:   # chart: drop its relationship too
        rid = sh._element.find('.//' + _qn('c:chart')).get(_qn('r:id')); s.part.drop_rel(rid)
    sh._element.getparent().remove(sh._element)
for sh in s.shapes:
    if sh.is_placeholder and sh.has_text_frame and sh.text_frame.text.startswith('Valuation'):
        sh.text_frame.paragraphs[0].runs[0].text = 'Valuation impact: Ramayapatnam lifts our FY30E value by ~Rs 29/share (+6%) at 18x, and adds value at any multiple above ~5x'
        for r in sh.text_frame.paragraphs[0].runs[1:]: r._r.getparent().remove(r._r)
    if sh.name == 'Source':
        p = sh.text_frame.paragraphs[0]; p.runs[0].text = ('Source: Company, Avendus Spark Research. Note: value per share = (multiple × FY30E EBITDA – FY29E net debt) / 2,330 mn shares, as in our valuation table; '
                                                           '"before" = our model prior to the Ramayapatnam award; all estimates are Avendus Spark')
        for r in p.runs[1:]: r._r.getparent().remove(r._r)
OLD = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/23690ef9-JSW_Infra_1.xlsx'
VO = openpyxl.load_workbook(OLD, data_only=True)['Valuation']; VN = wb['Valuation']
SH = VN['C3'].value
eb = {'pre': VO['J29'].value / 1000, 'post': VN['J29'].value / 1000}
nd = {'pre': VO['I15'].value / 1000, 'post': VN['I15'].value / 1000}
MULT = 18
ev = {k: MULT * eb[k] for k in eb}; eq = {k: ev[k] - nd[k] for k in eb}; ps = {k: eq[k] / SH * 1000 for k in eb}
d_ev_ps = (ev['post'] - ev['pre']) / SH * 1000; d_nd_ps = (nd['post'] - nd['pre']) / SH * 1000
Y0 = 1.33
# ---------------- left: waterfall
LW = 5.6
x, y, w, h = panel(0.17, Y0, LW, 3.45, f'FY30E value per share at {MULT}x EV/EBITDA, Rs: before → after', 'VB')
cats = ['Before the deal', f'Higher EBITDA\n(+Rs {eb["post"] - eb["pre"]:.1f} bn × {MULT}x)', 'Higher net debt\n(FY29E)', 'After the deal']
vis = [ps['pre'], d_ev_ps, -d_nd_ps, ps['post']]
base = [0, ps['pre'], ps['pre'] + d_ev_ps + d_nd_ps * -1 if False else ps['pre'] + d_ev_ps - d_nd_ps, 0]
cd = CategoryChartData(); cd.categories = cats; cd.add_series('base', base); cd.add_series('value', [abs(v) for v in vis])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(x), Inches(y + 0.05), Inches(w), Inches(h - 0.05), cd); gf.name = 'VB waterfall'
c = gf.chart; c.has_legend = False; c.has_title = False; c.font.size = Pt(8.5); c.font.name = 'Calibri'
pl = c.plots[0]; pl.gap_width = 55; pl.overlap = 100
sb, sv = pl.series; sb.format.fill.background(); sb.format.line.fill.background()
for i, col in enumerate([RGBColor(0xA6, 0xA6, 0xA6), NAVY, RED, DARK]):
    pt = sv.points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
    dl = pt.data_label; dl.has_text_frame = True
    dl.text_frame.text = f'{vis[i]:+.1f}' if i in (1, 2) else f'{vis[i]:.0f}'
    dl.position = XL_LABEL_POSITION.INSIDE_END
    f_ = dl.text_frame.paragraphs[0].runs[0].font; f_.size = Pt(10); f_.bold = True; f_.color.rgb = WHITE
va = c.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 400; va.maximum_scale = 560
c.category_axis.tick_labels.font.size = Pt(8.5); c.category_axis.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
text(0.25, Y0 + 0.3, 2.4, 0.6, [[(f'+Rs {ps["post"] - ps["pre"]:.1f}/share', 13, True, NAVY)], [(f'+{ps["post"] / ps["pre"] - 1:.1%} on FY30E value', 8.5, False, TXT)], [('axis starts at Rs 400', 7.5, False, RGBColor(0x7F, 0x7F, 0x7F))]], 'VB stat')
# ---------------- right: bridge table + sensitivity
RX = 0.17 + LW + 0.15; RW = 12.83 - RX
W1 = [2.75, (RW - 2.75) / 3, (RW - 2.75) / 3, (RW - 2.75) / 3]
H1 = [0.24, 0.24] + [0.26] * 5
t1 = table(RX, Y0, W1, H1, 'VB bridge table')
title_row(t1, 4, f'FY30E valuation bridge at {MULT}x', sz=9.5)
for c_, h_ in enumerate(['Rs bn unless stated', 'Before', 'After', 'Change']):
    put(t1, 1, c_, h_, True, WHITE, NAVY, L_ if c_ == 0 else C_, sz=9)
ROWS = [('FY30E EBITDA', eb, 1, False), (f'Enterprise value ({MULT}x)', ev, 1, False), ('Less: net debt, FY29E', nd, 1, False),
        ('Equity value', eq, 1, True), ('Value per share, Rs', {k: ps[k] for k in ps}, 1, True)]
for i, (lab, dct, d, b) in enumerate(ROWS):
    r = i + 2; ch = dct['post'] - dct['pre']; good = ch > 0 if 'debt' not in lab else ch < 0
    fill = LIGHT if b else None
    put(t1, r, 0, lab, b, BLACK, fill, L_, sz=9)
    put(t1, r, 1, fmt(dct['pre'], d), b, RGBColor(0x7F, 0x7F, 0x7F), fill, PP_ALIGN.RIGHT, sz=9)
    put(t1, r, 2, fmt(dct['post'], d), b, BLACK, fill, PP_ALIGN.RIGHT, sz=9)
    put(t1, r, 3, ('+' if ch > 0 else '') + fmt(ch, d), True, RGBColor(0x00, 0x80, 0x3C) if good else RED, fill, PP_ALIGN.RIGHT, sz=9)
sy = Y0 + sum(H1) + 0.15
MS = [(10, 31), (12, 32), (15, 33), (18, 34), (20, 35)]
W2 = [2.75] + [(RW - 2.75) / 5] * 5
H2 = [0.24, 0.24] + [0.26] * 4
t2 = table(RX, sy, W2, H2, 'VB sensitivity table')
title_row(t2, 6, 'Sensitivity: FY30E value per share by EV/EBITDA multiple, Rs', sz=9.5)
for c_, h_ in enumerate(['EV/EBITDA multiple'] + [f'{m}x' for m, _ in MS]):
    put(t2, 1, c_, h_, True, WHITE, NAVY, L_ if c_ == 0 else C_, sz=9)
pre_ = [VO.cell(r, 10).value for _, r in MS]; post_ = [VN.cell(r, 10).value for _, r in MS]
for i, (lab, vals, b, col) in enumerate((('Before the deal', pre_, False, RGBColor(0x7F, 0x7F, 0x7F)), ('After the deal', post_, True, BLACK),
                                         ('Change, Rs/share', [b_ - a_ for a_, b_ in zip(pre_, post_)], True, RGBColor(0x00, 0x80, 0x3C)),
                                         ('Change, %', [b_ / a_ - 1 for a_, b_ in zip(pre_, post_)], False, RGBColor(0x00, 0x80, 0x3C)))):
    r = i + 2; fill = LIGHT if i >= 2 else None
    put(t2, r, 0, lab, b, BLACK, fill, L_, sz=9)
    for c_, v_ in enumerate(vals):
        t_ = f'{v_:+.1%}' if i == 3 else (('+' if i == 2 else '') + fmt(v_, 0 if i < 2 else 1))
        put(t2, r, c_ + 1, t_, b, col, fill, PP_ALIGN.RIGHT if False else C_, sz=9)
# highlight the 18x column
hx = RX + W2[0] + 3 * W2[1]
hb = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(hx), Inches(sy + 0.24), Inches(W2[1]), Inches(sum(H2) - 0.24))
hb.name = 'VB 18x box'; hb.fill.background(); hb.shadow.inherit = False; hb.line.color.rgb = RED; hb.line.width = Pt(1.5); hb.line.dash_style = MSO_LINE.DASH
# ---------------- bottom: long-term view
by = Y0 + 3.45 + 0.15; bh = 6.75 - by
rv = R_
ram40 = rv['AC312'].value / 1000; ram30 = rv['S312'].value / 1000
brk = (nd['post'] - nd['pre']) / (eb['post'] - eb['pre'])
apmb = ((MULT * ram30) - (rv['S77'].value - rv['S105'].value) / 1000) * rv['N212'].value / SH * 1000
x, y, w, h = panel(0.17, by, LW, bh, 'Why the deal is accretive', 'LT')
text(x + 0.03, y + 0.04, w - 0.06, h - 0.08, [
  ('bullet', [('More value than debt: ', 10.5, True, NAVY), (f'the deal adds Rs {eb["post"] - eb["pre"]:.1f} bn of FY30E EBITDA for Rs {nd["post"] - nd["pre"]:.0f} bn more FY29E net debt, so it adds value at any multiple above ~{brk:.0f}x', 10.5, False, TXT)]),
  ('bullet', [('Accretion grows over time: ', 10.5, True, NAVY), (f'Ramayapatnam EBITDA rises from Rs {ram30:.1f} bn in FY30E to ~Rs {ram40:.0f} bn by FY40E in our DCF as Phase II (Rs 25 bn, ~Rs 0.7 bn/MTPA) fills', 10.5, False, TXT)]),
  ('bullet', [('Earlier earnings, lower risk: ', 10.5, True, NAVY), ('a state-built port earns from FY30E, while Keni (still awaiting environmental clearance) adds nothing before FY32E in either case', 10.5, False, TXT)])], 'LT text')
x, y, w, h = panel(RX, by, RW, bh, 'What to keep in mind', 'CV')
text(x + 0.03, y + 0.04, w - 0.06, h - 0.08, [
  ('bullet', [('Keni timing flatters the bridge: ', 10.5, True, RED), ('FY29E net debt is ~Rs 15 bn lower than it would be because Keni capex moves out of FY28–29E; that spend is deferred, not removed', 10.5, False, TXT)]),
  ('bullet', [('APMB’s 12%: ', 10.5, True, RED), (f'this bridge does not deduct the state’s 12% of Ramayapatnam’s equity value, worth ~Rs {apmb:.0f}/share at {MULT}x', 10.5, False, TXT)]),
  ('bullet', [('Low returns early: ', 10.5, True, RED), ('post-tax ROCE of ~2–4% in FY30–32E is below the cost of capital; the value case rests on Ramayapatnam earning the group multiple', 10.5, False, TXT)])], 'CV text')
prs.save(sys.argv[1]); print('valbridge ok', round(ps['pre'], 1), round(ps['post'], 1), round(brk, 1), round(apmb, 1))
