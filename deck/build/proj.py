"""Slide 9: Ramayapatnam projections FY27E-FY32E (operations, P&L after revenue share, capex, ROCE, FCFF) from the model's Ramayapatnam sheet."""
import sys
src = open(sys.path[0] + '/asset.py').read().split('Y0, H0 = 1.33, 5.42')[0]
src = src.replace('"s = prs.slides[3]"', '"s = prs.slides[8]"')
exec(src)
A_ = wb['Assumptions']
COLS = list(range(16, 22))                       # P..U = FY27E..FY32E
YRS = ['FY27E', 'FY28E', 'FY29E', 'FY30E', 'FY31E', 'FY32E']
g = lambda r: [R_.cell(r, c).value or 0 for c in COLS]
RS, TAX = R_['N211'].value, R_['N213'].value
cap, ut, vol, real = g(207), g(208), g(209), g(210)
rev, ebitda, dep, ebit = g(212), g(214), g(28), g(30)
cap1, prem, gst, gstcr, cap2 = g(218), g(220), g(222), g(231), g(241)
ce, roce = g(273), [R_.cell(280, c).value if isinstance(R_.cell(280, c).value, (int, float)) else 0 for c in COLS]
rshare = [x * RS for x in rev]
ebitda_pre = [e + r for e, r in zip(ebitda, rshare)]
tax_ebit = [max(0, x) * TAX for x in ebit]
capex_tot = [a + b + c + d for a, b, c, d in zip(cap1, prem, gst, cap2)]
fcff = [e - t - cx + gc for e, t, cx, gc in zip(ebitda, tax_ebit, capex_tot, gstcr)]
cum = [sum(fcff[:i + 1]) for i in range(6)]
roce_post = [x * (1 - TAX) / c if c and x > 0 else 0 for x, c in zip(ebit, ce)]
bn = lambda v: [x / 1000 for x in v]
pct = lambda v: [f'{x:.0%}' if x else '–' for x in v]
f1 = lambda v, d=1: [fmt(x, d) if x else '–' for x in v]
per_t = lambda v: [fmt(x / y, 0) if y else '–' for x, y in zip(v, vol)]
ROWS = [
 ('h', 'Operations'),
 ('r', 'Capacity, MTPA (Phase II adds ~34 MTPA from FY33E)', f1(cap, 0)),
 ('r', 'Utilisation, %', pct(ut)),
 ('b', 'Volume, MT', f1(vol)),
 ('r', 'Realisation, Rs/t (+3% a year from FY31E)', f1(real, 0)),
 ('h', 'P&L, Rs bn'),
 ('b', 'Gross revenue', f1(bn(rev))),
 ('r', f'Less: revenue share to APMB ({RS:.2%} of gross)', [f'({x:.1f})' if x else '–' for x in bn(rshare)]),
 ('r', 'EBITDA before revenue share', f1(bn(ebitda_pre))),
 ('i', '  margin before revenue share, %', pct([e / r if r else 0 for e, r in zip(ebitda_pre, rev)])),
 ('b', 'EBITDA after revenue share', f1(bn(ebitda))),
 ('i', '  margin after revenue share, %', pct([e / r if r else 0 for e, r in zip(ebitda, rev)])),
 ('i', '  EBITDA, Rs/t (revenue share, Rs/t)', [f'{e / v:.0f} ({s / v:.0f})' if v else '–' for e, s, v in zip(ebitda, rshare, vol)]),
 ('r', 'Less: depreciation (4.5% of Rs 67 bn)', [f'({x:.1f})' if x else '–' for x in bn(dep)]),
 ('b', 'EBIT', f1(bn(ebit))),
 ('h', 'Capex, Rs bn'),
 ('r', 'Phase I capex (ex-GST)', f1(bn(cap1))),
 ('r', 'Upfront premium to APMB', f1(bn(prem))),
 ('r', 'GST on equipment (recovered FY30–32E)', f1(bn(gst))),
 ('r', 'Phase II capex (34 → 68 MTPA)', f1(bn(cap2))),
 ('b', 'Total capex and premium', f1(bn(capex_tot))),
 ('h', 'Returns and cash flow, Rs bn'),
 ('r', 'Capital employed', f1(bn(ce))),
 ('b', 'ROCE, pre-tax (EBIT / capital employed), %', [f'{x:.1%}' if x else '–' for x in roce]),
 ('r', 'ROCE, post-tax at 25.17% tax, %', [f'{x:.1%}' if x else '–' for x in roce_post]),
 ('r', 'FCFF = EBITDA – tax on EBIT – capex + GST credit', [fmt(x, 1) for x in bn(fcff)]),
 ('b', 'Cumulative FCFF', [fmt(x, 1) for x in bn(cum)]),
]
X0, Y0 = 0.17, 1.33
WID = [3.55] + [0.86] * 6
H = [0.24, 0.24] + [round((6.75 - Y0 - 0.48) / len(ROWS), 3)] * len(ROWS)
tbl = table(X0, Y0, WID, H, 'Proj table')
title_row(tbl, len(WID), 'Ramayapatnam Phase I and II: our projections, FY27E–FY32E (COD Mar-29E)', sz=10)
for c, h in enumerate(['Rs mn unless stated'.replace('Rs mn unless stated', 'Year ending March')] + YRS):
    put(tbl, 1, c, h, True, WHITE, NAVY, L_ if c == 0 else C_, sz=9)
for i, row in enumerate(ROWS):
    r = i + 2; k = row[0]
    if k == 'h':
        for c in range(len(WID)): put(tbl, r, c, row[1] if c == 0 else '', True, NAVY, LIGHT, L_, sz=9)
        continue
    bold = k == 'b'; col = RGBColor(0x59, 0x59, 0x59) if k == 'i' else BLACK
    put(tbl, r, 0, row[1], bold, col, None, L_, sz=9)
    for c, t_ in enumerate(row[2]):
        put(tbl, r, c + 1, t_, bold, RED if (t_.startswith('(') and 'FCFF' in row[1]) else col, None, PP_ALIGN.RIGHT, sz=9)
# ---------------- right panel: what the numbers say
RX = X0 + sum(WID) + 0.15; RW = 12.83 - RX
x, y, w, h = panel(RX, Y0, RW, 5.42, 'What the numbers say', 'PJ')
yr30 = 3
paras = [
  ('bullet', [('Cash goes out first: ', 9.5, True, NAVY), (f'Rs {sum(capex_tot[:3]) / 1000:.0f} bn spent over FY27–29E before the first tonne; FCFF turns positive only in FY30E (Rs {fcff[3] / 1000:.1f} bn, helped by GST refunds)', 9.5, False, TXT)]),
  ('bullet', [('Revenue share is the big cost: ', 9.5, True, NAVY), (f'~Rs {rshare[3] / vol[3]:.0f}/t ({RS:.2%} of revenue), taking EBITDA margin from ~{ebitda_pre[3] / rev[3]:.0%} to {ebitda[3] / rev[3]:.0%}', 9.5, False, TXT)]),
  ('bullet', [('Low returns in Phase I: ', 9.5, True, NAVY), (f'pre-tax ROCE of {roce[3]:.1%}–{roce[5]:.1%} in FY30–32E on ~Rs {ce[3] / 1000:.0f}–{ce[5] / 1000:.0f} bn of capital; at PAT level the project only breaks even in FY32E', 9.5, False, TXT)]),
  ('bullet', [('Phase II is the lever: ', 9.5, True, NAVY), (f'Rs {sum(cap2) / 1000:.0f} bn in FY31–32E (~Rs {A_["L1642"].value / 1000:.1f} bn/MTPA vs Rs {A_["L1641"].value / 1000:.1f} bn for Phase I) doubles capacity to 68 MTPA from FY33E, which is when returns should lift', 9.5, False, TXT)]),
  ('bullet', [('Not in our numbers: ', 9.5, True, RED), ('interim cargo before COD, BPCL marine fees (~Rs 80–100/t) and interest during construction', 9.5, False, TXT)]),
]
text(x + 0.03, y + 0.08, w - 0.06, 3.05, paras, 'PJ text')
cy_ = y + 3.2
text(x, cy_, w, 0.22, [[('FCFF by year, Rs bn', 9, True, NAVY)]], 'PJ chart title')
cd = CategoryChartData(); cd.categories = [y_[2:] for y_ in YRS]; cd.add_series('FCFF', [round(v_ / 1000, 1) for v_ in fcff])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(cy_ + 0.2), Inches(w), Inches(y + h - cy_ - 0.25), cd); gf.name = 'PJ FCFF chart'
ch_ = gf.chart; ch_.has_legend = False; ch_.has_title = False; ch_.font.size = Pt(8.5); ch_.font.name = 'Calibri'
pl_ = ch_.plots[0]; pl_.gap_width = 60
for i_, v_ in enumerate(fcff):
    pt = pl_.series[0].points[i_]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = NAVY if v_ > 0 else RED
    dl = pt.data_label; dl.has_text_frame = True; dl.text_frame.text = f'{v_ / 1000:.1f}'; dl.position = XL_LABEL_POSITION.OUTSIDE_END
    f_ = dl.text_frame.paragraphs[0].runs[0].font; f_.size = Pt(8.5); f_.bold = True; f_.color.rgb = TXT
va = ch_.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = -48; va.maximum_scale = 14
ca = ch_.category_axis; ca.tick_labels.font.size = Pt(8.5); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
from pptx.enum.chart import XL_TICK_LABEL_POSITION
ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
prs.save(sys.argv[1]); print('proj ok', [round(x) for x in fcff])
