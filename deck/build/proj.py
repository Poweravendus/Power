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
gb = g(228)                                                   # Phase I gross block (Rs 67 bn from COD)
roce_pre = [e / k if k and e > 0 else 0 for e, k in zip(ebit, gb)]
roce_post = [x * (1 - TAX) for x in roce_pre]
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
 ('i', '  EBITDA, Rs/t (revenue share, Rs/t)', [f'{e / v:.0f} ({s_ / v:.0f})' if v else '–' for e, s_, v in zip(ebitda, rshare, vol)]),
 ('r', 'Less: depreciation (4.5% of Rs 67 bn)', [f'({x:.1f})' if x else '–' for x in bn(dep)]),
 ('b', 'EBIT', f1(bn(ebit))),
 ('h', 'Capex, Rs bn'),
 ('r', 'Phase I capex (ex-GST)', f1(bn(cap1))),
 ('r', 'Upfront premium to APMB', f1(bn(prem))),
 ('r', 'GST on equipment (recovered FY30–32E)', f1(bn(gst))),
 ('r', 'Phase II capex (34 → 68 MTPA)', f1(bn(cap2))),
 ('b', 'Total capex and premium', f1(bn(capex_tot))),
 ('h', 'Funding, Rs bn (80% debt, 20% equity; 70:30 on GST)'),
 ('r', 'Debt drawn (Phase I + Phase II)', f1(bn(g(260)))),
 ('r', 'Equity infused, incl. premium (Phase I + Phase II)', f1(bn(g(261)))),
 ('i', '  debt share of spend, %', pct([d / (d + e) if (d + e) else 0 for d, e in zip(g(260), g(261))])),
 ('b', 'Project debt, closing (after repayments)', f1(bn(g(77)))),
 ('h', 'Returns'),
 ('r', 'Capital employed: Phase I project cost (ex-GST)', f1(bn(gb))),
 ('b', 'ROCE, pre-tax (EBIT / capital employed), %', [f'{x:.1%}' if x else '–' for x in roce_pre]),
 ('b', 'ROCE, post-tax (25.17% tax), %', [f'{x:.1%}' if x else '–' for x in roce_post]),
]
X0, Y0 = 0.17, 1.33
WID = [3.3] + [0.74] * 6
H = [0.24, 0.24] + [round((6.75 - Y0 - 0.48) / len(ROWS), 3)] * len(ROWS)
tbl = table(X0, Y0, WID, H, 'Proj table')
title_row(tbl, len(WID), 'Ramayapatnam Phase I and II: our projections, FY27E–FY32E (COD Mar-29E)', sz=10)
for c, h_ in enumerate(['Year ending March'] + YRS):
    put(tbl, 1, c, h_, True, WHITE, NAVY, L_ if c == 0 else C_, sz=9)
ROWY = {}
for i, row in enumerate(ROWS):
    r = i + 2; k = row[0]
    ROWY[row[1]] = Y0 + sum(H[:r]) + H[r] / 2
    if k == 'h':
        for c in range(len(WID)): put(tbl, r, c, row[1] if c == 0 else '', True, NAVY, LIGHT, L_, sz=8.5)
        continue
    bold = k == 'b'; col = RGBColor(0x59, 0x59, 0x59) if k == 'i' else BLACK
    put(tbl, r, 0, row[1], bold, col, None, L_, sz=8.5)
    for c, t_ in enumerate(row[2]):
        put(tbl, r, c + 1, t_, bold, col, None, PP_ALIGN.RIGHT, sz=8.5)
TX1 = X0 + sum(WID)
# ---------------- call-outs tied to rows
CX0 = TX1 + 0.45; CW_ = 12.83 - CX0
def callout(row_label, col_idx, title, body, box_y, col=NAVY, hh=0.62):
    ry_ = ROWY[row_label]
    ax = TX1 + 0.03
    ln = s.shapes.add_connector(1, Inches(ax + 0.04), Inches(ry_), Inches(CX0), Inches(box_y + hh / 2))
    ln.line.color.rgb = col; ln.line.width = Pt(0.5); ln.name = f'CO line {title}'
    sf = ln.line._get_or_add_ln().find(qn('a:solidFill'))
    etree.SubElement(sf[0], qn('a:alpha'), val='45000')
    b = box(CX0, box_y, CW_, hh, WHITE, col, f'CO box {title}', MSO_SHAPE.ROUNDED_RECTANGLE, lw=0.5)
    bsf = b.line._get_or_add_ln().find(qn('a:solidFill'))
    etree.SubElement(bsf[0], qn('a:alpha'), val='55000')
    b.adjustments[0] = 0.12
    text(CX0 + 0.06, box_y + 0.02, CW_ - 0.12, hh - 0.04, [[(title, 9.5, True, col)], [(body, 9, False, TXT)]], f'CO text {title}', anchor=MSO_ANCHOR.MIDDLE)
CO = [
 ('Volume, MT', 4, 'Utilisation ramps 55% → 65%', f'{vol[3]:.1f} MT in FY30E to {vol[5]:.1f} MT in FY32E; ~half is captive Vijayanagar coal', NAVY),
 ('Realisation, Rs/t (+3% a year from FY31E)', 4, 'Rs 550/t at start', 'above Krishnapatnam’s ~Rs 410/t average; +3% a year thereafter', NAVY),
 (f'Less: revenue share to APMB ({RS:.2%} of gross)', 4, 'The state takes ~Rs 55/t', f'{RS:.2%} of gross revenue cuts EBITDA margin from ~60% to 50%', RED),
 ('EBITDA after revenue share', 4, f'~Rs {ebitda[3] / 1000:.1f} bn EBITDA in FY30E', 'not included: interim cargo before COD, BPCL marine fees (~Rs 80–100/t), interest during construction', NAVY),
 ('Phase II capex (34 → 68 MTPA)', 6, f'Phase II: Rs {sum(cap2) / 1000:.0f} bn for ~34 MTPA', f'~Rs {A_["L1642"].value / 1000:.1f} bn/MTPA vs Rs {A_["L1641"].value / 1000:.1f} bn in Phase I; capacity doubles from FY33E', NAVY),
 ('Total capex and premium', 3, 'Rs 75 bn out before the first tonne', 'premium Rs 15 bn + capex Rs 52 bn + GST Rs 8 bn over FY27–29E, ~80% debt-funded', RED),
 ('Project debt, closing (after repayments)', 3, 'Funded ~80% by project debt', f'Phase I: Rs {sum(g(260)[:3]) / 1000:.1f} bn debt + Rs {sum(g(261)[:3]) / 1000:.1f} bn equity; Phase II adds Rs {sum(g(250)) / 1000:.0f} bn of debt, taking project debt to Rs {g(77)[5] / 1000:.0f} bn by FY32E', NAVY),
 ('ROCE, post-tax (25.17% tax), %', 6, f'ROCE rises with volume: {roce_post[3]:.1%} → {roce_post[5]:.1%} post-tax', 'reaches ~4.9% at 75% utilisation (our steady state, slide 10); Phase II lifts it further', NAVY),
]
HH = 0.56; ys = []; nxt = 1.36
for k_, c_ in enumerate(CO):
    want = ROWY[c_[0]] - HH / 2
    left = len(CO) - k_ - 1
    y_ = min(max(want, nxt), 6.75 - HH - left * (HH + 0.08))
    ys.append(y_); nxt = y_ + HH + 0.08
for (lab_, ci, t1, t2, col), by_ in zip(CO, ys):
    callout(lab_, ci, t1, t2, by_, col, hh=HH)
prs.save(sys.argv[1]); print('proj ok', [round(x, 3) for x in roce_pre])
